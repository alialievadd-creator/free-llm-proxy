import os
import itertools

import httpx
from fastapi import FastAPI, HTTPException, Request

app = FastAPI(title="free-llm-proxy")

# Free providers with OpenAI-compatible APIs.
# Keys come from environment variables, never hardcode them.
PROVIDERS = [
    {
        "name": "groq",
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "key_env": "GROQ_API_KEY",
        "model": "llama-3.3-70b-versatile",
    },
    {
        "name": "openrouter",
        "url": "https://openrouter.ai/api/v1/chat/completions",
        "key_env": "OPENROUTER_API_KEY",
        "model": "meta-llama/llama-3.3-70b-instruct:free",
    },
    {
        "name": "gemini",
        "url": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
        "key_env": "GEMINI_API_KEY",
        "model": "gemini-2.0-flash",
    },
]

_counter = itertools.count()


def active_providers():
    return [p for p in PROVIDERS if os.getenv(p["key_env"])]


@app.get("/")
def root():
    return {"status": "ok", "providers": [p["name"] for p in active_providers()]}


@app.post("/v1/chat/completions")
async def chat(request: Request):
    body = await request.json()
    body["stream"] = False

    active = active_providers()
    if not active:
        raise HTTPException(500, "No API keys set. Set GROQ_API_KEY, OPENROUTER_API_KEY or GEMINI_API_KEY.")

    # Round-robin: start from a different provider each request
    start = next(_counter) % len(active)
    order = active[start:] + active[:start]

    errors = []
    async with httpx.AsyncClient(timeout=60) as client:
        for p in order:
            payload = {**body, "model": p["model"]}
            headers = {"Authorization": f"Bearer {os.getenv(p['key_env'])}"}
            try:
                r = await client.post(p["url"], json=payload, headers=headers)
            except httpx.HTTPError as e:
                errors.append(f"{p['name']}: {e}")
                continue
            if r.status_code == 200:
                return r.json()
            errors.append(f"{p['name']}: HTTP {r.status_code}")

    raise HTTPException(502, "All providers failed: " + "; ".join(errors))
