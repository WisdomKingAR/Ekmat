"""Similarity thresholds. There are deliberately no default values.

They come from data/thresholds.json, written by scripts/evaluate.py. A hand written
file is allowed for development with "source": "manual"; confidence then stays low.
With no file, search answers no_match.
"""

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Thresholds:
    t_low: float  # best score below this: no_match; weaker rows are not grouped
    t_high: float  # best score at or above this may count as high confidence
    group: float  # answer similarity needed to join a group
    source: str  # "evaluation" or "manual"
    margin: float | None = None  # only rows this close to the best score are grouped

    @property
    def tuned(self) -> bool:
        return self.source == "evaluation"


def index_fingerprint(manifest: dict) -> dict:
    return {"rowsSha256": manifest.get("rowsSha256"), "files": manifest.get("files")}


def load_thresholds(data_dir: Path) -> Thresholds | None:
    path = data_dir / "thresholds.json"
    if not path.exists():
        return None
    raw = json.loads(path.read_text(encoding="utf-8"))
    manifest = data_dir / "manifest.json"
    if "index" in raw and (not manifest.exists() or raw["index"] != index_fingerprint(
            json.loads(manifest.read_text(encoding="utf-8")))):
        return None  # tuned on a different index
    return Thresholds(float(raw["t_low"]), float(raw["t_high"]), float(raw["group"]), str(raw["source"]),
                      None if raw.get("margin") is None else float(raw["margin"]))
