from fastapi import APIRouter, HTTPException, Request
from verum_intelligence.agents.coordinator import AgentCoordinator
from verum_intelligence.agents.provider import XAIProvider
from verum_intelligence.api.schemas import FootballForecastRequest, OutcomeRequest, RacingForecastRequest, ResearchReviewRequest
from verum_intelligence.config import get_settings
from verum_intelligence.forecasting.football import FootballInputs, forecast_football
from verum_intelligence.forecasting.racing import forecast_race
from verum_intelligence.forecasting.evaluation import score_resolved_forecasts

router = APIRouter()

@router.get("/health")
def health():
    s = get_settings(); return {"status": "ok", "service": "verum-intelligence-systems", "version": "0.1.0", "research_agent_provider_configured": bool(s.xai_api_key)}

@router.post("/forecasts/football")
def create_football_forecast(payload: FootballForecastRequest, request: Request):
    inputs = FootballInputs(payload.home_attack, payload.home_defence, payload.away_attack, payload.away_defence, payload.league_avg_goals_per_team, payload.home_advantage)
    try: forecast = forecast_football(inputs)
    except ValueError as exc: raise HTTPException(status_code=422, detail=str(exc)) from exc
    return request.app.state.repository.save(payload.event_id, "football", forecast["model_version"], payload.model_dump(), forecast)

@router.post("/forecasts/racing")
def create_racing_forecast(payload: RacingForecastRequest, request: Request):
    try: forecast = forecast_race([p.model_dump() for p in payload.participants], payload.temperature)
    except ValueError as exc: raise HTTPException(status_code=422, detail=str(exc)) from exc
    return request.app.state.repository.save(payload.event_id, "horse_racing", forecast["model_version"], payload.model_dump(), forecast)

@router.get("/forecasts")
def list_forecasts(request: Request, limit: int = 50):
    if limit < 1 or limit > 200: raise HTTPException(status_code=422, detail="limit must be between 1 and 200")
    return {"items": request.app.state.repository.list_recent(limit)}

@router.get("/forecasts/{forecast_id}")
def get_forecast(forecast_id: str, request: Request):
    item = request.app.state.repository.get(forecast_id)
    if not item: raise HTTPException(status_code=404, detail="Forecast not found")
    return item

@router.post("/forecasts/{forecast_id}/outcome")
def record_outcome(forecast_id: str, payload: OutcomeRequest, request: Request):
    existing = request.app.state.repository.get(forecast_id)
    if not existing: raise HTTPException(status_code=404, detail="Forecast not found")
    if existing["outcome"] is not None: raise HTTPException(status_code=409, detail="An outcome has already been recorded and cannot be overwritten")
    if existing["domain"] == "football" and payload.outcome.get("actual") not in {"home_win", "draw", "away_win"}: raise HTTPException(status_code=422, detail="Football actual must be home_win, draw, or away_win")
    if existing["domain"] == "horse_racing":
        names = {x["participant"] for x in existing["forecast"]["participants"]}
        if payload.outcome.get("winner") not in names: raise HTTPException(status_code=422, detail="Racing winner must match a forecast participant")
    try: return request.app.state.repository.record_outcome(forecast_id, payload.outcome)
    except ValueError as exc: raise HTTPException(status_code=409, detail=str(exc)) from exc

@router.post("/research/review")
def research_review(payload: ResearchReviewRequest):
    s = get_settings()
    if not s.xai_api_key: raise HTTPException(status_code=503, detail="Research agents are not configured. Set XAI_API_KEY to enable this endpoint.")
    provider = XAIProvider(s.xai_api_key, s.xai_api_base_url, s.xai_model, s.xai_timeout_seconds)
    try: return AgentCoordinator(provider).review(payload.question, payload.context)
    except Exception as exc: raise HTTPException(status_code=502, detail=f"Research provider failed: {exc}") from exc

@router.get("/evaluation/brier")
def brier_evaluation(request: Request, domain: str | None = None):
    if domain not in (None, "football", "horse_racing"): raise HTTPException(status_code=422, detail="domain must be football or horse_racing")
    return score_resolved_forecasts(request.app.state.repository.list_all(), domain)
