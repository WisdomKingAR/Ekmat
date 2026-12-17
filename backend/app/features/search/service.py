"""POST /search pipeline: filter, retrieve, group, decide.

The query text is embedded once and then dropped. It is never logged or stored.
"""

import time
import uuid

import numpy as np

from app.core.config import Settings
from app.core.embed_client import Embedder
from app.core.errors import UpstreamError
from app.core.text import clean, slug
from app.core.thresholds import Thresholds
from app.corpus.fields import Row
from app.corpus.store import Corpus
from app.features.search import grouping, narrowing
from app.features.search.crops import named_crops
from app.features.search.decision import confidence_level
from app.features.search.followup import with_context
from app.features.search.problems import matching, tags
from app.features.search.schemas import (Confidence, Group, Profile, Representative, SearchData,
                                         SearchRequest, Stats)
from app.features.search.scope import out_of_scope


class SearchService:
    def __init__(self, corpus: Corpus, embedder: Embedder, settings: Settings,
                 thresholds: Thresholds | None):
        self.corpus, self.embedder, self.settings, self.thresholds = corpus, embedder, settings, thresholds
        self._crops = {r.crop for r in corpus.rows}
        self._tags = np.array([tags(f"{r.question}\n{r.answer}") for r in corpus.rows], dtype=np.int64)

    def search(self, request: SearchRequest) -> SearchData:
        started = time.perf_counter()
        query = clean(request.query)
        previous = clean(request.previous_query) if request.previous_query else None
        text = with_context(query, previous)
        vectors = self.embedder.embed([text], kind="query")
        if vectors.ndim != 2 or len(vectors) != 1 or vectors.shape[1] < self.corpus.dim:  # top_k cuts to size
            raise UpstreamError("Embedding reply had the wrong vector size")
        if text == query:
            return self._rank(vectors[0], request, self.thresholds, True, started)
        data = self._rank(vectors[0], request.model_copy(update={"query": text}), self.thresholds, True, started)
        return data.model_copy(update={"context_query": previous})

    def rank(self, vector: np.ndarray, request: SearchRequest, thresholds: Thresholds | None = None,
             number_guard: bool = True, scope_rule: bool = True) -> SearchData:
        """Everything after the embedding call. Used by evaluation with precomputed vectors."""
        return self._rank(vector, request, self.thresholds if thresholds is None else thresholds, number_guard, time.perf_counter(), scope_rule)

    def _rank(self, vector, request, thresholds, number_guard, started, scope_rule=True) -> SearchData:
        settings, corpus = self.settings, self.corpus

        filters = narrowing.requested_filters(request)
        if filters["season"] and not any(r.season for r in corpus.rows):
            filters["season"] = None  # the source has no seasons: filtering would hide everything
        positions = corpus.filter(**filters)
        relaxed = False
        if len(positions) < settings.min_profile_candidates and filters["district_id"]:
            filters["district_id"] = None
            positions = corpus.filter(**filters)
            relaxed = True

        crops = () if filters["crop_id"] else named_crops(request.query)
        if crops:
            same = [p for p in positions if corpus.rows[p].crop.lower().startswith(crops)]
            if same:
                positions = np.asarray(same)
            else:
                crops = ()

        fitting = matching(request.query, self._tags)
        if fitting is not None:  # nothing fitting means no answer, never an answer to another problem
            positions = np.asarray(positions, dtype=int)
            positions = positions[fitting[positions]]

        hits = corpus.top_k(vector, positions, settings.top_k)
        score = hits[0][1] if hits else 0.0
        applied = Profile(district_id=filters["district_id"], crop_id=filters["crop_id"],
                          season=narrowing.applied_season(filters["season"]))

        def result(status, level, groups=(), question=None) -> SearchData:
            return SearchData(
                query_id=uuid.uuid4().hex, status=status, confidence=Confidence(level=level, score=score),
                profile_applied=applied, profile_relaxed=relaxed,
                stats=Stats(candidates=len(hits), latency_ms=round((time.perf_counter() - started) * 1000)),
                groups=list(groups), question=question)

        if thresholds is None:  # never invent a default threshold
            return result("no_match", "low")

        if scope_rule and out_of_scope(request.query):
            return result("no_match", "low")

        floor = thresholds.t_low if thresholds.margin is None else max(thresholds.t_low, score - thresholds.margin)
        kept = [(p, s) for p, s in hits if s >= floor]
        if not kept:
            return result("no_match", "low")

        kept_positions = [p for p, _ in kept]
        rows = [corpus.rows[p] for p in kept_positions]
        vectors = corpus.vectors(kept_positions)
        clusters = grouping.greedy_groups(vectors, [r.answer for r in rows], thresholds.group, number_guard)
        # Ingest merges identical calls into one row, so a lone row given many times is still agreement.
        clusters = [c for c in clusters
                    if len(c) >= settings.min_group_size
                    or sum(rows[i].dup_count for i in c) >= settings.min_group_size]
        if not clusters:
            return result("no_match", "low")

        # Stable sort: equal sizes keep creation order, which is best seed score first.
        clusters.sort(key=len, reverse=True)
        total = sum(len(c) for c in clusters)
        clusters = clusters[:settings.max_groups]  # a farmer needs a few answers, not thirty
        groups = [self._group(n, [rows[i] for i in c], vectors[c], total) for n, c in enumerate(clusters, 1)]

        # A question naming no crop could be about any of them: ask before showing one as the answer.
        if scope_rule and not filters["crop_id"] and not named_crops(request.query) and not any(
                item.attribute == "cropId" for item in request.narrowing):
            which = narrowing.crop_question(self._crops)
            if which is not None:
                return result("needs_question", "low", groups, which)

        question = None
        if len(clusters) >= 2 and min(len(c) for c in clusters[:2]) >= settings.min_question_group:
            first, second = ([rows[i] for i in c] for c in clusters[:2])
            question = narrowing.pick_question(first, second, narrowing.fixed_attributes({**filters, "crop_id": filters["crop_id"] or (crops or None)}))
        if question is not None:
            if len(request.narrowing) >= settings.max_narrowing:
                return result("no_match", "low")
            return result("needs_question", "low", groups, question)

        # Confidence comes only from rows on screen. If the best hit was dropped, stay unsure.
        shown = max(kept[i][1] for c in clusters for i in c)
        level = "low" if shown < score else confidence_level(shown, groups[0].share, thresholds)
        return result("answered", level, groups).model_copy(
            update={"confidence": Confidence(level=level, score=shown)})

    def _group(self, rank: int, rows: list[Row], vectors: np.ndarray, total: int) -> Group:
        best = rows[grouping.representative(vectors)]
        year_last = max(r.year for r in rows)
        return Group(
            group_id=f"g{rank}", rank=rank, size=len(rows), share=len(rows) / total,
            year_first=min(r.year_first for r in rows), year_last=year_last,
            stale=year_last <= self.settings.stale_year,
            districts=sorted({r.district for r in rows if r.district}),
            representative=Representative(
                id=best.id, query_text=best.question, answer_text=best.answer,
                query_lang=best.question_lang, answer_lang=best.answer_lang, state=best.state,
                district=slug(best.district), crop=best.crop, query_type=best.query_type,
                season=best.season or None, year=best.year))
