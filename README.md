# free-coding-models

Every free coding-model tier in one place: what exists right now, what it costs
(nothing), which apps can actually use it, and the exact config lines to wire it
up — for Hermes, Cline, aider, opencode, Continue, or any OpenAI-compatible client.

This repo is written to be **read by an AI agent**. Point your agent at it and say
"configure free models for me": [`AGENTS.md`](AGENTS.md) is the instruction file it
needs, and [`llms.txt`](llms.txt) is the index.

<!-- BEGIN:CATALOG_SUMMARY -->
`11` free Zen models · `12` zero-price OpenRouter models · catalog checked 2026-12-13
<!-- END:CATALOG_SUMMARY -->

## The one-screen answer

| Source | Free models | Works in any app? | Base URL | Card needed? |
|---|---|---|---|---|
| **OpenCode Zen** | 11 | **No — OpenCode client only** | `https://opencode.ai/inference/openai/v1` | no |
| **Groq** | 12 | Yes | `https://api.groq.com/openai/v1` | no |
| **Google AI Studio** (Gemini) | 17 | Yes | `https://generativelanguage.googleapis.com/v1beta/openai/` | no |
| **OpenRouter** | 12 | Yes (rate-capped) | `https://openrouter.ai/api/v1` | no |

All four speak the OpenAI Chat Completions API, which is why every integration in
this repo is roughly the same three lines: base URL, model ID, API key.

## The catch with OpenCode Zen

OpenCode Zen is the most generous-looking one — frontier-class models at $0 — but
its free chat routes are **served to the OpenCode client only**. Their docs say it
plainly:

> "Free-tier chat models require OpenCode; use paid models or Go from other clients."
> — https://opencode.ai/docs/zen/

Observed behaviour on 2026-12-12 from a non-OpenCode client, no key:

```
HTTP 429  {"type":"error","error":{"type":"FreeUsageLimitError",
"message":"Free usage limit reached. Free models work in OpenCode (https://opencode.ai);
subscribe to OpenCode Go to keep going: https://opencode.ai/go"}}
```

A paid model on the same endpoint, no key, returns `401 AuthError: Missing API key.`
So the endpoint itself is fine; the *free tier* is gated to their client. This repo
does not document, and will not help with, extracting that credential or faking the
client. If you want those models, use OpenCode. If you want free models in another
app, use the next three rows.

## Pick your path

**"I use OpenCode already."**
Nothing to do — free models are in `/models`. Details: [`docs/zen.md`](docs/zen.md).

**"I use Hermes and want free models."**
Use Groq or Google AI Studio. Two commands and a key:
[`docs/integrations/hermes.md`](docs/integrations/hermes.md).

**"I use Cline / Roo / aider / Continue / my own script."**
[`docs/integrations/any-openai-client.md`](docs/integrations/any-openai-client.md) —
each app's exact fields, plus a raw `curl` that proves the key works.

**"I want one endpoint that tries several free providers."**
Use OpenRouter's free models, or put Groq first and Gemini as the fallback
(shown for Hermes in its integration doc).

**"I want no quota at all."**
Run a local model (Ollama, llama.cpp, LM Studio). Same OpenAI-compatible shape,
no key, no limits — see the last section of the any-client doc.

## Point an AI at this repo

Give the agent this URL:

```
https://github.com/jlaiii/free-coding-models
```

and one sentence: *"Read AGENTS.md and configure my app to use a free model."*

The agent is instructed to: identify your app, read the matching integration
doc, pick a provider that is actually allowed in your client, ask you for the API
key (never invent one), write the config, then verify with
`scripts/probe.py` and report the exact model, endpoint, and limits.

## What's in here

```
README.md                     this file
AGENTS.md                     instructions for AI agents configuring an app
llms.txt                      compact index for LLMs
docs/
  zen.md                      OpenCode Zen: full free catalog + the client restriction
  groq.md                     Groq free tier: models, limits, quirks
  google-ai-studio.md         Gemini API free tier via AI Studio keys
  openrouter.md               OpenRouter zero-price models + `openrouter/free`
  integrations/
    hermes.md                 Hermes Agent: custom provider, fallback, verification
    any-openai-client.md      Cline, Roo, aider, Continue, opencode, OpenAI SDK, curl
data/
  zen_free_models.json        machine-readable Zen free catalog (auto-synced)
  openrouter_free_models.json machine-readable OpenRouter free catalog (auto-synced)
  groq_free_models.json       curated Groq snapshot (source + date in file)
  google_free_models.json     curated Google AI Studio snapshot (source + date in file)
scripts/
  sync_catalog.py             refresh data/ and the tables in docs/ from live catalogs
  probe.py                    test any endpoint+model and explain the error
```

## Keeping it accurate

Free tiers rot fast — GitHub Models was retired in July 2026, Qwen Code's free
OAuth login ended, Cerebras moved to a paid trial. So every number here carries a
date, and the two catalogs that expose public model lists are synced from the
source rather than hand-typed:

```bash
python3 scripts/sync_catalog.py          # refresh data/ + docs tables
python3 scripts/sync_catalog.py --check  # exit 1 if committed data is stale
python3 scripts/probe.py --provider groq --model openai/gpt-oss-120b
```

A GitHub Action runs the sync weekly and commits the diff
([`.github/workflows/sync-catalog.yml`](.github/workflows/sync-catalog.yml)).

## Ground rules

- **No credential extraction, no client spoofing.** If a provider gates a free
  tier to its own app, that is documented here as a boundary, not a puzzle.
- **Free tiers train on your data more often than paid tiers.** Don't paste
  secrets or proprietary code into a free endpoint without reading its terms.
- **Limits change without notice.** Treat every rate limit here as a snapshot
  with a date, and check the provider's page before you build a workflow on it.

## Sources

- OpenCode Zen catalog: https://opencode.ai/zen/v1/models · docs: https://opencode.ai/docs/zen/
- Groq rate limits: https://console.groq.com/docs/rate-limits · keys: https://console.groq.com/keys
- Gemini API rate limits: https://ai.google.dev/gemini-api/docs/rate-limits · keys: https://aistudio.google.com/apikey
- OpenRouter limits: https://openrouter.ai/docs/api-reference/limits · keys: https://openrouter.ai/keys

MIT licensed. Not affiliated with any provider.
