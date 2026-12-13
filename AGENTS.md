# AGENTS.md — how an AI agent should use this repo

You are configuring an application to use free coding models. Follow this file.
It is deliberately strict: most mistakes here come from assuming a free tier is
usable everywhere, or from inventing a key that was never issued.

## 1. Ask two questions before touching anything

1. **Which app is being configured?** (Hermes, opencode, Cline, Roo, aider,
   Continue, a script of your own, something else.)
2. **Is this for a coding agent loop, or general chat?** Coding loops need tool
   calling and long context; general chat does not.

Do not write any config until you know the app. Config formats differ enough that
a guess will silently break the app.

## 2. Route by app

| App | Doc to read |
|---|---|
| Hermes Agent | `docs/integrations/hermes.md` |
| opencode | `docs/zen.md` (free models live inside opencode) |
| Cline, Roo Code, aider, Continue, OpenAI SDK, curl | `docs/integrations/any-openai-client.md` |
| Anything else OpenAI-compatible | `docs/integrations/any-openai-client.md` |

## 3. Route by provider — hard constraints

| Provider | Use it when | Never do this |
|---|---|---|
| **Groq** (`https://api.groq.com/openai/v1`) | Default choice for free + any client. Fast, tool calling, no card. | Don't assume a model ID from 2025 still exists; list models first. |
| **Google AI Studio** (`https://generativelanguage.googleapis.com/v1beta/openai/`) | Long context, vision, strong free Flash models. | Don't use Gemini 4 Argon/Carbon/Neon — they are not free tier. |
| **OpenRouter** (`https://openrouter.ai/api/v1`) | One key, many free IDs, or `openrouter/free` auto-routing. | Don't promise "unlimited"; free variants have a daily request cap. |
| **OpenCode Zen** (`https://opencode.ai/inference/openai/v1`) | Only when the app *is* OpenCode. | **Never** point another client at Zen free models or try to spoof the OpenCode client. It returns 429 `FreeUsageLimitError` by design, and bypassing it violates the provider's terms. |

If the user asks for Zen free models inside Hermes/Cline/aider, say this once,
plainly: *Zen's free chat models are served to the OpenCode client only; in another
app they return 429. I can configure Groq, Gemini, or OpenRouter free instead, or
Zen paid/Go with their key.* Then proceed with an allowed option.

## 4. Get the key from the user — never invent one

Keys come from the provider's console, and only the user can create them:

- Groq: https://console.groq.com/keys
- Google AI Studio: https://aistudio.google.com/apikey
- OpenRouter: https://openrouter.ai/keys
- OpenCode: https://opencode.ai/auth

Ask the user to paste the key into the app's secret store (`~/.hermes/.env`,
Cline's settings, `export`, etc.). Do not put keys in config files that are
committed, do not guess a key format, and do not claim a key works without a probe.

## 5. Model choice defaults

Use these unless the user asks otherwise:

| Need | Model ID | Provider |
|---|---|---|
| Best free coding default | `openai/gpt-oss-120b` | Groq |
| Fast/cheap loop, high daily volume | `llama-3.1-8b-instant` | Groq |
| Huge context (1M) | `gemini-3.5-flash` | Google AI Studio |
| Free with no account | `openrouter/free` | OpenRouter |

Verify IDs against `data/*.json` or the provider's `/models` endpoint first — free
catalogs change monthly.

## 6. Write config, then prove it

1. Make the smallest config change that works (one provider, one model).
2. Keep the previous config recoverable (note the old values in your reply).
3. Run a real request:

   ```bash
   python3 scripts/probe.py --provider groq --model openai/gpt-oss-120b
   ```

   A probe verdict of `WORKS` is the only acceptable proof. `GATED`, `RATE LIMIT`,
   `AUTH`, and `NOT FOUND` each have a plain-English explanation — report it as-is.
4. Report: app, provider, base URL, model ID, key env var (not the key), probe
   result, and the dated limits you relied on.

## 7. Failure handling

| Symptom | Meaning | Action |
|---|---|---|
| 401 `AuthError: Missing API key` | No credential reached the endpoint | Fix the env var / key field, retest |
| 403 | Key valid, model or region blocked | Pick another model; check provider console |
| 404 | Wrong base URL or model ID | `--list` the endpoint; correct the ID |
| 429 `FreeUsageLimitError` | Zen free tier, non-OpenCode client | Stop. Use an allowed provider |
| 429 otherwise | Free-tier cap hit | Back off, switch model, or use a fallback provider |
| 5xx | Provider incident | Retry later; don't rewrite config |

## 8. Privacy rule

Free tiers frequently reserve the right to train on requests. Before configuring a
free endpoint for a user who handles client data, health data, or credentials, state
that in one sentence and let them choose. Do not silently route sensitive work to a
free model.

## 9. Scope rule

Do what was asked: configure the app the user named, with the provider they chose or
the default above. Do not refactor their project, install unrelated tooling, or add
"helpful" extras without asking.
