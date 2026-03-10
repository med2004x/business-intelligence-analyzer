from fastapi.testclient import TestClient

from business_intelligence_analyzer.api import create_app


def test_batch_endpoint_returns_summary_and_units() -> None:
    client = TestClient(create_app())

    response = client.post(
        "/analyze/batch",
        json={
            "units": [
                {
                    "business_unit": "north-america-enterprise",
                    "quarter": "2025-Q4",
                    "revenue": 5_200_000,
                    "gross_margin": 0.31,
                    "retention_rate": 0.93,
                    "growth_rate": 0.19,
                    "operating_expense_ratio": 0.18,
                },
                {
                    "business_unit": "emea-midmarket",
                    "quarter": "2025-Q4",
                    "revenue": 1_800_000,
                    "gross_margin": 0.18,
                    "retention_rate": 0.79,
                    "growth_rate": 0.07,
                    "operating_expense_ratio": 0.27,
                },
            ]
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["summary"]["total_units"] == 2
    assert len(payload["units"]) == 2
    assert payload["units"][0]["business_unit"] == "north-america-enterprise"


def test_benchmarks_endpoint_exposes_runtime_targets() -> None:
    client = TestClient(create_app())

    response = client.get("/benchmarks")

    assert response.status_code == 200
    payload = response.json()
    assert payload["margin_target"] == 0.22
    assert payload["growth_target"] == 0.15
