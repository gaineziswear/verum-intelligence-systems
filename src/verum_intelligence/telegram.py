from __future__ import annotations
import os
import httpx

DESTINATIONS=("signals","community","operations")
ENV_KEYS={"signals":"VERUM_TELEGRAM_SIGNALS_CHAT_ID","community":"VERUM_TELEGRAM_COMMUNITY_CHAT_ID","operations":"VERUM_TELEGRAM_OPERATIONS_CHAT_ID"}

class TelegramPublisher:
    """Explicit, approval-gated Telegram publisher. Missing credentials fail closed."""
    def __init__(self, token:str|None=None):
        self.token=token or os.getenv("VERUM_TELEGRAM_BOT_TOKEN","")
    def configured_destinations(self):
        return {name:bool(self.token and os.getenv(key)) for name,key in ENV_KEYS.items()}
    def publish(self,destination:str,text:str):
        if destination not in DESTINATIONS: raise ValueError("Unknown Telegram destination.")
        chat_id=os.getenv(ENV_KEYS[destination],"")
        if not self.token or not chat_id: raise RuntimeError(f"Telegram destination '{destination}' is not configured.")
        response=httpx.post(f"https://api.telegram.org/bot{self.token}/sendMessage",json={"chat_id":chat_id,"text":text,"disable_web_page_preview":True},timeout=20)
        response.raise_for_status(); data=response.json()
        if not data.get("ok"): raise RuntimeError("Telegram API rejected the message.")
        return str(data["result"]["message_id"])
