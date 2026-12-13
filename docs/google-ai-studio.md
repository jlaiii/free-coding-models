# Google AI Studio — Gemini API free tier

**Checked 2026-12-12.** No credit card. 17 free models, 1M-token context on the
Gemini ones, OpenAI-compatible endpoint so any client can use it.

Two different things share the "Gemini" name:

- **Gemini API key from AI Studio** — what this doc covers. Has a free tier.
- **Google account login in Gemini CLI** — 1,000 model requests/day via Code Assist
  for individuals, but that quota lives inside Gemini CLI, not in an API key.

## Setup

1. Create a key: https://aistudio.google.com/apikey
2. Export it:

   ```bash
   export GEMINI_API_KEY="AIza..."
   ```

3. OpenAI-compatible base URL:

   ```
   https://generativelanguage.googleapis.com/v1beta/openai/
   ```

   (Native Gemini API is `https://generativelanguage.googleapis.com/v1beta/` — use
   that only if your client speaks the Gemini schema.)

## Free models

| Model | Context | RPM | RPD |
|---|---|---|---|
| `gemini-3.5-flash-lite` | 1.02M | varies | 500 |
| `gemini-3.5-flash` | 1.02M | varies | varies |
| `gemini-3.6-flash` | 1.02M | varies | varies |
| `gemini-3.7-flash` | 1.02M | varies | varies |
| `gemini-3.8-flash` | 1.02M | varies | varies |
| `gemini-3-flash-preview` | 1.02M | varies | varies |
| `gemini-3.1-flash-lite` | 1.02M | varies | varies |
| `gemini-3.1-flash-lite-preview` | 1.02M | varies | varies |
| `gemini-flash-latest` | 1.02M | varies | varies |
| `gemini-flash-lite-latest` | 1.02M | varies | varies |
| `gemini-2.5-flash` | 1.02M | varies | varies |
| `gemini-2.5-flash-lite` | 1.02M | varies | varies |
| `gemini-4-hydrogen` | 1.02M | varies | not published |
| `gemma-4-26b-a4b-it` | 256K | 30 | 14,400 |
| `gemma-4-31b-it` | 256K | 30 | 14,400 |
| `gemini-4-live` | 128K | not set | not set |
| `gemini-4-live-translate` | 16K | not set | not set |

Sources: https://ai.google.dev/gemini-api/docs/rate-limits and the AI Studio
pricing page, snapshot via freeinference.dev (2026-12-12). "Varies" means Google
publishes it per account tier in AI Studio rather than as a fixed public number.

**Not free:** Gemini 4 Argon, Carbon, and Neon are paid-tier only. Don't configure
them on a free key and expect it to work.

## Working requests

```bash
curl -s "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions" \
  -H "Authorization: Bearer $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"gemini-3.5-flash",
       "messages":[{"role":"user","content":"say pong"}],
       "max_tokens":16}'

python3 scripts/probe.py --provider gemini --model gemini-3.5-flash-lite
```

## Quirks

- Limits are **per project**, not per key, and RPD resets at midnight Pacific.
- Free-tier rate limits are lower than the paid tiers and are not guaranteed; 429s
  with `RESOURCE_EXHAUSTED` mean back off.
- Gemini thinking models accept `reasoning_effort` through the OpenAI shim
  (`low`/`medium`/`high`); `max_tokens` maps to the output cap.
- Free-tier prompts can be used to improve Google's products. Do not send
  confidential code or personal data to a free Gemini key.
- The `-live` models are for realtime audio/video sessions, not chat completions.
