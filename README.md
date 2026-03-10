# Business Intelligence Analyzer

Business Intelligence Analyzer evaluates business unit performance using normalized revenue, growth, retention, and efficiency signals, then turns those inputs into an operational health score. It is built for teams that want one service to rank quarterly performance consistently across dashboards, batch exports, and planning workflows.

## Problem Statement
KPI reviews often mix raw metrics from different business units without normalizing for margin, retention, or operating efficiency. That leads to overvaluing topline revenue while missing units that are growing unsustainably or leaking customers. This repository solves that by applying a transparent scoring model over normalized performance indicators and returning both a score and an analyst-friendly explanation.

## Architecture
See [`docs/diagrams/architecture.mmd`](docs/diagrams/architecture.mmd).

## Key Design Decisions
- KPI normalization is separated from performance classification so benchmark changes do not require rewriting the transport layer.
- The API and CLI share one analyzer engine to keep batch exports and live requests aligned.
- Benchmarks are explicit runtime configuration values rather than hidden constants in the scoring code.
- The output includes both a grade and a performance tier so finance and operations teams can consume the same analysis differently.
- Batch mode accepts CSV and JSON to fit both analyst and application-driven use cases.

## Tech Stack
- Python `3.12`
- FastAPI `0.115.12`
- Pydantic `2.11.1`
- Uvicorn `0.34.0`
- pytest `8.3.5`

## How It Works
Each business unit payload is normalized into ratios and rates such as margin percentage, retention percentage, operating expense ratio, and year-over-year growth. The analyzer compares those values against configured targets, applies weighted contributions, and returns an overall score, a grade, a tier, and a breakdown of each KPI contribution. The same analyzer powers the HTTP endpoints and the batch CLI.

## Scalability Model
The service is stateless and dominated by lightweight arithmetic, so horizontal scaling is straightforward. The first bottleneck is batch request size because the demo implementation holds batch payloads in memory. At larger scale the analyzer should move behind a queue-backed worker for large quarterly imports.

## Running Locally
```bash
docker compose up --build
docker compose run --rm api python -m pytest tests -q
```

CLI examples:

```bash
docker compose run --rm api python -m business_intelligence_analyzer.cli analyze --payload '{"business_unit":"north-america-enterprise","quarter":"2025-Q4","revenue":5200000,"gross_margin":0.31,"retention_rate":0.93,"growth_rate":0.19,"operating_expense_ratio":0.18}'
docker compose run --rm api python -m business_intelligence_analyzer.cli batch --input examples/sample-units.csv
```

## Configuration
- `APP_NAME`: service name returned by health endpoints.
- `APP_HOST`: bind host for non-container runs.
- `APP_PORT`: bind port for the API.
- `LOG_LEVEL`: API logging verbosity.
- `MARGIN_TARGET`: benchmark margin ratio used in scoring.
- `GROWTH_TARGET`: benchmark growth ratio used in scoring.

## API Reference or CLI Usage
Analyze one unit:

```bash
curl -X POST http://localhost:8086/analyze \
  -H "Content-Type: application/json" \
  -d '{"business_unit":"north-america-enterprise","quarter":"2025-Q4","revenue":5200000,"gross_margin":0.31,"retention_rate":0.93,"growth_rate":0.19,"operating_expense_ratio":0.18}'
```

Batch analyze units:

```bash
curl -X POST http://localhost:8086/analyze/batch \
  -H "Content-Type: application/json" \
  -d '{"units":[{"business_unit":"north-america-enterprise","quarter":"2025-Q4","revenue":5200000,"gross_margin":0.31,"retention_rate":0.93,"growth_rate":0.19,"operating_expense_ratio":0.18},{"business_unit":"emea-midmarket","quarter":"2025-Q4","revenue":1800000,"gross_margin":0.18,"retention_rate":0.79,"growth_rate":0.07,"operating_expense_ratio":0.27}]}'
```

## Tests
```bash
docker compose run --rm api python -m pytest tests -q
```

The suite covers KPI scoring behavior and API batch responses.

## License
MIT
