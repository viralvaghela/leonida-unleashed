"""AI providers for the Leonida Unleashed companion.

Every provider answers the same call: a system prompt, a user prompt and a JSON schema in, a dict out.
The player picks the provider, model and API key in the game (AI & Voice > AI Provider); the choice is
saved to ai_settings.json next to this file (readable only by you). Keys can also come from the usual
environment variables (OPENAI_API_KEY, GEMINI_API_KEY, ...).

  claude_cli   the `claude` CLI and your Claude login (no key)          default
  anthropic    Anthropic API (official SDK)
  openai       OpenAI
  gemini       Google Gemini
  openrouter   OpenRouter (hundreds of models with one key)
  groq         Groq
  deepseek     DeepSeek
  xai          xAI Grok
  ollama       Ollama on this PC (fully local, no key)
  custom       any OpenAI-compatible server (LM Studio, llama.cpp, vLLM...)
"""

from __future__ import annotations

import json
import os
import subprocess
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETTINGS_FILE = HERE / "ai_settings.json"

# id -> label, default model, OpenAI-compatible base URL (None = own API), needs a key, env var for the key
PROVIDERS: dict[str, dict] = {
    "claude_cli": {"label": "Claude (login)", "model": "haiku", "key": False},
    "anthropic":  {"label": "Anthropic API", "model": "claude-haiku-5-5", "key": True, "env": "ANTHROPIC_API_KEY"},
    "openai":     {"label": "OpenAI", "model": "gpt-5-mini", "base": "https://api.openai.com/v1", "key": True, "env": "OPENAI_API_KEY"},
    "gemini":     {"label": "Google Gemini", "model": "gemini-2.5-flash", "key": True, "env": "GEMINI_API_KEY"},
    "openrouter": {"label": "OpenRouter", "model": "google/gemini-2.5-flash", "base": "https://openrouter.ai/api/v1", "key": True, "env": "OPENROUTER_API_KEY"},
    "groq":       {"label": "Groq", "model": "llama-3.3-70b-versatile", "base": "https://api.groq.com/openai/v1", "key": True, "env": "GROQ_API_KEY"},
    "deepseek":   {"label": "DeepSeek", "model": "deepseek-chat", "base": "https://api.deepseek.com/v1", "key": True, "env": "DEEPSEEK_API_KEY"},
    "xai":        {"label": "xAI Grok", "model": "grok-3-mini", "base": "https://api.x.ai/v1", "key": True, "env": "XAI_API_KEY"},
    "ollama":     {"label": "Ollama (local)", "model": "qwen2.5:7b", "base": "http://127.0.0.1:11434/v1", "key": False},
    "custom":     {"label": "Custom (OpenAI-compatible)", "model": "local-model", "base": "http://127.0.0.1:1234/v1", "key": False},
}


class AIError(Exception):
    pass


# ---------------------------------------------------------------------------
# Settings (provider, and per provider: key, model, base URL)
# ---------------------------------------------------------------------------

_lock = threading.Lock()
_settings: dict = {"provider": "claude_cli", "keys": {}, "models": {}, "base_urls": {}}
_downgraded: set[str] = set()  # providers that rejected json_schema; we ask for plain JSON instead


def load(default_provider: str = "claude_cli", default_cli_model: str = "haiku"):
    global _settings
    PROVIDERS["claude_cli"]["model"] = default_cli_model
    if SETTINGS_FILE.exists():
        try:
            data = json.loads(SETTINGS_FILE.read_text())
            for k in ("keys", "models", "base_urls"):
                data[k] = dict(data.get(k) or {})
            if data.get("provider") not in PROVIDERS:
                data["provider"] = default_provider
            _settings = data
            return
        except Exception:
            pass
    _settings["provider"] = default_provider if default_provider in PROVIDERS else "claude_cli"


def _save():
    tmp = SETTINGS_FILE.with_suffix(".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(_settings, f, indent=2)
    os.chmod(tmp, 0o600)
    os.replace(tmp, SETTINGS_FILE)


def current() -> dict:
    """Snapshot of the active provider's settings."""
    with _lock:
        pid = _settings["provider"]
        info = PROVIDERS[pid]
        key = _settings["keys"].get(pid) or (os.environ.get(info["env"], "") if info.get("env") else "")
        return {
            "provider": pid,
            "label": info["label"],
            "model": _settings["models"].get(pid) or info["model"],
            "base_url": _settings["base_urls"].get(pid) or info.get("base", ""),
            "key": key,
            "needs_key": info["key"],
        }


def key_hint(key: str) -> str:
    if not key:
        return "not set"
    return "set (..." + key[-4:] + ")" if len(key) > 8 else "set"


def update(provider: str | None = None, key: str | None = None, model: str | None = None,
           base_url: str | None = None) -> None:
    with _lock:
        if provider is not None:
            if provider not in PROVIDERS:
                raise AIError("unknown provider " + provider)
            _settings["provider"] = provider
        pid = _settings["provider"]
        for value, bucket in ((key, "keys"), (model, "models"), (base_url, "base_urls")):
            if value is None:
                continue
            value = value.strip()
            if value:
                _settings[bucket][pid] = value
            else:
                _settings[bucket].pop(pid, None)  # empty = back to the default
        _downgraded.discard(pid)
        if pid == "ollama" and not _settings["models"].get(pid):
            m = _ollama_pick(_settings["base_urls"].get(pid) or PROVIDERS[pid]["base"])
            if m:
                _settings["models"][pid] = m
        _save()


def _ollama_pick(base: str) -> str:
    """The default Ollama model if it's installed, else the first installed model."""
    try:
        with urllib.request.urlopen(base.rstrip("/").removesuffix("/v1") + "/api/tags", timeout=2) as r:
            names = [m["name"] for m in json.loads(r.read()).get("models", [])]
    except Exception:
        return ""
    want = PROVIDERS["ollama"]["model"]
    return want if want in names or not names else names[0]


# ---------------------------------------------------------------------------
# JSON helpers: parse whatever came back and make it fit the schema
# ---------------------------------------------------------------------------

def _extract_json(text: str) -> dict:
    text = (text or "").strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text[text.find("\n") + 1:] if "\n" in text else text
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    start, end = text.find("{"), text.rfind("}")
    if start >= 0 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            pass
    raise AIError("the model didn't answer in JSON")


def conform(schema: dict, value):
    """Coerce a parsed answer to the schema, filling gaps, so weaker models never crash the game logic."""
    t = schema.get("type")
    if "enum" in schema:
        return value if value in schema["enum"] else schema["enum"][0]
    if t == "object":
        value = value if isinstance(value, dict) else {}
        return {k: conform(sub, value.get(k)) for k, sub in schema.get("properties", {}).items()}
    if t == "array":
        items = value if isinstance(value, list) else []
        return [conform(schema.get("items", {}), v) for v in items]
    if t == "integer":
        try:
            return int(float(value))
        except (TypeError, ValueError):
            return 0
    if t == "boolean":
        if isinstance(value, str):
            return value.strip().lower() in ("true", "yes", "1")
        return bool(value)
    if t == "string":
        return "" if value is None else str(value)
    return value


def _schema_hint(schema: dict) -> str:
    return ("\n\nAnswer with ONLY one JSON object (no markdown, no extra text) that matches this JSON schema:\n"
            + json.dumps(schema, separators=(",", ":")))


# ---------------------------------------------------------------------------
# Providers
# ---------------------------------------------------------------------------

def _http_json(url: str, body: dict, headers: dict, timeout: float = 45) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")[:400]
        try:
            j = json.loads(detail)
            err = j.get("error") if isinstance(j, dict) else None
            detail = (err.get("message") if isinstance(err, dict) else err) or detail
        except Exception:
            pass
        raise _HttpError(e.code, str(detail)[:200])
    except urllib.error.URLError as e:
        raise AIError(f"can't reach {url.split('/')[2]} ({e.reason})")
    except TimeoutError:
        raise AIError("the AI took too long")


class _HttpError(AIError):
    def __init__(self, code: int, msg: str):
        super().__init__(f"HTTP {code}: {msg}")
        self.code = code
        self.msg = msg


def _friendly(e: _HttpError) -> AIError:
    if e.code in (401, 403):
        return AIError("API key rejected - check it in AI Provider")
    if e.code == 404:
        return AIError("model not found - check the model name")
    if e.code == 429:
        return AIError("rate limit / out of credits")
    return AIError(str(e)[:120])


def _call_claude_cli(cfg: dict, prompt: str, system: str, schema: dict, effort: str) -> tuple[dict, dict]:
    env = dict(os.environ)
    env.pop("ANTHROPIC_API_KEY", None)  # use the Claude login, not an API key
    cmd = [os.environ.get("CLAUDE_BIN", "claude"), "-p", prompt, "--model", cfg["model"], "--effort", effort,
           "--system-prompt", system, "--json-schema", json.dumps(schema),
           "--output-format", "json", "--tools", "", "--no-session-persistence",
           "--strict-mcp-config", "--setting-sources", ""]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60, env=env, cwd=str(HERE))
    except subprocess.TimeoutExpired:
        raise AIError("Claude took too long")
    except FileNotFoundError:
        raise AIError("claude CLI not found")
    try:
        out = json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise AIError("Claude CLI failed - are you logged in? Run: claude")
    if out.get("is_error") or not out.get("structured_output"):
        raise AIError(str(out.get("result") or out.get("subtype") or "no answer")[:80])
    u = out.get("usage") or {}
    tokens_in = u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
    return out["structured_output"], {"in": tokens_in, "out": u.get("output_tokens", 0),
                                      "cached": u.get("cache_read_input_tokens", 0),
                                      "cost": float(out.get("total_cost_usd") or 0)}


_anthropic_clients: dict[str, object] = {}


def _call_anthropic(cfg: dict, prompt: str, system: str, schema: dict, effort: str) -> tuple[dict, dict]:
    try:
        import anthropic
    except ImportError:
        raise AIError("run: companion/.venv/bin/pip install anthropic")
    if not cfg["key"]:
        raise AIError("no Anthropic API key - set one in AI Provider")
    client = _anthropic_clients.get(cfg["key"])
    if client is None:
        client = anthropic.Anthropic(api_key=cfg["key"], max_retries=1, timeout=45)
        _anthropic_clients.clear()
        _anthropic_clients[cfg["key"]] = client
    output_config = {"format": {"type": "json_schema", "schema": schema}, "effort": effort}
    kwargs = dict(model=cfg["model"], max_tokens=4000, system=system,
                  messages=[{"role": "user", "content": prompt}], output_config=output_config)
    try:
        try:
            resp = client.messages.create(**kwargs)
        except anthropic.BadRequestError as e:
            if "effort" not in str(e):
                raise
            output_config.pop("effort")  # older models don't take effort
            resp = client.messages.create(**kwargs)
    except anthropic.AuthenticationError:
        raise AIError("API key rejected - check it in AI Provider")
    except anthropic.NotFoundError:
        raise AIError("model not found - check the model name")
    except anthropic.RateLimitError:
        raise AIError("rate limit / out of credits")
    except anthropic.APIStatusError as e:
        raise AIError(f"Anthropic API error {e.status_code}")
    except anthropic.APIConnectionError:
        raise AIError("can't reach the Anthropic API")
    if resp.stop_reason == "refusal":
        raise AIError("the model declined that one")
    text = next((b.text for b in resp.content if b.type == "text"), "")
    u = resp.usage
    return _extract_json(text), {"in": u.input_tokens + (u.cache_read_input_tokens or 0) + (u.cache_creation_input_tokens or 0),
                                 "out": u.output_tokens, "cached": u.cache_read_input_tokens or 0, "cost": 0.0}


def _call_openai_compatible(cfg: dict, prompt: str, system: str, schema: dict, effort: str) -> tuple[dict, dict]:
    pid = cfg["provider"]
    if cfg["needs_key"] and not cfg["key"]:
        raise AIError(f"no {cfg['label']} API key - set one in AI Provider")
    base = cfg["base_url"].rstrip("/")
    headers = {"Authorization": "Bearer " + cfg["key"]} if cfg["key"] else {}
    if pid == "openrouter":
        headers.update({"X-Title": "Leonida Unleashed"})

    def body(mode: str) -> dict:
        sys_text = system if mode == "schema" else system + _schema_hint(schema)
        b = {"model": cfg["model"], "messages": [{"role": "system", "content": sys_text},
                                                  {"role": "user", "content": prompt}]}
        if mode == "schema":
            b["response_format"] = {"type": "json_schema",
                                    "json_schema": {"name": "answer", "strict": True, "schema": schema}}
        elif mode == "json":
            b["response_format"] = {"type": "json_object"}
        m = cfg["model"].lower()
        if pid == "openai" and (m.startswith("gpt-5") or m.startswith("o")):
            b["reasoning_effort"] = effort  # keep reasoning short: these are one-line game replies
        return b

    modes = ["json", "plain"] if pid in _downgraded else ["schema", "json", "plain"]
    last: AIError | None = None
    for mode in modes:
        try:
            out = _http_json(base + "/chat/completions", body(mode), headers, timeout=90 if pid == "ollama" else 45)
            break
        except _HttpError as e:
            last = e
            if e.code == 404 and pid == "ollama":
                picked = _ollama_pick(base)  # the model isn't pulled: use one that is
                if picked and picked != cfg["model"]:
                    with _lock:
                        _settings["models"][pid] = picked
                        _save()
                    cfg = dict(cfg, model=picked)
                    out = _http_json(base + "/chat/completions", body(mode), headers, timeout=90)
                    break
                raise AIError(f"Ollama has no model '{cfg['model']}' - run: ollama pull {cfg['model']}")
            if e.code in (400, 422) and mode != "plain":
                _downgraded.add(pid)  # this server doesn't take that response_format; try a simpler one
                continue
            raise _friendly(e)
    else:
        raise _friendly(last) if isinstance(last, _HttpError) else (last or AIError("no answer"))
    try:
        text = out["choices"][0]["message"]["content"] or ""
    except (KeyError, IndexError, TypeError):
        raise AIError("empty answer from " + cfg["label"])
    u = out.get("usage") or {}
    cached = ((u.get("prompt_tokens_details") or {}).get("cached_tokens")) or 0
    return _extract_json(text), {"in": u.get("prompt_tokens", 0), "out": u.get("completion_tokens", 0),
                                 "cached": cached, "cost": float(u.get("cost") or 0)}


def _strip_for_gemini(schema):
    """Older Gemini schema dialect: no additionalProperties."""
    if isinstance(schema, dict):
        return {k: _strip_for_gemini(v) for k, v in schema.items() if k != "additionalProperties"}
    if isinstance(schema, list):
        return [_strip_for_gemini(v) for v in schema]
    return schema


def _call_gemini(cfg: dict, prompt: str, system: str, schema: dict, effort: str) -> tuple[dict, dict]:
    if not cfg["key"]:
        raise AIError("no Gemini API key - set one in AI Provider")
    model = cfg["model"].removeprefix("models/")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    headers = {"x-goog-api-key": cfg["key"]}

    def body(mode: str) -> dict:
        gen: dict = {"responseMimeType": "application/json"}
        if mode == "json_schema":
            gen["responseJsonSchema"] = schema
        elif mode == "schema":
            gen["responseSchema"] = _strip_for_gemini(schema)
        if "flash" in model and "2.5" in model and effort == "low":
            gen["thinkingConfig"] = {"thinkingBudget": 0}  # fastest replies for game dialogue
        sys_text = system if mode != "plain" else system + _schema_hint(schema)
        return {"systemInstruction": {"parts": [{"text": sys_text}]},
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": gen}

    modes = ["schema", "plain"] if "gemini" in _downgraded else ["json_schema", "schema", "plain"]
    for i, mode in enumerate(modes):
        try:
            out = _http_json(url, body(mode), headers)
            break
        except _HttpError as e:
            if e.code == 400 and i < len(modes) - 1 and "API key" not in e.msg:
                _downgraded.add("gemini")
                continue
            if e.code == 400 and "API key" in e.msg:
                raise AIError("API key rejected - check it in AI Provider")
            raise _friendly(e)
    try:
        cand = out["candidates"][0]
        text = "".join(p.get("text", "") for p in cand["content"]["parts"])
    except (KeyError, IndexError, TypeError):
        reason = (out.get("promptFeedback") or {}).get("blockReason") or "empty answer"
        raise AIError("Gemini: " + str(reason))
    u = out.get("usageMetadata") or {}
    return _extract_json(text), {"in": u.get("promptTokenCount", 0), "out": u.get("candidatesTokenCount", 0),
                                 "cached": u.get("cachedContentTokenCount", 0), "cost": 0.0}


def call(prompt: str, system: str, schema: dict, effort: str = "low") -> tuple[dict, dict, dict]:
    """Returns (answer fitted to the schema, usage, provider settings used)."""
    cfg = current()
    pid = cfg["provider"]
    if pid == "claude_cli":
        fn = _call_claude_cli
    elif pid == "anthropic":
        fn = _call_anthropic
    elif pid == "gemini":
        fn = _call_gemini
    else:
        fn = _call_openai_compatible
    answer, usage = fn(cfg, prompt, system, schema, effort)
    return conform(schema, answer), usage, cfg


TEST_SCHEMA = {
    "type": "object",
    "properties": {"reply": {"type": "string"}},
    "required": ["reply"],
    "additionalProperties": False,
}


def test() -> str:
    started = time.time()
    answer, _, cfg = call('Say "ready" in five words or less, as a Los Santos local.',
                          "You are a character in a video game. Put your line in the reply field.", TEST_SCHEMA)
    return f"{cfg['label']} OK ({time.time() - started:.1f}s): {answer.get('reply', '')[:60]}"
