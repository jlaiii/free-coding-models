#!/usr/bin/env python3
"""Refresh the free-model catalogs in data/ and the tables in docs/.

Sources are public catalog endpoints, no auth needed:
  * OpenCode Zen  https://opencode.ai/zen/v1/models
  * OpenRouter    https://openrouter.ai/api/v1/models

Usage:
    python3 scripts/sync_catalog.py            # rewrite data/ + docs tables
    python3 scripts/sync_catalog.py --check    # exit 1 if committed data is stale

Stdlib only, so it runs anywhere Python 3.9+ does.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
UA = {"User-Agent": "free-coding-models/1.0 (+https://github.com/jlaiii/free-coding-models)"}
TIMEOUT = 45
ZEN_MODELS = "https://opencode.ai/zen/v1/models"
OPENROUTER_MODELS = "https://openrouter.ai/api/v1/models"
ZEN_CHAT_BASE = "https://opencode.ai/inference/openai/v1"


def get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        raw = resp.read().decode("utf-8", "replace")
    return json.loads(raw, strict=False)


def price_is_zero(value) -> bool:
    try:
        return float(value) == 0.0
    except (TypeError, ValueError):
        return False


def zen_is_free(model: dict) -> bool:
    text = (model.get("cost") or {}).get("text") or {}
    inp = (text.get("input") or {}).get("price")
    out = (text.get("output") or {}).get("price")
    return price_is_zero(inp) and price_is_zero(out)


def collect_zen() -> dict:
    payload = get_json(ZEN_MODELS)
    models = []
    for m in payload.get("data", []):
        if not zen_is_free(m):
            continue
        api = m.get("api") or {}
        protocols = sorted(api.keys())
        chat = api.get("chat-completions") or {}
        limit = m.get("limit") or {}
        models.append({
            "id": m["id"],
            "name": m.get("name") or m["id"],
            "description": m.get("description") or "",
            "context": limit.get("context"),
            "max_output": limit.get("output"),
            "input_modalities": ((m.get("modalities") or {}).get("input") or []),
            "open_weights": m.get("open_weights"),
            "protocols": protocols,
            "base_url": chat.get("base_url") or (api.get("responses") or {}).get("base_url") or (api.get("systemone") or {}).get("base_url"),
            "recommended_api": m.get("recommended_api"),
            "release_date": m.get("release_date"),
        })
    models.sort(key=lambda x: (x["protocols"] != ["chat-completions"], x["name"].lower()))
    return {
        "provider": "opencode-zen",
        "source": ZEN_MODELS,
        "checked": dt.date.today().isoformat(),
        "chat_base_url": ZEN_CHAT_BASE,
        "free_count": len(models),
        "models": models,
    }


def collect_openrouter() -> dict:
    payload = get_json(OPENROUTER_MODELS)
    models = []
    for m in payload.get("data", []):
        pricing = m.get("pricing") or {}
        if not (price_is_zero(pricing.get("prompt")) and price_is_zero(pricing.get("completion"))):
            continue
        arch = m.get("architecture") or {}
        outputs = arch.get("output_modalities") or ["text"]
        if "text" not in outputs or "audio" in outputs:
            continue  # keep chat/text models; music and TTS routes are not coding models
        models.append({
            "id": m["id"],
            "name": m.get("name") or m["id"],
            "context": m.get("context_length"),
            "max_output": (m.get("top_provider") or {}).get("max_completion_tokens"),
            "input_modalities": arch.get("input_modalities") or [],
            "output_modalities": arch.get("output_modalities") or [],
            "supports_tools": "tools" in (m.get("supported_parameters") or []),
        })
    models.sort(key=lambda x: x["id"])
    return {
        "provider": "openrouter",
        "source": OPENROUTER_MODELS,
        "checked": dt.date.today().isoformat(),
        "base_url": "https://openrouter.ai/api/v1",
        "free_count": len(models),
        "models": models,
    }


def fmt_int(value) -> str:
    if not value:
        return "-"
    return f"{int(value):,}"


def short_modalities(mods: list[str]) -> str:
    labels = []
    for m in mods:
        m = m.split("/")[0]
        if m == "text":
            labels.append("text")
        elif m == "image":
            labels.append("image")
        elif m == "audio":
            labels.append("audio")
        elif m == "video":
            labels.append("video")
        elif m in ("file", "application"):
            labels.append("file")
        else:
            labels.append(m)
    seen = []
    for label in labels:
        if label not in seen:
            seen.append(label)
    return ", ".join(seen) or "-"


def zen_table(catalog: dict) -> str:
    lines = [
        "| Model | Model ID | Context | Max output | Input | API |",
        "|---|---|---|---|---|---|",
    ]
    for m in catalog["models"]:
        lines.append(
            f"| {m['name']} | `{m['id']}` | {fmt_int(m['context'])} | {fmt_int(m['max_output'])} | "
            f"{short_modalities(m['input_modalities'])} | {', '.join(m['protocols']) or '-'} |"
        )
    return "\n".join(lines)


def openrouter_table(catalog: dict) -> str:
    lines = [
        "| Model | Model ID | Context | Input | Tools |",
        "|---|---|---|---|---|",
    ]
    for m in catalog["models"]:
        lines.append(
            f"| {m['name']} | `{m['id']}` | {fmt_int(m['context'])} | "
            f"{short_modalities(m['input_modalities'])} | {'yes' if m.get('supports_tools') else '-'} |"
        )
    return "\n".join(lines)


def replace_block(text: str, marker: str, body: str) -> str:
    start = f"<!-- BEGIN:{marker} -->"
    end = f"<!-- END:{marker} -->"
    if start not in text or end not in text:
        raise SystemExit(f"markers for {marker} not found")
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    return f"{head}{start}\n{body}\n{end}{tail}"


def write_json(path: pathlib.Path, payload: dict) -> bool:
    """Write only when the model list changed; keep the old checked date otherwise.

    Without this, every weekly run would bump `checked`, rewrite README, and create
    a commit even when nothing about the catalog moved.
    """
    if path.exists():
        try:
            previous = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            previous = {}
        if previous.get("models") == payload.get("models") and previous.get("free_count") == payload.get("free_count"):
            payload["checked"] = previous.get("checked", payload["checked"])
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.write_text(text, encoding="utf-8")
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="compare live catalogs with committed data; exit 1 on drift")
    args = ap.parse_args()

    try:
        zen = collect_zen()
        openrouter = collect_openrouter()
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"catalog fetch failed: {exc}", file=sys.stderr)
        return 2

    changed = []
    if write_json(DATA / "zen_free_models.json", zen):
        changed.append("data/zen_free_models.json")
    if write_json(DATA / "openrouter_free_models.json", openrouter):
        changed.append("data/openrouter_free_models.json")

    zen_doc = ROOT / "docs" / "zen.md"
    if zen_doc.exists():
        text = zen_doc.read_text(encoding="utf-8")
        new = replace_block(text, "ZEN_TABLE", zen_table(zen))
        if new != text:
            zen_doc.write_text(new, encoding="utf-8")
            changed.append("docs/zen.md")

    or_doc = ROOT / "docs" / "openrouter.md"
    if or_doc.exists():
        text = or_doc.read_text(encoding="utf-8")
        new = replace_block(text, "OPENROUTER_TABLE", openrouter_table(openrouter))
        if new != text:
            or_doc.write_text(new, encoding="utf-8")
            changed.append("docs/openrouter.md")

    readme = ROOT / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        summary = (
            f"`{zen['free_count']}` free Zen models · `{openrouter['free_count']}` zero-price OpenRouter models · "
            f"catalog checked {zen['checked']}"
        )
        new = replace_block(text, "CATALOG_SUMMARY", summary)
        if new != text:
            readme.write_text(new, encoding="utf-8")
            changed.append("README.md")

    label = "stale" if args.check and changed else "updated"
    print(f"zen={zen['free_count']} openrouter={openrouter['free_count']} -> {label}: {', '.join(changed) or 'no changes'}")
    if args.check and changed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
