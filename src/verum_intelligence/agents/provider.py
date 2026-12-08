from typing import Protocol
import httpx

class AgentProvider(Protocol):
    def complete(self, *, system: str, user: str) -> str: ...

class XAIProvider:
    """xAI adapter using the OpenAI-compatible chat completions endpoint."""
    def __init__(self, api_key: str, base_url: str, model: str, timeout: float = 45.0):
        self.api_key, self.base_url, self.model, self.timeout = api_key, base_url.rstrip("/"), model, timeout
    def complete(self, *, system: str, user: str) -> str:
        response = httpx.post(f"{self.base_url}/chat/completions", headers={"Authorization": f"Bearer {self.api_key}"}, json={"model": self.model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}], "temperature": 0.2}, timeout=self.timeout)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
