"""Confidence level from score and group share. Never from a model's opinion."""

from typing import Literal

from app.core.thresholds import Thresholds

Level = Literal["high", "medium", "low"]


def confidence_level(score: float, top_share: float, thresholds: Thresholds) -> Level:
    """For an answered search. Hand written (manual) thresholds never give more than low."""
    if not thresholds.tuned:
        return "low"
    strong, agreed = score >= thresholds.t_high, top_share >= 0.5
    if strong and agreed:
        return "high"
    if strong or agreed:
        return "medium"
    return "low"
