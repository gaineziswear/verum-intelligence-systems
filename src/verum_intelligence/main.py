from fastapi import FastAPI
from verum_intelligence import __version__
from verum_intelligence.api.routes import router
from verum_intelligence.config import get_settings
from verum_intelligence.storage.repository import ForecastRepository

settings = get_settings()
app = FastAPI(title="VERUM Intelligence Systems", description="Governed multi-agent forecasting and research. Forecasts are estimates, not guarantees; no betting, trading, or external execution is enabled.", version=__version__)
app.state.repository = ForecastRepository(settings.database_path)
app.include_router(router, prefix=settings.verum_api_prefix)
