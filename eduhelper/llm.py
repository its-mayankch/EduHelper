"""OpenAI-compatible model boundary; credentials never reach browser."""
import json
import os
from urllib.parse import urlsplit
import httpx

class AIError(Exception):
    pass

def configured():
    return bool(os.getenv("LLM_API_KEY", "").strip())

def _post(endpoint, data):
    if not configured():
        raise AIError("Configure LLM_API_KEY in .env to use this feature.")
    url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    try:
        with httpx.Client(timeout=90) as client:
            res = client.post(url + endpoint, json=data,
                headers={"Authorization": "Bearer " + os.environ["LLM_API_KEY"]})
            res.raise_for_status()
            return res.json()
    except (httpx.HTTPError, ValueError) as ex:
        raise AIError("The model provider returned an error. Check your API key, model, quota and network.") from ex

def complete(system, user, *, structured=False, max_tokens=3000):
    data = {"model": os.getenv("LLM_MODEL", "gpt-4o-mini"),
        "messages": [{"role":"system","content":system}, {"role":"user","content":user}],
        "temperature": 0.3, "max_tokens": max_tokens}
    if structured:
        data["response_format"] = {"type": "json_object"}
    res = _post("/chat/completions", data)
    try:
        content = res["choices"][0]["message"]["content"]
        if structured:
            return json.loads(content)
        return str(content)
    except (KeyError, IndexError, TypeError, ValueError) as ex:
        raise AIError("The LLM returned an invalid response; try again.") from ex

def embeddings(texts):
    model = os.getenv("EMBEDDING_MODEL", "").strip()
    if not model or not configured():
        return None
    res = _post("/embeddings", {"model":model, "input":texts})
    try:
        return [v["embedding"] for v in sorted(res["data"], key=lambda item:item["index"])]
    except (KeyError, TypeError, IndexError) as ex:
        raise AIError("Embedding provider returned invalid data.") from ex

def safe_url(url):
    try:
        p = urlsplit(url)
        return p.scheme in {"https", "http"} and bool(p.hostname) and not p.username and not p.password
    except ValueError:
        return False
