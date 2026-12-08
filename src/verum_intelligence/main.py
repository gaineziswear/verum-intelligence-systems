from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from verum_intelligence import __version__
from verum_intelligence.api.routes import router
from verum_intelligence.api.portal_routes import router as portal_router
from verum_intelligence.config import get_settings
from verum_intelligence.storage.repository import ForecastRepository
from verum_intelligence.portal import PortalRepository

settings = get_settings()
app = FastAPI(
    title="VERUM Intelligence Systems",
    description="Governed multi-agent forecasting and research. Forecasts are estimates, not guarantees; no betting, trading, or external execution is enabled.",
    version=__version__,
)
app.state.repository = ForecastRepository(settings.database_path)
app.state.portal_repository = PortalRepository(settings.database_path.with_name("verum_portal.sqlite3"))
app.include_router(router, prefix=settings.verum_api_prefix)
app.include_router(portal_router, prefix=settings.verum_api_prefix)

STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/", include_in_schema=False)
def public_homepage():
    return FileResponse(STATIC_DIR / "index.html")
