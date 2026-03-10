from fastapi import FastAPI

from .analyzer import Analyzer, summarize
from .schemas import AnalyzedUnit, BatchAnalyzeRequest, BatchAnalyzeResponse, UnitPayload
from .settings import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    analyzer = Analyzer(settings)
    app = FastAPI(title=settings.app_name)

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"service": settings.app_name, "status": "ok"}

    @app.get("/benchmarks")
    async def benchmarks() -> dict[str, float]:
        return {
            "margin_target": settings.margin_target,
            "growth_target": settings.growth_target,
        }

    @app.get("/tiers")
    async def tiers() -> dict[str, list[str]]:
        return {"tiers": ["accelerate", "stable", "watch", "intervene"]}

    @app.post("/analyze", response_model=AnalyzedUnit)
    async def analyze(payload: UnitPayload) -> AnalyzedUnit:
        return analyzer.analyze(payload)

    @app.post("/analyze/batch", response_model=BatchAnalyzeResponse)
    async def analyze_batch(request: BatchAnalyzeRequest) -> BatchAnalyzeResponse:
        analyzed = analyzer.analyze_many(request.units)
        return BatchAnalyzeResponse(summary=summarize(analyzed), units=analyzed)

    return app
