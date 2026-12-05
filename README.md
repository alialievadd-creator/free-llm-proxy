# free-llm-proxy

A small FastAPI proxy that puts several free LLM providers behind one OpenAI-compatible API. If one provider hits its rate limit, the proxy automatically tries the next one.

## Features

- One endpoint for Groq, OpenRouter and Gemini
- Round-robin between providers
- Automatic fallback when a provider fails or is rate limited
- API keys are read from environment variables (never stored in code)

## Installation

```
git clone https://github.com/alialievadd-creator/free-llm-proxy.git
cd free-llm-proxy
pip install fastapi uvicorn httpx
```

## Configuration

Set at least one API key (Windows CMD):

```
set GROQ_API_KEY=your_key
set OPENROUTER_API_KEY=your_key
set GEMINI_API_KEY=your_key
```

## Run

```
uvicorn main:app --reload
```

Open http://localhost:8000 - you should see `"status": "ok"`.

## Usage

Any OpenAI-compatible client works. Example with Python:

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="anything")
reply = client.chat.completions.create(
    model="auto",
    messages=[{"role": "user", "content": "Hello!"}],
)
print(reply.choices[0].message.content)
```

## Roadmap

- [ ] Streaming support
- [ ] More providers
- [ ] Tests

## License

MIT
