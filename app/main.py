"""FastAPI application: JSON API + the static KhaoJai web desk.

Run locally:

    uvicorn app.main:app --reload --port 8000
"""

from __future__ import annotations

import asyncio
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from . import __version__
from .config import Settings
from .ics import build_ics
from .models import AnalyzeResult, IcsRequest
from .nebius_client import NebiusError
from .pipeline import ImageValidationError, Pipeline

ROOT = Path(__file__).resolve().parents[1]
WEB_DIR = ROOT / "web"
SAMPLES_DIR = ROOT / "samples"
DEMO_DIR = WEB_DIR / "demo"


class RateLimiter:
    """A small in-memory sliding-window limiter (one process, best effort)."""

    def __init__(self, limit_per_hour: int):
        self.limit = limit_per_hour
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str, now: float | None = None) -> bool:
        if self.limit <= 0:
            return True
        now = time.monotonic() if now is None else now
        hits = self._hits[key]
        while hits and now - hits[0] > 3600:
            hits.popleft()
        if len(hits) >= self.limit:
            return False
        hits.append(now)
        return True


def create_app(
    settings: Settings | None = None,
    pipeline: Pipeline | None = None,
) -> FastAPI:
    settings = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.settings = settings
        app.state.pipeline = pipeline or Pipeline(settings)
        app.state.limiter = RateLimiter(settings.rate_limit_per_hour)
        app.state.concurrency = asyncio.Semaphore(4)
        try:
            yield
        finally:
            await app.state.pipeline.aclose()

    app = FastAPI(
        title="KhaoJai — Thai paperwork desk",
        description=(
            "A vision document agent: Nemotron 3.5 Super VL on Nebius Token Factory reads a "
            "photo of Thai paperwork, a deterministic Thai calendar engine verifies the dates, "
            "and Tavily checks current rules."
        ),
        version=__version__,
        lifespan=lifespan,
    )

    @app.get("/api/health")
    async def health(request: Request) -> dict[str, Any]:
        s: Settings = request.app.state.settings
        return {
            "status": "ok",
            "version": __version__,
            "provider": "nebius" if s.is_live else "mock",
            "live": s.is_live,
            "models": {
                "vision": s.vision_model if s.is_live else "mock",
                "text": s.text_model if s.is_live else "mock",
            },
            "tavily_configured": s.tavily_enabled,
            "verify": s.verify,
            "rules": s.rules,
            "max_upload_bytes": s.max_upload_bytes,
            "rate_limit_per_hour": s.rate_limit_per_hour,
        }

    @app.post("/api/analyze", response_model=AnalyzeResult)
    async def analyze(
        request: Request,
        file: UploadFile = File(...),
        language: str = Form("en"),
        note: str | None = Form(None),
        verify: bool | None = Form(None),
        rules: bool | None = Form(None),
    ) -> AnalyzeResult:
        s: Settings = request.app.state.settings
        client = request.client.host if request.client else "unknown"
        if not request.app.state.limiter.allow(client):
            raise HTTPException(
                status_code=429,
                detail="Hourly limit reached for this connection. Please try again later.",
            )

        data = await file.read(s.max_upload_bytes + 1)
        if not data:
            raise HTTPException(status_code=400, detail="Empty upload.")
        if len(data) > s.max_upload_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"Image is larger than the {s.max_upload_bytes // (1024 * 1024)} MB limit.",
            )

        try:
            async with request.app.state.concurrency:
                result = await request.app.state.pipeline.analyze(
                    data,
                    file.content_type or "",
                    language=language,
                    note=note,
                    verify=verify,
                    rules_check=rules,
                )
        except ImageValidationError as exc:
            raise HTTPException(status_code=415, detail=str(exc)) from exc
        except NebiusError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        return result

    @app.post("/api/ics")
    async def ics(payload: IcsRequest) -> Response:
        events = [e.model_dump() for e in payload.events]
        text = build_ics(events, calendar_name=payload.calendar_name)
        return Response(
            content=text,
            media_type="text/calendar; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="khaojai-reminders.ics"'},
        )

    if WEB_DIR.is_dir():
        app.mount("/web", StaticFiles(directory=str(WEB_DIR), html=True), name="web")
        if DEMO_DIR.is_dir():
            app.mount("/demo", StaticFiles(directory=str(DEMO_DIR)), name="demo")
    if SAMPLES_DIR.is_dir():
        app.mount("/samples", StaticFiles(directory=str(SAMPLES_DIR)), name="samples")

    @app.get("/")
    async def index() -> Response:
        index_file = WEB_DIR / "index.html"
        if not index_file.is_file():
            raise HTTPException(status_code=404, detail="web/index.html is missing")
        return RedirectResponse(url="/web/", status_code=307)

    @app.get("/robots.txt", include_in_schema=False)
    async def robots() -> Response:
        return Response("User-agent: *\nAllow: /\n", media_type="text/plain")

    return app


app = create_app()
