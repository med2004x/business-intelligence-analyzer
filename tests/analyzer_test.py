from business_intelligence_analyzer.analyzer import Analyzer
from business_intelligence_analyzer.schemas import UnitPayload
from business_intelligence_analyzer.settings import Settings


def test_high_margin_high_retention_units_rank_as_accelerate() -> None:
    analyzer = Analyzer(Settings())
    analyzed = analyzer.analyze(
        UnitPayload(
            business_unit="north-america-enterprise",
            quarter="2025-Q4",
            revenue=5_200_000,
            gross_margin=0.31,
            retention_rate=0.93,
            growth_rate=0.19,
            operating_expense_ratio=0.18,
        )
    )

    assert analyzed.score >= 85
    assert analyzed.grade == "A"
    assert analyzed.tier == "accelerate"


def test_low_margin_low_retention_units_require_intervention() -> None:
    analyzer = Analyzer(Settings())
    analyzed = analyzer.analyze(
        UnitPayload(
            business_unit="emea-midmarket",
            quarter="2025-Q4",
            revenue=1_200_000,
            gross_margin=0.14,
            retention_rate=0.71,
            growth_rate=0.03,
            operating_expense_ratio=0.34,
        )
    )

    assert analyzed.score < 55
    assert analyzed.grade == "D"
    assert analyzed.tier == "intervene"
