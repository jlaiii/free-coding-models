# Hermes Agent — free models in three commands

Hermes speaks to any OpenAI-compatible endpoint through its `custom` provider, and
ships built-in providers for Gemini, OpenRouter, and OpenCode (Zen/Go). Pick the
route that matches the provider you chose.

Docs: https://hermes-agent.nousresearch.com/docs/integrations/providers

## Option A — Groq (recommended free default)

Groq has no built-in Hermes provider, so use `custom`:

```bash
# 1. key goes in .env, never in config.yaml
printf '\nCUSTOM_API_KEY=%s\n' "$GROQ_API_KEY" >> ~/.hermes/.env

# 2. point Hermes at the endpoint
hermes config set model.provider custom
hermes config set model.base_url https://api.groq.com/openai/v1
hermes config set model.default openai/gpt-oss-120b

# 3. prove it
hermes chat -q "Reply with the single word: pong"
```

`CUSTOM_API_KEY` is Hermes's fallback env var for `model.provider: custom`
(the resolver also accepts host-gated keys for known hosts). If you keep several
custom endpoints, name them instead:

```yaml
# ~/.hermes/config.yaml
custom_providers:
  - name: groq-free
    base_url: https://api.groq.com/openai/v1
    key_env: GROQ_API_KEY
  - name: or-free
    base_url: https://openrouter.ai/api/v1
    key_env: OPENROUTER_API_KEY
```

Then select one with `hermes model` (picker) or by setting `model.provider custom`
plus the matching `model.base_url`.

## Option B — Google AI Studio (built-in `gemini` provider)

```bash
printf '\nGEMINI_API_KEY=%s\n' "$GEMINI_API_KEY" >> ~/.hermes/.env
hermes config set model.provider gemini
hermes config set model.default gemini-3.5-flash
hermes chat -q "Reply with the single word: pong"
```

`GOOGLE_API_KEY` works too. Use a Gemini API key from AI Studio, not a Gemini CLI
OAuth login — the CLI quota is not an API key.

## Option C — OpenRouter (built-in `openrouter` provider)

```bash
printf '\nOPENROUTER_API_KEY=%s\n' "$OPENROUTER_API_KEY" >> ~/.hermes/.env
hermes config set model.provider openrouter
hermes config set model.default meta/muse-ember-1.1:free
hermes chat -q "Reply with the single word: pong"
```

The `:free` suffix matters. `openrouter/free` also works as a model ID if you want
OpenRouter to pick an available free model per request.

## Option D — OpenCode Zen

Hermes has a built-in `opencode-zen` provider, and it works for **paid** Zen models
and OpenCode Go:

```bash
printf '\nOPENCODE_ZEN_API_KEY=%s\n' "$OPENCODE_ZEN_API_KEY" >> ~/.hermes/.env
hermes config set model.provider opencode-zen
hermes config set model.default gpt-5.4
```

Zen's **free** models will not work here — they are served to the OpenCode client
only and return `429 FreeUsageLimitError` everywhere else. See `docs/zen.md`.

## Add a fallback so rate limits don't stop you

Free tiers hit 429s. Chain a second free provider:

```bash
hermes fallback add      # interactive picker: choose provider + model
hermes fallback list
hermes fallback check    # verifies each entry without starting a session
```

Example chain: Groq `openai/gpt-oss-120b` → Gemini `gemini-3.5-flash` →
OpenRouter `openrouter/free`.

## Verify the whole stack

```bash
hermes doctor
hermes chat -q "Which model are you? Reply with the model name only."
python3 scripts/probe.py --provider groq --model openai/gpt-oss-120b
```

`hermes doctor` catches provider/key problems; the probe tells you whether the
endpoint itself accepts a request from your machine.

## Notes

- Settings live in `~/.hermes/config.yaml`; secrets live in `~/.hermes/.env`.
  Never put an API key in `config.yaml`.
- New CLI sessions pick up config immediately. A running gateway may need a
  restart before it uses the new model — do that when idle, not mid-conversation.
- Model IDs are provider-specific: `openai/gpt-oss-120b` on Groq,
  `gemini-3.5-flash` on Gemini, `meta/muse-ember-1.1:free` on OpenRouter. Copy the
  exact string.
- Check the dated limits in each provider doc before pointing a 24/7 agent at a
  free tier; per-day caps apply to everything Hermes does, including tools.
