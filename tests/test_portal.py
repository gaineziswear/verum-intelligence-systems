import os
from fastapi.testclient import TestClient
from verum_intelligence.main import app

client=TestClient(app)

def headers():
    os.environ["VERUM_ADMIN_TOKEN"]="test-secret"
    return {"Authorization":"Bearer test-secret"}

def test_public_portal_routes_are_available():
    assert client.get("/").status_code==200
    assert client.get("/api/v1/portal/trends").json()["items"]==[]
    assert "Signals" in client.get("/api/v1/portal/telegram").json()["links"]

def test_admin_trend_creation_requires_token():
    payload={"title":"Test trend","domain":"football","summary":"A verified trend with evidence and source context.","score":72.5,"source_urls":["https://example.com/source"]}
    assert client.post("/api/v1/portal/trends",json=payload).status_code==401
    response=client.post("/api/v1/portal/trends",json=payload,headers=headers())
    assert response.status_code==201
    assert response.json()["title"]=="Test trend"

def test_publication_requires_approval_before_telegram():
    os.environ["VERUM_ADMIN_TOKEN"]="test-secret"
    created=client.post("/api/v1/forecasts/football",json={"event_id":"portal-test-event","competition":"Test League","home_team":"Alpha","away_team":"Beta","home_attack":1.1,"home_defence":1.0,"away_attack":0.9,"away_defence":1.0,"league_avg_goals_per_team":1.35})
    assert created.status_code==200
    fid=created.json()["id"]
    queued=client.post("/api/v1/portal/publications",json={"forecast_id":fid,"title":"Test forecast","body":"This is a reviewed test forecast publication.","domain":"football","visibility":"public"},headers=headers())
    assert queued.status_code==201
    pid=queued.json()["id"]
    denied=client.post(f"/api/v1/portal/publications/{pid}/telegram",json={"destinations":["signals"]},headers=headers())
    assert denied.status_code==409
    approved=client.post(f"/api/v1/portal/publications/{pid}/approve",headers=headers())
    assert approved.status_code==200
    # No Telegram credentials in CI: delivery must fail closed and record the failure.
    os.environ.pop("VERUM_TELEGRAM_BOT_TOKEN",None)
    result=client.post(f"/api/v1/portal/publications/{pid}/telegram",json={"destinations":["signals"]},headers=headers())
    assert result.status_code==200
    assert result.json()["deliveries"][0]["status"]=="failed"

def test_telegram_status_and_test_are_admin_protected(monkeypatch):
    os.environ["VERUM_ADMIN_TOKEN"]="test-secret"
    os.environ["VERUM_TELEGRAM_BOT_TOKEN"]="dummy-token"
    os.environ["VERUM_TELEGRAM_SIGNALS_CHAT_ID"]="-1004334052427"
    status=client.get("/api/v1/portal/admin/telegram-status")
    assert status.status_code==401
    status=client.get("/api/v1/portal/admin/telegram-status",headers=headers())
    assert status.status_code==200
    assert status.json()["publisher"]=="@VERUM_AXSbot"
    assert status.json()["destinations"]["signals"] is True
    assert status.json()["destinations"]["community"] is False
    def fake_publish(self,destination,text):
        assert destination=="signals"
        assert "connectivity test" in text
        return "test-message-123"
    monkeypatch.setattr("verum_intelligence.api.portal_routes.TelegramPublisher.publish",fake_publish)
    sent=client.post("/api/v1/portal/admin/telegram-test",json={"destinations":["signals"]},headers=headers())
    assert sent.status_code==200
    assert sent.json()["telegram_message_id"]=="test-message-123"
