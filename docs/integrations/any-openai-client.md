# Any OpenAI-compatible client

Every app below needs the same three values. The only differences are field names.

```
base_url : https://api.groq.com/openai/v1
api_key  : $GROQ_API_KEY
model    : openai/gpt-oss-120b
```

Provider alternatives:

| Provider | base_url | key page |
|---|---|---|
| Groq | `https://api.groq.com/openai/v1` | https://console.groq.com/keys |
| Google AI Studio | `https://generativelanguage.googleapis.com/v1beta/openai/` | https://aistudio.google.com/apikey |
| OpenRouter | `https://openrouter.ai/api/v1` | https://openrouter.ai/keys |
| OpenCode Zen (paid only) | `https://opencode.ai/inference/openai/v1` | https://opencode.ai/console |

## curl — the five-second test

```bash
curl -s https://api.groq.com/openai/v1/chat/completions \
  -H "Authorization: Bearer $GROQ_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"openai/gpt-oss-120b",
       "messages":[{"role":"user","content":"say pong"}],
       "max_tokens":16}'
```

If that returns a completion, every app below will work. If it returns 401/403/404,
fix the key/URL/model first — the app is not the problem.

## Cline (VS Code)

Settings → API Configuration:

- **API Provider:** `OpenAI Compatible`
- **Base URL:** `https://api.groq.com/openai/v1`
- **API Key:** your Groq key
- **Model ID:** `openai/gpt-oss-120b`
- **Context window:** 131072 (Groq) — set it manually; Cline guesses low otherwise.

Leave "Supports Images" off for text-only models. Cline needs tool calling; the
Groq gpt-oss and Qwen models support it, the prompt-guard models do not.

## Roo Code (VS Code)

Same fields as Cline: provider `OpenAI Compatible`, base URL, key, model ID.
Roo additionally lets you set a per-mode model — use the free model for `Ask`/`Code`
and keep a paid model for `Architect` if you have one.

## aider

```bash
export OPENAI_API_KEY="$GROQ_API_KEY"
aider --openai-api-base https://api.groq.com/openai/v1 \
      --model openai/openai/gpt-oss-120b
```

aider prefixes model names with the litellm provider (`openai/`), so a namespaced
Groq ID becomes `openai/openai/gpt-oss-120b`. Persist it in `.aider.conf.yml`:

```yaml
openai-api-base: https://api.groq.com/openai/v1
model: openai/openai/gpt-oss-120b
```

## Continue (VS Code / JetBrains)

`~/.continue/config.yaml`:

```yaml
models:
  - name: Groq GPT-OSS 120B
    provider: openai
    model: openai/gpt-oss-120b
    apiBase: https://api.groq.com/openai/v1
    apiKey: ${{ secrets.GROQ_API_KEY }}
    roles:
      - chat
      - edit
      - apply
```

## opencode

Built-in provider block in `opencode.json`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "provider": {
    "groq": {
      "npm": "@ai-sdk/openai-compatible",
      "options": {
        "baseURL": "https://api.groq.com/openai/v1",
        "apiKey": "{env:GROQ_API_KEY}"
      },
      "models": {
        "openai/gpt-oss-120b": { "name": "GPT-OSS 120B (Groq free)" }
      }
    }
  }
}
```

For OpenCode Zen's own free models you don't need any of this — `/connect` with
your OpenCode account and `/models`.

## OpenAI SDK

Python:

```python
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1",
)
print(client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[{"role": "user", "content": "say pong"}],
    max_tokens=16,
).choices[0].message.content)
```

Node:

```js
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.GROQ_API_KEY,
  baseURL: "https://api.groq.com/openai/v1",
});
```

## Local models — no key, no quota

If the goal is "free" rather than "hosted", a local model removes every limit:

| Runtime | base_url | Notes |
|---|---|---|
| Ollama | `http://localhost:11434/v1` | `ollama pull qwen3-coder`; key can be any string |
| llama.cpp server | `http://localhost:8080/v1` | `llama-server -m model.gguf --port 8080` |
| LM Studio | `http://localhost:1234/v1` | enable the local server in the app |

Same three fields, no account, no rate limit — the trade is your hardware and a
smaller model. For coding agents, a 27B–32B coder model at Q4 is the practical floor.

## Compatibility checklist

Before blaming the app, confirm the model supports what the app needs:

- **Tool calling / function calling** — required by Cline, Roo, opencode, aider's
  edit formats. Prompt-guard, embedding, and speech models do not support it.
- **Context window** — set it explicitly in the client. Free models range from 4K
  (Orpheus TTS) to 4.19M (SubQ Savant).
- **Vision** — only models whose catalog entry lists image input.
- **Streaming** — all four providers stream SSE on `/chat/completions`.
