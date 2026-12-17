import { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { search, type SearchResponse } from "../api/search";
import { STRINGS } from "../i18n/strings";
import { SearchBar } from "../components/SearchBar";
import { AnswerCard } from "../components/AnswerCard";
import { Sidebar } from "../components/Sidebar";
import { EmptyState } from "../components/EmptyState";
import { Skeleton } from "../components/Skeleton";

export function Search() {
  const [params, setParams] = useSearchParams();
  const initialQ = params.get("q") ?? "";
  const [query, setQuery] = useState(initialQ);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(false);
  const [result, setResult] = useState<SearchResponse | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  async function runSearch(q: string) {
    const trimmed = q.trim();
    if (!trimmed) return;
    setLoading(true);
    setError(false);
    try {
      const res = await search(trimmed);
      setResult(res);
    } catch {
      setError(true);
      setResult(null);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    const q = params.get("q") ?? "";
    setQuery(q);
    if (q.trim()) {
      runSearch(q);
    }
  }, [params]);

  function handleSubmit() {
    const trimmed = query.trim();
    if (!trimmed) return;
    setParams({ q: trimmed });
  }

  function handleDifferentQuestion() {
    setQuery("");
    inputRef.current?.focus();
  }

  function handleRetryFocus() {
    inputRef.current?.focus();
  }

  if (!loading && !error && result?.status === "no_match") {
    return <EmptyState onRetry={handleRetryFocus} />;
  }

  return (
    <div className="w-full min-h-[calc(100vh-4rem)] flex flex-col md:flex-row">
      <div className="w-full md:w-[76%] md:border-r md:border-[var(--border)] px-6 md:px-10 py-6 space-y-5">
        <Link
          to="/"
          lang="mr"
          className="inline-flex items-center text-sm font-semibold text-[var(--text)] hover:text-[var(--accent)]"
        >
          {STRINGS.search.back}
        </Link>

        <SearchBar
          ref={inputRef}
          value={query}
          onChange={setQuery}
          onSubmit={handleSubmit}
        />

        {loading && <Skeleton />}

        {error && (
          <div role="alert" className="card-surface p-5 border-red-600 space-y-3">
            <p lang="mr" className="text-base font-bold text-red-600">
              {STRINGS.search.error}
            </p>
            <button
              type="button"
              onClick={() => runSearch(query)}
              className="px-5 py-2 rounded-full bg-[var(--btn-bg)] text-[var(--btn-text)] text-sm font-bold cursor-pointer"
            >
              {STRINGS.noResults.button}
            </button>
          </div>
        )}

        {!loading && !error && result?.status === "ok" && (
          <div className="space-y-4">
            <div>
              <h1 lang="mr" className="text-2xl md:text-3xl font-bold text-[var(--text)]">
                {STRINGS.search.heading}
              </h1>
              <p lang="mr" className="text-sm text-[var(--text-muted)]">
                {STRINGS.search.subtext}
              </p>
            </div>

            <div className="space-y-4">
              {result.groups.map((g, idx) => (
                <AnswerCard key={g.id} group={g} isTop={idx === 0} />
              ))}
            </div>
          </div>
        )}
      </div>

      <div className="w-full md:w-[24%]">
        <Sidebar
          onDifferentQuestion={handleDifferentQuestion}
          onSearchAgain={() => runSearch(query)}
        />
      </div>
    </div>
  );
}
