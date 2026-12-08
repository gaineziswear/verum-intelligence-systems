from __future__ import annotations
import os
from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import BaseModel, Field, HttpUrl
from verum_intelligence.portal import PortalRepository, require_admin
from verum_intelligence.telegram import TelegramPublisher, DESTINATIONS

router=APIRouter(prefix="/portal",tags=["public portal"])

class TrendInput(BaseModel):
    title:str=Field(min_length=3,max_length=240)
    domain:str=Field(min_length=2,max_length=60)
    summary:str=Field(min_length=10,max_length=3000)
    score:float=Field(ge=0,le=100)
    source_urls:list[HttpUrl]=Field(min_length=1,max_length=12)

class PublicationInput(BaseModel):
    forecast_id:str=Field(min_length=1,max_length=100)
    title:str=Field(min_length=3,max_length=240)
    body:str=Field(min_length=10,max_length=4000)
    domain:str=Field(min_length=2,max_length=60)
    visibility:str=Field(default="public",pattern="^(public|members)$")

class DeliveryInput(BaseModel):
    destinations:list[str]=Field(min_length=1,max_length=3)

def portal(request:Request)->PortalRepository:
    return request.app.state.portal_repository

def admin(authorization:str|None):
    token=authorization.removeprefix("Bearer ").strip() if authorization else None
    require_admin(token)

@router.get("/trends")
def public_trends(request:Request,limit:int=20):
    if not 1<=limit<=100: raise HTTPException(422,"limit must be 1..100")
    return {"items":portal(request).trends(limit)}

@router.get("/forecasts")
def public_forecasts(request:Request,limit:int=20):
    if not 1<=limit<=100: raise HTTPException(422,"limit must be 1..100")
    return {"items":portal(request).publications(True,limit)}

@router.get("/telegram")
def telegram_links():
    return {"links":{
      "Signals":os.getenv("VERUM_TELEGRAM_SIGNALS_URL",""),
      "Community":os.getenv("VERUM_TELEGRAM_COMMUNITY_URL",""),
      "Operations":os.getenv("VERUM_TELEGRAM_OPERATIONS_URL","")
    }}

@router.get("/performance")
def performance(request:Request):
    items=request.app.state.repository.list_all()
    resolved=[x for x in items if x["outcome"] is not None]
    domains={}
    for domain in sorted({x["domain"] for x in items}):
        group=[x for x in items if x["domain"]==domain]
        domains[domain]={"forecasts":len(group),"resolved":sum(x["outcome"] is not None for x in group)}
    return {"total_forecasts":len(items),"resolved_forecasts":len(resolved),"unresolved_forecasts":len(items)-len(resolved),"by_domain":domains,"note":"Resolution counts are descriptive, not an accuracy claim. Scoring requires domain-specific validated outcomes."}

@router.post("/trends",status_code=201)
def create_trend(payload:TrendInput,request:Request,authorization:str|None=Header(default=None)):
    admin(authorization)
    return portal(request).add_trend(payload.title,payload.domain,payload.summary,payload.score,[str(x) for x in payload.source_urls])

@router.post("/publications",status_code=201)
def queue_publication(payload:PublicationInput,request:Request,authorization:str|None=Header(default=None)):
    admin(authorization)
    forecast=request.app.state.repository.get(payload.forecast_id)
    if not forecast: raise HTTPException(404,"Forecast ID does not exist.")
    return portal(request).queue_publication(payload.forecast_id,payload.title,payload.body,payload.domain,payload.visibility)

@router.post("/publications/{publication_id}/approve")
def approve_publication(publication_id:str,request:Request,authorization:str|None=Header(default=None)):
    admin(authorization)
    try: item=portal(request).approve(publication_id)
    except ValueError as exc: raise HTTPException(409,str(exc)) from exc
    if not item: raise HTTPException(404,"Publication not found.")
    return item

@router.post("/publications/{publication_id}/telegram")
def deliver_telegram(publication_id:str,payload:DeliveryInput,request:Request,authorization:str|None=Header(default=None)):
    admin(authorization)
    item=portal(request).get_publication(publication_id)
    if not item: raise HTTPException(404,"Publication not found.")
    if item["status"]!="approved": raise HTTPException(409,"Publication must be approved before Telegram delivery.")
    if len(set(payload.destinations))!=len(payload.destinations) or any(x not in DESTINATIONS for x in payload.destinations):
        raise HTTPException(422,"Destinations must be unique values from signals, community, operations.")
    publisher=TelegramPublisher(); results=[]
    text=f"{item['title']}\n\n{item['body']}\n\nVERUM Intelligence · Probabilistic research, not guarantees."
    for destination in payload.destinations:
        try:
            remote_id=publisher.publish(destination,text)
            results.append(portal(request).log_delivery(publication_id,destination,"sent",remote_id))
        except Exception as exc:
            results.append(portal(request).log_delivery(publication_id,destination,"failed",error=str(exc)))
    return {"publication_id":publication_id,"deliveries":results}

@router.get("/admin/telegram-status")
def telegram_status(authorization:str|None=Header(default=None)):
    admin(authorization)
    publisher=TelegramPublisher()
    configured=publisher.configured_destinations()
    return {
      "publisher":"@VERUM_AXSbot",
      "bot_token_present":bool(publisher.token),
      "destinations":configured,
      "all_destinations_configured":all(configured.values())
    }

@router.post("/admin/telegram-test")
def telegram_test(payload:DeliveryInput,authorization:str|None=Header(default=None)):
    admin(authorization)
    if len(payload.destinations)!=1 or payload.destinations[0] not in DESTINATIONS:
        raise HTTPException(422,"Select exactly one destination for each controlled test.")
    destination=payload.destinations[0]
    publisher=TelegramPublisher()
    try:
        message_id=publisher.publish(destination,"VERUM Intelligence Systems — Telegram connectivity test. Official publisher: @VERUM_AXSbot. No forecast or betting recommendation.")
    except Exception as exc:
        raise HTTPException(502,f"Telegram test delivery failed for {destination}: {exc}") from exc
    return {"status":"sent","destination":destination,"telegram_message_id":message_id}
