# OpenCode Zen — free models and their one real limitation

**Checked 2026-12-12.** Catalog: https://opencode.ai/zen/v1/models (public JSON,
118 models total, 11 at zero cost).

OpenCode Zen is a model gateway run by the OpenCode team. It speaks the OpenAI
Chat Completions API, so on paper any app can use it. In practice its **free chat
models are served to the OpenCode client only** — see the restriction section
below before you plan anything around them.

## Endpoints

| API | Base URL |
|---|---|
| OpenAI Chat Completions | `https://opencode.ai/inference/openai/v1` |
| Legacy/zen alias | `https://opencode.ai/zen/v1` |
| OpenAI Responses (some models) | `https://opencode.ai/inference/openai/v1` |
| System One decisions (`jev-1.13-free`) | `https://opencode.ai/inference/systemone/v1` |

Model list (no auth): `GET https://opencode.ai/zen/v1/models`

Each model in that JSON declares its own `api` block — `chat-completions`,
`responses`, or `systemone`. Do not assume every free model is a chat model: three
of the eleven are not.

## Free models (live catalog)

<!-- BEGIN:ZEN_TABLE -->
| Model | Model ID | Context | Max output | Input | API |
|---|---|---|---|---|---|
| Big Pickle | `big-pickle` | 200,000 | 32,000 | text | chat-completions |
| DeepSeek V4.1 Flash Free | `deepseek-v4.1-flash-free` | 200,000 | 32,000 | text, image | chat-completions |
| Flint 1.1 Free | `flint-v1.1-free` | 262,144 | 262,144 | text | chat-completions |
| Hy4 flash Free | `hy4-flash-free` | 1,048,576 | 65,536 | text, image | chat-completions |
| Iceman Free | `iceman-free` | 262,144 | 131,072 | text | chat-completions |
| MiMo-V2.6-Flash Free | `mimo-v2.6-flash-free` | 200,000 | 32,000 | text, image, audio, video | chat-completions |
| Nemotron 3.5 Lightning Free | `nemotron-3.5-lightning-free` | 262,144 | 262,144 | text | chat-completions |
| Nemotron 3.5 Super VL Free | `nemotron-3.5-super-vl-free` | 1,048,576 | 131,072 | text, image | chat-completions |
| Jev 1.13 Free | `jev-1.13-free` | 64,000 | - | text, image | systemone |
| Muse Ember 1.1 Free | `muse-ember-1.1-free` | 1,048,576 | 270,000 | text, image, video, file | responses |
| SubQ Savant 1.4 Free | `subq-savant-1.4-free` | 4,194,304 | 4,194,304 | text, image, file | responses |
<!-- END:ZEN_TABLE -->

`Context` and `Max output` are tokens. `Input` lists the modalities the model
accepts. Models marked `responses` or `systemone` will not answer
`/chat/completions`; they need their native API shape.

### Notes on the interesting ones

- **Big Pickle** — 200K context, 32K output, reasoning + tool calling, closed
  weights. The general-purpose free default inside OpenCode.
- **DeepSeek V4.1 Flash Free** — 200K context, vision input, tool calling. Best
  free all-rounder for code reading.
- **Muse Ember 1.1 Free** — 1.05M context, 270K output, accepts video and PDF;
  Responses API only.
- **SubQ Savant 1.4 Free** — 4.19M context, 4.19M output, PDF input; Responses API
  only. The long-document option.
- **Nemotron 3.5 Super VL Free** — 1.05M context, vision, open weights.
- **MiMo V2.6 Flash Free / Hy4 Flash Free** — multimodal free routes with 1M-class
  context; useful when you need image input.
- **Iceman Free, Flint 1.1 Free** — "free for a limited time" stealth/experimental
  routes. Expect them to disappear without notice.

## The restriction, exactly

From the official docs (https://opencode.ai/docs/zen/):

> "You can also access the models directly through the following API endpoints.
> **Free-tier chat models require OpenCode; use paid models or Go from other clients.**"

Observed on 2026-12-12 with `curl`, no key, `model=big-pickle`:

```
HTTP/2 429
{"type":"error","error":{"type":"FreeUsageLimitError",
"message":"Free usage limit reached. Free models work in OpenCode (https://opencode.ai);
subscribe to OpenCode Go to keep going: https://opencode.ai/go"}}
```

Same endpoint, `model=gpt-5.4` (paid), no key:

```
HTTP/2 401
{"type":"error","error":{"type":"AuthError","message":"Missing API key."}}
```

So: the gateway works, the free tier is client-gated, and the refusal is explicit.
This repo does not document a bypass. If your app is not OpenCode, use
[Groq](groq.md), [Google AI Studio](google-ai-studio.md), or
[OpenRouter](openrouter.md) for free models instead.

## Using the free models inside OpenCode

```bash
# install (macOS/Linux)
curl -fsSL https://opencode.ai/install | bash

# or
npm install -g opencode-ai

cd /path/to/project
opencode
```

In the TUI:

1. `/connect` → choose **OpenCode** → sign in with your OpenCode account.
2. `/models` → pick a free model (the `-free` suffix, plus `big-pickle`).

Free usage has anonymous/fair-use limits, and the CLI reports when you hit them.
If you need more, OpenCode Go is $10/month ($40 for Go Plus, $20/member for Teams)
with model-specific usage windows — see https://opencode.ai/docs/console/go/.

## Using Zen paid models from another app

Paid models work from any client with an API key created in the OpenCode console
(https://opencode.ai/console). For example, in Hermes:

```bash
hermes config set model.provider opencode-zen
hermes config set model.default gpt-5.4
# OPENCODE_ZEN_API_KEY=... in ~/.hermes/.env
```

Hermes ships a built-in `opencode-zen` provider, so no custom base URL is needed.
The same shape works in any OpenAI-compatible client:

```bash
curl https://opencode.ai/inference/openai/v1/chat/completions \
  -H "Authorization: Bearer $OPENCODE_ZEN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-5.4","messages":[{"role":"user","content":"hi"}]}'
```

## Verifying your own access

```bash
python3 scripts/probe.py --provider zen --model big-pickle
```

Possible verdicts:

- `WORKS` — your key/account can use that model from a non-OpenCode client.
- `GATED` — the free-tier client restriction above.
- `QUOTA` — Go plan window exhausted.
- `AUTH` — no key reached the gateway.

The probe is the honest answer for *your* account; the docs are the policy.

## Data handling

Free tiers are not charity — they are experiments. Assume prompts on a `-free`
route may be retained or used to improve the model unless the provider's current
terms say otherwise, and keep secrets and proprietary code out of them.
