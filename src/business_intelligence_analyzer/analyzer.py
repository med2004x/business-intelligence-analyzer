from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from .schemas import AnalyzedUnit, NormalizedUnit, UnitPayload
from .settings import Settings


def normalize_unit(unit: UnitPayload) -> tuple[NormalizedUnit, int]:
    revenue_band = "emerging"
    revenue_weight = 8
    if unit.revenue >= 5_000_000:
        revenue_band = "scale"
        revenue_weight = 22
    elif unit.revenue >= 2_000_000:
        revenue_band = "growth"
        revenue_weight = 16

    return (
        NormalizedUnit(
            business_unit=unit.business_unit.strip(),
            quarter=unit.quarter.strip(),
            revenue_band=revenue_band,
            gross_margin=round(unit.gross_margin, 4),
            retention_rate=round(unit.retention_rate, 4),
            growth_rate=round(unit.growth_rate, 4),
            operating_expense_ratio=round(unit.operating_expense_ratio, 4),
        ),
        revenue_weight,
    )


class Analyzer:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def analyze(self, unit: UnitPayload) -> AnalyzedUnit:
        normalized, revenue_weight = normalize_unit(unit)

        margin_weight = self._score_margin(normalized.gross_margin)
        retention_weight = self._score_retention(normalized.retention_rate)
        growth_weight = self._score_growth(normalized.growth_rate)
        efficiency_weight = self._score_efficiency(normalized.operating_expense_ratio)

        raw_score = revenue_weight + margin_weight + retention_weight + growth_weight + efficiency_weight
        score = max(0, min(100, raw_score))
        grade, tier = classify(score)

        return AnalyzedUnit(
            business_unit=normalized.business_unit,
            quarter=normalized.quarter,
            score=score,
            grade=grade,
            tier=tier,
            normalized=normalized,
            breakdown={
                "revenue_weight": revenue_weight,
                "margin_weight": margin_weight,
                "retention_weight": retention_weight,
                "growth_weight": growth_weight,
                "efficiency_weight": efficiency_weight,
                "margin_target": self._settings.margin_target,
                "growth_target": self._settings.growth_target,
                "raw_score": raw_score,
            },
        )

    def analyze_many(self, units: list[UnitPayload]) -> list[AnalyzedUnit]:
        return [self.analyze(unit) for unit in units]

    def _score_margin(self, margin: float) -> int:
        if margin >= self._settings.margin_target + 0.08:
            return 24
        if margin >= self._settings.margin_target:
            return 18
        if margin >= self._settings.margin_target - 0.05:
            return 10
        return 2

    @staticmethod
    def _score_retention(retention: float) -> int:
        if retention >= 0.9:
            return 24
        if retention >= 0.84:
            return 18
        if retention >= 0.76:
            return 10
        return 2

    def _score_growth(self, growth: float) -> int:
        if growth >= self._settings.growth_target + 0.08:
            return 20
        if growth >= self._settings.growth_target:
            return 16
        if growth >= self._settings.growth_target - 0.06:
            return 8
        return 2

    @staticmethod
    def _score_efficiency(expense_ratio: float) -> int:
        if expense_ratio <= 0.18:
            return 12
        if expense_ratio <= 0.24:
            return 8
        if expense_ratio <= 0.32:
            return 4
        return 0


def classify(score: int) -> tuple[str, str]:
    if score >= 85:
        return "A", "accelerate"
    if score >= 70:
        return "B", "stable"
    if score >= 55:
        return "C", "watch"
    return "D", "intervene"


def load_units_from_file(file_path: str) -> list[UnitPayload]:
    path = Path(file_path)
    if path.suffix.lower() == ".json":
        raw_items = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw_items, list):
            raise ValueError("JSON batch input must be a list of business units")
        return [UnitPayload.model_validate(item) for item in raw_items]

    if path.suffix.lower() == ".csv":
        with path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            return [
                UnitPayload.model_validate(
                    {
                        **row,
                        "revenue": float(row["revenue"]),
                        "gross_margin": float(row["gross_margin"]),
                        "retention_rate": float(row["retention_rate"]),
                        "growth_rate": float(row["growth_rate"]),
                        "operating_expense_ratio": float(row["operating_expense_ratio"]),
                    }
                )
                for row in reader
            ]

    raise ValueError(f"Unsupported batch input format: {path.suffix}")


def summarize(units: list[AnalyzedUnit]) -> dict[str, Any]:
    average_score = round(sum(unit.score for unit in units) / len(units), 2) if units else 0
    tier_counts: dict[str, int] = {}
    for unit in units:
        tier_counts[unit.tier] = tier_counts.get(unit.tier, 0) + 1
    return {
        "total_units": len(units),
        "average_score": average_score,
        "tier_counts": tier_counts,
    }
