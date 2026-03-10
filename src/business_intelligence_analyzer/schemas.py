from typing import Any

from pydantic import BaseModel, Field, field_validator


class UnitPayload(BaseModel):
    business_unit: str = Field(min_length=1)
    quarter: str = Field(min_length=1)
    revenue: float = Field(gt=0)
    gross_margin: float = Field(ge=0, le=1)
    retention_rate: float = Field(ge=0, le=1)
    growth_rate: float = Field(ge=-1, le=2)
    operating_expense_ratio: float = Field(ge=0, le=1)

    @field_validator("business_unit", "quarter")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class NormalizedUnit(BaseModel):
    business_unit: str
    quarter: str
    revenue_band: str
    gross_margin: float
    retention_rate: float
    growth_rate: float
    operating_expense_ratio: float


class AnalyzedUnit(BaseModel):
    business_unit: str
    quarter: str
    score: int
    grade: str
    tier: str
    normalized: NormalizedUnit
    breakdown: dict[str, Any]


class BatchAnalyzeRequest(BaseModel):
    units: list[UnitPayload] = Field(min_length=1)


class BatchAnalyzeResponse(BaseModel):
    summary: dict[str, Any]
    units: list[AnalyzedUnit]
