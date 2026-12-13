# Groq — free tier that works in any client

**Checked 2026-12-12.** No credit card. 12 free models, OpenAI-compatible, tool
calling on the chat models.

Groq is the default recommendation in this repo: it is genuinely usable from
Hermes, Cline, aider, opencode, or a shell script, and the free tier does not
require the "right" client.

## Setup

1. Create a key: https://console.groq.com/keys
2. Export it:

   ```bash
   export GROQ_API_KEY="gsk_..."
   ```

3. Base URL: `https://api.groq.com/openai/v1`

## Free models

| Model | Context | RPM | RPD | Tokens/day |
|---|---|---|---|---|
| `llama-3.3-70b-versatile` | 131K | 30 | 1,000 | 100K |
| `llama-3.1-8b-instant` | 131K | 30 | 14,400 | 500K |
| `openai/gpt-oss-120b` | 131K | 30 | 1,000 | 200K |
| `openai/gpt-oss-20b` | 131K | 30 | 1,000 | 200K |
| `openai/gpt-oss-safeguard-20b` | 131K | 3 | 1,000 | 200K |
| `qwen/qwen3.8-27b` | 131K | 30 | 1,000 | 2M |
| `meta-llama/llama-prompt-guard-2-22m` | 512 | 30 | 14,400 | 500K |
| `meta-llama/llama-prompt-guard-2-86m` | 512 | 30 | 14,400 | 500K |
| `whisper-large-v3-turbo` | audio | 20 | 2,000 | 28.8K audio-sec/day |
| `whisper-large-v3` | audio | 20 | 2,000 | 28.8K audio-sec/day |
| `canopylabs/orpheus-v1-english` | 4K | 10 | 100 | 3.6K audio-sec/day |
| `canopylabs/orpheus-arabic-saudi` | 4K | 10 | 100 | 3.6K audio-sec/day |

Source: https://console.groq.com/docs/rate-limits, snapshot via freeinference.dev
(2026-12-12). The last four are speech models, not chat models.

**Caveat:** third-party trackers reported Groq cutting some free daily caps on
2026-12-14. Re-check the console page before you depend on a specific RPD number;
the model IDs are stable, the limits are not.

## Working requests

```bash
# list what your key can see
curl -s https://api.groq.com/openai/v1/models \
  -H "Authorization: Bearer $GROQ_API_KEY" | jq -r '.data[].id'

# real chat request
curl -s https://api.groq.com/openai/v1/chat/completions \
  -H "Authorization: Bearer $GROQ_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"openai/gpt-oss-120b",
       "messages":[{"role":"user","content":"say pong"}],
       "max_tokens":16}'

# or use the probe
python3 scripts/probe.py --provider groq --model openai/gpt-oss-120b
```

## Quirks

- Model IDs are namespaced (`openai/`, `qwen/`, `meta-llama/`), unlike Gemini and
  OpenCode. Copy the exact ID.
- Some models reject `temperature: 0`; use `0.01` if you get a 400.
- `reasoning_effort` is supported on the gpt-oss models; leave it unset for chat
  apps that don't know about it.
- 429 responses are normal on the free tier. Exponential backoff works; parallel
  agents will hit caps fast, so keep the agent loop serial.
- Groq's free tier is for development and evaluation under their terms — read them
  before running production traffic.
