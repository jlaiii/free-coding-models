# OpenRouter — zero-price models and the free router

**Checked 2026-12-12.** One key, one endpoint, many model IDs priced at $0. Good
when you want provider variety without collecting four API keys.

## Setup

1. Create a key: https://openrouter.ai/keys
2. Export it:

   ```bash
   export OPENROUTER_API_KEY="sk-or-v1-..."
   ```

3. Base URL: `https://openrouter.ai/api/v1`

Optional attribution headers (they show up on your OpenRouter dashboard):

```
HTTP-Referer: https://github.com/jlaiii/free-coding-models
X-Title: free-coding-models
```

## Zero-price models (live catalog)

<!-- BEGIN:OPENROUTER_TABLE -->
| Model | Model ID | Context | Input | Tools |
|---|---|---|---|---|
| Google: Gemma 4 26B A4B  (free) | `google/gemma-4-26b-a4b-it:free` | 262,144 | image, text, video | yes |
| Google: Gemma 4 31B (free) | `google/gemma-4-31b-it:free` | 262,144 | image, text, video | yes |
| LiquidAI: LFM3-1.7B (free) | `liquid/lfm-3-1.7b:free` | 262,144 | text | yes |
| Meta: Muse Ember 1.1 (free) | `meta/muse-ember-1.1:free` | 1,048,576 | text, image, video, file, audio | yes |
| NVIDIA: Nemotron 3 Nano Omni (free) | `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` | 256,000 | text, audio, image, video | yes |
| NVIDIA: Nemotron 3 Ultra (free) | `nvidia/nemotron-3-ultra-550b-a55b:free` | 1,000,000 | text | yes |
| NVIDIA: Nemotron 3.5 Lightning (free) | `nvidia/nemotron-3.5-lightning:free` | 1,000,000 | text | yes |
| NVIDIA: Nemotron 3.5 Super VL (free) | `nvidia/nemotron-3.5-super-vl:free` | 1,000,000 | text, image, video | yes |
| Free Models Router | `openrouter/free` | 200,000 | text, image | yes |
| Recursive: Flint 1.1 (free) | `recursive/flint-v1.1:free` | 262,144 | text | yes |
| ScaleDown: Toolcall (free) | `scaledown/toolcall:free` | 1,000,000 | text | yes |
| Z.ai: GLM 5.3 (free) | `z-ai/glm-5.3:free` | 1,048,576 | text | yes |
| Recursive: Flint Latest (free) | `~recursive/flint-latest:free` | 262,144 | text | yes |
| Z.ai: GLM Latest (free) | `~z-ai/glm-latest:free` | 1,048,576 | text | yes |
<!-- END:OPENROUTER_TABLE -->

`openrouter/free` is a router, not a model: it picks an available free model for
the request. Names ending in `:free` are the free variant of a model that also has
a paid variant.

## Limits

- Free variants have a **daily request cap per key**. The exact number is shown in
  `GET https://openrouter.ai/api/v1/key` under `free_model_daily_requests`, and it
  moves with account history.
- OpenRouter's docs: "On free variants, purchase at least 10 credits to raise your
  daily limit, or switch to the paid variant of the model, which has no
  platform-level request cap." (https://openrouter.ai/docs/api-reference/limits)
- 429 responses carry `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and
  `X-RateLimit-Reset` when OpenRouter itself is the limiter.
- A negative credit balance blocks even free models (`402`).

## Working requests

```bash
# how much free quota is left today
curl -s https://openrouter.ai/api/v1/key \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" | jq '.data.free_model_daily_requests'

# chat with a specific free model
curl -s https://openrouter.ai/api/v1/chat/completions \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"meta/muse-ember-1.1:free",
       "messages":[{"role":"user","content":"say pong"}],
       "max_tokens":16}'

# let OpenRouter choose a free model
curl -s https://openrouter.ai/api/v1/chat/completions \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"openrouter/free","messages":[{"role":"user","content":"say pong"}]}'

python3 scripts/probe.py --provider openrouter --model openrouter/free
```

## Quirks

- Free variants are frequently rate-limited upstream too; OpenRouter retries other
  providers automatically, but a slow free model is normal.
- Some free IDs are previews and disappear. Pin one only after checking
  `data/openrouter_free_models.json`.
- Prices are strings in the API (`"0"`), not numbers — parse accordingly.
- OpenRouter may route to providers that train on requests; check each model's
  data policy if that matters.
