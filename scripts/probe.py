#!/usr/bin/env python3
"""Probe any OpenAI-compatible endpoint with a real (tiny) chat request.

The point is to answer "will this free model actually work in my app?" with
evidence instead of hope, and to translate provider errors into plain English.

Examples:
    # OpenCode Zen (free models are expected to refuse non-OpenCode clients)
    python3 scripts/probe.py --provider zen --model big-pickle

    # Groq free tier
    python3 scripts/probe.py --provider groq --model openai/gpt-oss-120b

    # Google AI Studio free tier
    python3 scripts/probe.py --provider gemini --model gemini-3.5-flash-lite

    # Any custom endpoint
    python3 scripts/probe.py --base-url https://example.com/v1 --model my-model --key-env MY_KEY

    # Just list models the endpoint advertises
    python3 scripts/probe.py --provider zen --list

Exit codes: 0 success, 2 auth problem, 3 rate limited, 4 other failure.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

PRESETS = {
    "zen": {
        "base_url": "https://opencode.ai/inference/openai/v1",
        "key_env": "OPENCODE_API_KEY",
        "note": "Free-tier chat models on Zen are served to the OpenCode client only.",
    },
    "groq": {"base_url": "https://api.groq.com/openai/v1", "key_env": "GROQ_API_KEY"},
    "gemini": {"base_url": "https://generativelanguage.googleapis.com/v1beta/openai/", "key_env": "GEMINI_API_KEY"},
    "openrouter": {"base_url": "https://openrouter.ai/api/v1", "key_env": "OPENROUTER_API_KEY"},
    "openai": {"base_url": "https://api.openai.com/v1", "key_env": "OPENAI_API_KEY"},
}

GREEN, RED, YELLOW, DIM, RESET = "\033[32m", "\033[31m", "\033[33m", "\033[2m", "\033[0m"


def colour(text: str, code: str, enabled: bool) -> str:
    return f"{code}{text}{RESET}" if enabled else text


def request(url: str, key: str | None, payload: dict | None = None, timeout: int = 60):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "free-coding-models-probe/1.0")
    if key:
        req.add_header("Authorization", f"Bearer {key}")
    started = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", "replace")
            return resp.status, body, time.time() - started
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        return exc.code, body, time.time() - started
    except urllib.error.URLError as exc:
        return 0, json.dumps({"error": {"message": f"connection failed: {exc.reason}"}}), time.time() - started
    except TimeoutError:
        return 0, json.dumps({"error": {"message": "request timed out"}}), time.time() - started


def classify(status: int, body: str) -> tuple[str, str, int]:
    """Return (verdict, explanation, exit_code)."""
    lowered = body.lower()
    try:
        parsed = json.loads(body)
    except json.JSONDecodeError:
        parsed = {}
    err = parsed.get("error") if isinstance(parsed, dict) else None
    err_type = ""
    if isinstance(err, dict):
        err_type = str(err.get("type") or err.get("code") or "").lower()
    message = ""
    if isinstance(err, dict):
        message = str(err.get("message") or "")
    elif isinstance(err, str):
        message = err

    if status == 200:
        return "WORKS", "The endpoint answered a real chat request.", 0
    if status == 401:
        return "AUTH", f"Missing or rejected API key. {message}".strip(), 2
    if status == 400 and any(t in (message or body).lower() for t in ("authorization", "api key", "api_key")):
        return "AUTH", f"Endpoint wants an API key and did not get a usable one. {message or body[:200]}".strip(), 2
    if status == 403:
        return "FORBIDDEN", f"Key is valid but not allowed to use this model/region. {message}".strip(), 2
    if status == 404:
        return "NOT FOUND", f"Wrong base URL or unknown model ID. {message}".strip(), 4
    if status == 429 and "freeusagelimiterror" in err_type:
        return (
            "GATED",
            "Zen free tier answered with FreeUsageLimitError. Free chat models on Zen are served to the "
            "OpenCode client only; other apps get this refusal by design. Use a paid/Go key, or use a "
            "free provider that allows any client (Groq, Google AI Studio, OpenRouter free).",
            3,
        )
    if status == 429 and "gousagelimiterror" in err_type:
        return "QUOTA", "OpenCode Go plan window is exhausted for this key.", 3
    if status == 429:
        return "RATE LIMIT", f"Provider-side rate limit or free-tier cap hit. {message}".strip(), 3
    if status in (500, 502, 503, 504):
        return "PROVIDER", f"Upstream provider error ({status}). Retry later. {message}".strip(), 4
    return "FAILED", f"HTTP {status}. {message or body[:300]}", 4


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--provider", choices=sorted(PRESETS), help="preset base URL + key env var")
    ap.add_argument("--base-url", help="override base URL")
    ap.add_argument("--model", help="model ID to test")
    ap.add_argument("--key-env", help="env var holding the API key (default: provider preset)")
    ap.add_argument("--api-key", help="API key directly (avoid: shows up in shell history)")
    ap.add_argument("--prompt", default="Reply with the single word: pong")
    ap.add_argument("--max-tokens", type=int, default=16)
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--list", action="store_true", help="GET /models and print IDs")
    ap.add_argument("--no-colour", action="store_true")
    args = ap.parse_args()

    use_colour = sys.stdout.isatty() and not args.no_colour
    preset = PRESETS.get(args.provider or "", {})
    base_url = (args.base_url or preset.get("base_url") or "").rstrip("/")
    if not base_url:
        ap.error("provide --provider or --base-url")

    key_env = args.key_env or preset.get("key_env")
    key = args.api_key or (os.environ.get(key_env) if key_env else None)
    key_origin = "flag" if args.api_key else (f"${key_env}" if key and key_env else "none")

    print(f"{DIM}endpoint:{RESET} {base_url}")
    print(f"{DIM}key:{RESET}      {'present via ' + key_origin if key else 'none (anonymous request)'}")
    if preset.get("note"):
        print(f"{DIM}note:{RESET}     {preset['note']}")

    if args.list:
        status, body, elapsed = request(f"{base_url}/models", key, timeout=args.timeout)
        print(f"{DIM}GET /models -> HTTP {status} in {elapsed:.2f}s{RESET}")
        if status == 200:
            try:
                data = json.loads(body).get("data", [])
                print("\n".join(m.get("id", "?") for m in data))
                return 0
            except json.JSONDecodeError:
                print(body[:1000])
                return 4
        verdict, explanation, code = classify(status, body)
        print(colour(f"{verdict}: {explanation}", RED, use_colour))
        return code

    if not args.model:
        ap.error("--model is required unless --list is used")

    payload = {
        "model": args.model,
        "messages": [{"role": "user", "content": args.prompt}],
        "max_tokens": args.max_tokens,
    }
    status, body, elapsed = request(f"{base_url}/chat/completions", key, payload, timeout=args.timeout)
    verdict, explanation, exit_code = classify(status, body)
    tone = GREEN if exit_code == 0 else (YELLOW if exit_code == 3 else RED)
    print(f"\n{colour(verdict, tone, use_colour)}  ({elapsed:.2f}s, HTTP {status})")
    print(explanation)

    if status == 200:
        try:
            parsed = json.loads(body)
            content = parsed["choices"][0]["message"].get("content") or ""
            usage = parsed.get("usage") or {}
            print(f"{DIM}model:{RESET} {parsed.get('model')}")
            print(f"{DIM}usage:{RESET} {json.dumps(usage) if usage else 'not reported'}")
            print(f"{DIM}reply:{RESET} {content.strip()[:300]}")
        except (json.JSONDecodeError, KeyError, IndexError):
            print(f"{DIM}body:{RESET} {body[:500]}")
    elif args.model:
        print(f"{DIM}tip:{RESET} run with --list to see the model IDs this endpoint advertises")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
