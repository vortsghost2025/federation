import json
import logging
import os
import random
import time

import httpx

logger = logging.getLogger("npc_llm_client")

CHAR_ID = os.environ.get("CHAR_ID", "")
NPC_NAME = os.environ.get("NPC_NAME", CHAR_ID)
NVIDIA_API_KEY = os.environ.get("NVIDIA_API_KEY", "")
FALLBACK_KEY_1 = os.environ.get("FALLBACK_KEY_1", "") or None
FALLBACK_KEY_2 = os.environ.get("FALLBACK_KEY_2", "") or None
# 2026-11-07: defaults updated off dead IDs (meta/llama-3.3 NIM EOL,
# nemotron-3-nano-30b unavailable); compose env still overrides at runtime.
PRIMARY_MODEL = os.environ.get("PRIMARY_MODEL", "nvidia/nemotron-3-ultra-550b-a55b")
FALLBACK_MODEL_1 = os.environ.get("FALLBACK_MODEL_1", "") or None
FALLBACK_MODEL_2 = os.environ.get("FALLBACK_MODEL_2", "") or None
DECISION_MODEL = os.environ.get("DECISION_MODEL", "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning")
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
# 2026-09-27 live probe (TEST_RESULTS.md E): removed 404/delisted entries
# (llama-3.3-70b:free, qwen3-next-80b:free, hermes-3-405b:free,
# nemotron-3-nano-30b:free) - remaining 3 verified HTTP 200/429.
# 2026-11-07 probe: super-120b:free delisted on OR (404 "unavailable for
# free") - replaced with nano-omni:free.
OR_FREE_POOL = [
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "google/gemma-4-31b-it:free",
]
_or_pool_idx = 0
MODEL_EXTRA_BODY = os.environ.get("MODEL_EXTRA_BODY", "")
MODEL_ENABLE_THINKING = os.environ.get("MODEL_ENABLE_THINKING", "").lower() in ("1", "true", "yes")
MODEL_REASONING_BUDGET = int(os.environ.get("MODEL_REASONING_BUDGET", "0") or "0")
REQUEST_TIMEOUT = float(os.environ.get("REQUEST_TIMEOUT", "45"))
ARTIFACT_TIMEOUT = float(os.environ.get("ARTIFACT_TIMEOUT", "90"))
MAX_TOTAL_BUDGET_MS = int(os.environ.get("MAX_TOTAL_BUDGET_MS", "90000"))
MAX_OUTPUT_TOKENS = int(os.environ.get("MAX_OUTPUT_TOKENS", "1024"))
NVIDIA_BASE = "https://integrate.api.nvidia.com/v1"
OR_BASE = "https://openrouter.ai/api/v1/chat/completions"

# ── Local Ollama fallback (last resort) ─────────────────────────────
# Used only after NVIDIA + OpenRouter both fail, to avoid burning paid quota
# on retries. Strictly throttled to protect the user's desktop (RTX 5060):
# max 1 active inference, a tiny queue, and a cooldown after errors, mirroring
# the backend llm_router safety rails. Reads the same env knobs that already
# exist in .env (OLLAMA_BASE_URL / OLLAMA_API_KEY / OLLAMA_MODEL).
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://100.95.92.117:11434/v1").rstrip("/")
OLLAMA_API_KEY = os.environ.get("OLLAMA_API_KEY", "")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5-coder:3b-instruct-q4_K_M")
OLLAMA_TIMEOUT = float(os.environ.get("OLLAMA_TIMEOUT", "45"))
# Strict backpressure: at most 1 active call, at most 3 queued, 60s cooldown
# after an error so a failing Ollama does not hammer the user's machine.
OLLAMA_MAX_ACTIVE = int(os.environ.get("OLLAMA_MAX_ACTIVE", "1"))
OLLAMA_MAX_QUEUE = int(os.environ.get("OLLAMA_MAX_QUEUE", "3"))
OLLAMA_COOLDOWN_SECONDS = int(os.environ.get("OLLAMA_COOLDOWN_SECONDS", "60"))
_ollama_active = 0
_ollama_queued = 0
_ollama_cooldown_until = 0.0
_ollama_available = None  # None = not checked yet
_ollama_last_check = 0.0

# ── NIM per-model circuit breaker ───────────────────────────────────
# NVIDIA NIM is intermittently flaky (403s, timeouts) and some models
# (e.g. openai/gpt-oss-120b) can be dead for long stretches. Rather than burn
# 20-90s per call on a known-bad model, track consecutive failures per model
# and skip ("open") a model for a cooldown window after a run of failures.
# In-memory is fine: each NPC container is a single long-lived process.
CB_FAIL_THRESHOLD = int(os.environ.get("NIM_CB_FAIL_THRESHOLD", "3"))
CB_RESET_SECONDS = int(os.environ.get("NIM_CB_RESET_SECONDS", "300"))
_cb_fail_count: dict = {}   # model -> consecutive failures
_cb_open_until: dict = {}   # model -> timestamp when it may be retried
_cb_success: dict = {}      # model -> last success timestamp


def _cb_is_open(model: str) -> bool:
    """True if the model is currently tripped (skip it). Self-heals after the
    cooldown window."""
    until = _cb_open_until.get(model)
    if until is None:
        return False
    if time.monotonic() >= until:
        # Cooldown elapsed: clear and allow one retry.
        _cb_open_until.pop(model, None)
        _cb_fail_count.pop(model, None)
        return False
    return True


def _cb_record_failure(model: str):
    """Record a failed call; trip the breaker once the threshold is reached."""
    _cb_fail_count[model] = _cb_fail_count.get(model, 0) + 1
    if _cb_fail_count[model] >= CB_FAIL_THRESHOLD:
        _cb_open_until[model] = time.monotonic() + CB_RESET_SECONDS
        logger.warning("[%s] Circuit breaker OPEN for NIM model %s (%d consecutive failures, tripping %ds)",
                       CHAR_ID, model, _cb_fail_count[model], CB_RESET_SECONDS)


def _cb_record_success(model: str):
    """A successful call resets the model's failure streak."""
    _cb_fail_count.pop(model, None)
    _cb_success[model] = time.monotonic()

# ── Operator-only OpenRouter route (Patch A2 escalation tier) ────────────────
#
# Ordinary NPC cognition stays on the NVIDIA route. Only the two operator call
# labels (decide_operator / decide_operator_repair) may use this route, and
# ONLY when OPERATOR_ROUTE_ENABLED is an explicit truthy value AND the required
# operator configuration is complete. The route is OFF unless deliberately
# switched on, and any partial/invalid configuration fails CLOSED into the
# existing Patch A2 repair / truthful-failure path — it never falls back to a
# mixed NVIDIA+OpenRouter setup. All values are read at call time so runtime
# environment changes and monkeypatched tests take effect without a reload.

# Accepted spellings for the enable switch.
_OPERATOR_ENABLED_TRUE = {"true", "1", "yes", "on"}
_OPERATOR_ENABLED_FALSE = {"false", "0", "no", "off", ""}

# Safe bounds for operator route numeric configuration.
_OPERATOR_TIMEOUT_MIN = 1
_OPERATOR_TIMEOUT_MAX = 600
_OPERATOR_TOKENS_MIN = 1
_OPERATOR_TOKENS_MAX = 8192

# Required operator settings when the route is enabled.
OPERATOR_REQUIRED_KEYS = (
    "OPERATOR_LLM_BASE_URL",
    "OPERATOR_LLM_API_KEY",
    "OPERATOR_DECISION_MODEL",
    "OPERATOR_REQUEST_TIMEOUT",
    "OPERATOR_MAX_OUTPUT_TOKENS",
)


def _operator_route_config():
    """Resolve the operator route configuration.

    Returns a 2-tuple ``(config, error)``:
      * (False, None)            — route disabled (use NVIDIA fallback).
      * (None, "invalid_bool")   — OPERATOR_ROUTE_ENABLED present but unparseable;
                                    route disabled, caller should treat as safe error.
      * ("incomplete", <list>)   — enabled but required values missing; FAIL CLOSED
                                    (repair / truthful-failure, never NVIDIA mix).
      * (<dict>, None)           — enabled and valid; dict has base/key/model/
                                    timeout/tokens validated as positive ints.

    Read at call time so environment overrides apply immediately.
    """
    raw = (os.environ.get("OPERATOR_ROUTE_ENABLED") or "false").strip().lower()
    if raw not in _OPERATOR_ENABLED_TRUE and raw not in _OPERATOR_ENABLED_FALSE:
        return None, "invalid_bool"
    if raw not in _OPERATOR_ENABLED_TRUE:
        return False, None  # disabled (false / absent / 0 / no / off)

    base = (os.environ.get("OPERATOR_LLM_BASE_URL") or "").strip().rstrip("/")
    key = (os.environ.get("OPERATOR_LLM_API_KEY") or "").strip()
    model = (os.environ.get("OPERATOR_DECISION_MODEL") or "").strip()
    timeout_raw = (os.environ.get("OPERATOR_REQUEST_TIMEOUT") or "90").strip()
    tokens_raw = (os.environ.get("OPERATOR_MAX_OUTPUT_TOKENS") or "4096").strip()

    missing = [
        name for name, val in (
            ("OPERATOR_LLM_BASE_URL", base),
            ("OPERATOR_LLM_API_KEY", key),
            ("OPERATOR_DECISION_MODEL", model),
        ) if not val
    ]
    if missing:
        return "incomplete", missing  # fail closed

    try:
        timeout = int(timeout_raw)
    except ValueError:
        return "invalid_timeout", None
    if timeout < _OPERATOR_TIMEOUT_MIN or timeout > _OPERATOR_TIMEOUT_MAX:
        return "invalid_timeout", None

    try:
        tokens = int(tokens_raw)
    except ValueError:
        return "invalid_tokens", None
    if tokens < _OPERATOR_TOKENS_MIN or tokens > _OPERATOR_TOKENS_MAX:
        return "invalid_tokens", None

    return {"base": base, "key": key, "model": model, "timeout": timeout, "tokens": tokens}, None


def _api_key_for_model(model_name: str) -> str:
    primary = model_name == PRIMARY_MODEL or (not model_name)
    if primary:
        return NVIDIA_API_KEY
    if model_name == FALLBACK_MODEL_1 and FALLBACK_KEY_1:
        return FALLBACK_KEY_1
    if model_name == FALLBACK_MODEL_2 and FALLBACK_KEY_2:
        return FALLBACK_KEY_2
    return NVIDIA_API_KEY


def _call_openrouter_free(system_prompt: str, user_prompt: str, r=None, call_label: str = "") -> dict:
    global _or_pool_idx
    if not OPENROUTER_API_KEY or not OR_FREE_POOL:
        return {"content": "", "error": "No OPENROUTER_API_KEY or pool empty"}
    start = time.monotonic()
    tried = 0
    while tried < len(OR_FREE_POOL):
        model = OR_FREE_POOL[_or_pool_idx % len(OR_FREE_POOL)]
        _or_pool_idx += 1
        tried += 1
        try:
            body = {
                "model": model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.7,
                "max_tokens": MAX_OUTPUT_TOKENS,
            }
            with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
                resp = client.post(
                    OR_BASE,
                    headers={
                        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": "https://federation.game",
                    },
                    json=body,
                )
                resp.raise_for_status()
                data = resp.json()
                _msg = (data.get("choices") or [{}])[0].get("message") or {}
                _raw = _msg.get("content")
                if not isinstance(_raw, str) or not _raw.strip():
                    raise ValueError("empty content in model response")
                content = _raw.strip()
                elapsed_ms = int((time.monotonic() - start) * 1000)
                logger.info("[%s] OR free OK — model: %s (%dms)", CHAR_ID, model, elapsed_ms)
                if r:
                    from npc_redis_helpers import _log_llm_call
                    _log_llm_call(r, call_label, model, system_prompt, user_prompt, content, True, "", elapsed_ms)
                return {"content": content, "model": model, "provider": "openrouter_free"}
        except Exception as e:
            elapsed_ms = int((time.monotonic() - start) * 1000)
            status = getattr(e, "response", None)
            status_code = getattr(status, "status_code", 0) if status else 0
            err_msg = str(e)[:200]
            logger.warning("[%s] OR free %s failed (HTTP %s, %dms): %s", CHAR_ID, model, status_code, elapsed_ms, err_msg)
            if status_code in (400, 401, 403, 404):
                continue
            if status_code == 429:
                time.sleep(random.uniform(1.0, 3.0))
            if r:
                from npc_redis_helpers import _log_llm_call
                _log_llm_call(r, call_label, model, system_prompt, user_prompt, "", False, err_msg, elapsed_ms)
    logger.error("[%s] All %d OR free models failed", CHAR_ID, len(OR_FREE_POOL))
    return {"content": "", "error": "All OR free models failed"}



def call_llm_operator(system_prompt: str, user_prompt: str, r=None, call_label: str = "", is_repair: bool = False) -> dict:
    """Operator-only OpenRouter route used by decide_operator / decide_operator_repair.

    Ordinary cognition must NOT call this. The route is OFF unless
    OPERATOR_ROUTE_ENABLED is an explicit truthy value AND the required
    operator configuration is complete.

    Returned dict ALWAYS carries a per-call ``attribution`` object so the exact
    provider/model used is attached to the specific decision and cannot be
    overwritten by a later call:

        {"content": "...", "attribution": {
            "requested_model": "openrouter/free",
            "actual_model": "...",
            "provider": "operator_openrouter",
            "error_category": "",
            "is_repair": False,
        }}

    No prompt, key, or moderator body is ever placed in logs.

    Resolution (see _operator_route_config):
      * disabled            -> {"content": "", "error": "operator route disabled", ...}
                               so the caller falls back to the NVIDIA route.
      * invalid bool        -> {"content": "", "error": "operator route misconfigured:
                               invalid_bool", ...} (route disabled, safe error).
      * enabled + incomplete -> FAILS CLOSED: returns empty content with
                               error_category "config_incomplete" so the Patch A2
                               repair / truthful-failure path engages. It never
                               mixes an OpenRouter key with the NVIDIA URL.
      * enabled + valid     -> performs the OpenRouter chat completion and returns
                               the content with attribution populated.
    """
    cfg, err = _operator_route_config()

    if cfg is False:
        # Route disabled -> caller falls back to NVIDIA unchanged.
        logger.info("[%s] operator route disabled; caller uses NVIDIA", CHAR_ID)
        return {
            "content": "",
            "error": "operator route disabled",
            "attribution": {
                "requested_model": (os.environ.get("OPERATOR_DECISION_MODEL") or "").strip(),
                "actual_model": "",
                "provider": "operator_openrouter",
                "error_category": "disabled",
                "is_repair": is_repair,
            },
        }

    if cfg is None:
        # Invalid boolean spelling -> route disabled with a safe config error.
        logger.warning("[%s] operator route misconfigured: %s", CHAR_ID, err)
        return {
            "content": "",
            "error": f"operator route misconfigured: {err}",
            "attribution": {
                "requested_model": (os.environ.get("OPERATOR_DECISION_MODEL") or "").strip(),
                "actual_model": "",
                "provider": "operator_openrouter",
                "error_category": "config_error",
                "is_repair": is_repair,
            },
        }

    if cfg == "incomplete":
        # Enabled but missing required values -> FAIL CLOSED, never NVIDIA mix.
        missing = err or []
        logger.error("[%s] operator route enabled but incomplete, missing: %s", CHAR_ID, ", ".join(missing))
        return {
            "content": "",
            "error": f"operator route incomplete: {', '.join(missing)}",
            "attribution": {
                "requested_model": os.environ.get("OPERATOR_DECISION_MODEL", "").strip(),
                "actual_model": "",
                "provider": "operator_openrouter",
                "error_category": "config_incomplete",
                "is_repair": is_repair,
            },
        }

    # cfg is a validated dict: base/key/model/timeout/tokens.
    requested_model = cfg["model"]
    start = time.monotonic()
    try:
        body = {
            "model": requested_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.7,
            "max_tokens": cfg["tokens"],
        }
        with httpx.Client(timeout=cfg["timeout"]) as client:
            resp = client.post(
                f"{cfg['base']}/chat/completions",
                headers={
                    "Authorization": f"Bearer {cfg['key']}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://federation.game",
                },
                json=body,
            )
            status_code = getattr(resp, "status_code", None)
            if status_code == 429:
                elapsed_ms = int((time.monotonic() - start) * 1000)
                logger.warning("[%s] operator route 429 (call=%s, %dms)", CHAR_ID, call_label, elapsed_ms)
                return {"content": "", "error": "429 rate limit", "attribution": {
                    "requested_model": requested_model, "actual_model": "",
                    "provider": "operator_openrouter", "error_category": "rate_limit", "is_repair": is_repair}}
            resp.raise_for_status()
            data = resp.json()
            content = (data.get("choices") or [{}])[0].get("message", {}).get("content", "") or ""
            content = content.strip()
            actual_model = data.get("model", requested_model)
            elapsed_ms = int((time.monotonic() - start) * 1000)
            if not content:
                logger.warning("[%s] operator route empty content (call=%s, %dms)", CHAR_ID, call_label, elapsed_ms)
                return {"content": "", "error": "empty content", "attribution": {
                    "requested_model": requested_model, "actual_model": actual_model,
                    "provider": "operator_openrouter", "error_category": "empty_content", "is_repair": is_repair}}
            logger.info("[%s] operator route OK (call=%s, requested=%s, actual=%s, %dms)", CHAR_ID, call_label, requested_model, actual_model, elapsed_ms)
            if r:
                from npc_redis_helpers import _log_llm_call
                _log_llm_call(r, call_label, actual_model, system_prompt, user_prompt, content, True, "", elapsed_ms)
            return {"content": content, "model": actual_model, "attribution": {
                "requested_model": requested_model, "actual_model": actual_model,
                "provider": "operator_openrouter", "error_category": "", "is_repair": is_repair}}
    except Exception as e:
        elapsed_ms = int((time.monotonic() - start) * 1000)
        status = getattr(e, "response", None)
        status_code = getattr(status, "status_code", 0) if status else 0
        err_msg = str(e)[:200]
        # classify error category
        if status_code == 429:
            category = "rate_limit"
        elif status_code in (404, 400, 422):
            category = "unavailable_model"
        elif "timeout" in err_msg.lower() or isinstance(e, httpx.TimeoutException):
            category = "timeout"
        elif "json" in err_msg.lower() or "expecting value" in err_msg.lower():
            category = "malformed_response"
        else:
            category = "provider_error"
        logger.warning("[%s] operator route failed (call=%s, category=%s, HTTP %s, %dms): %s", CHAR_ID, call_label, category, status_code, elapsed_ms, err_msg)
        if r:
            from npc_redis_helpers import _log_llm_call
            _log_llm_call(r, call_label, requested_model, system_prompt, user_prompt, "", False, err_msg, elapsed_ms)
        return {"content": "", "error": err_msg, "attribution": {
            "requested_model": requested_model, "actual_model": "",
            "provider": "operator_openrouter", "error_category": category, "is_repair": is_repair}}
def _check_ollama_available() -> bool:
    """Best-effort, cached reachability probe for the local Ollama server.
    Returns True only if /models responds. Caches for 60s to avoid spamming."""
    global _ollama_available, _ollama_last_check
    now = time.monotonic()
    if _ollama_available is not None and (now - _ollama_last_check) < 60:
        return _ollama_available
    _ollama_last_check = now
    try:
        with httpx.Client(timeout=5) as client:
            resp = client.get(f"{OLLAMA_BASE_URL}/models",
                              headers={"Authorization": f"Bearer {OLLAMA_API_KEY}"}
                              if OLLAMA_API_KEY else {})
            _ollama_available = resp.status_code == 200
    except Exception:
        _ollama_available = False
    return _ollama_available


def _call_ollama(system_prompt: str, user_prompt: str, r=None, call_label: str = "") -> dict:
    """Call local Ollama with strict throttling (max 1 active, queue cap,
    cooldown on error). Returns {"content": ..., "model": ...} or an error dict.
    Never raises; always returns a dict with a 'content' key."""
    from npc_redis_helpers import _log_llm_call
    global _ollama_active, _ollama_queued, _ollama_cooldown_until

    now = time.monotonic()
    if now < _ollama_cooldown_until:
        return {"content": "", "error": f"ollama cooling down ({int(_ollama_cooldown_until - now)}s)"}
    if _ollama_active >= OLLAMA_MAX_ACTIVE:
        if _ollama_queued >= OLLAMA_MAX_QUEUE:
            return {"content": "", "error": "ollama queue full (backpressure)"}
        _ollama_queued += 1
        try:
            # Wait briefly for a slot (cap the wait so we never hang the tick).
            waited = 0.0
            while _ollama_active >= OLLAMA_MAX_ACTIVE and waited < 10.0:
                time.sleep(0.25)
                waited += 0.25
            if _ollama_active >= OLLAMA_MAX_ACTIVE:
                return {"content": "", "error": "ollama busy (no slot freed in 10s)"}
        finally:
            _ollama_queued -= 1

    _ollama_active += 1
    start = time.monotonic()
    try:
        body = {
            "model": OLLAMA_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.7,
            "max_tokens": MAX_OUTPUT_TOKENS,
            "stream": False,
        }
        with httpx.Client(timeout=OLLAMA_TIMEOUT) as client:
            resp = client.post(
                f"{OLLAMA_BASE_URL}/chat/completions",
                headers=({"Authorization": f"Bearer {OLLAMA_API_KEY}"} if OLLAMA_API_KEY else {}),
                json=body,
            )
            resp.raise_for_status()
            data = resp.json()
            _msg = (data.get("choices") or [{}])[0].get("message") or {}
            _raw = _msg.get("content")
            if not isinstance(_raw, str) or not _raw.strip():
                raise ValueError("empty content in model response")
            content = _raw.strip()
            elapsed_ms = int((time.monotonic() - start) * 1000)
            logger.info("[%s] Ollama OK — model: %s (%dms)", CHAR_ID, OLLAMA_MODEL, elapsed_ms)
            if r:
                _log_llm_call(r, call_label, OLLAMA_MODEL, system_prompt, user_prompt, content, True, "", elapsed_ms)
            return {"content": content, "model": OLLAMA_MODEL}
    except Exception as e:
        elapsed_ms = int((time.monotonic() - start) * 1000)
        status = getattr(getattr(e, "response", None), "status_code", 0)
        err_msg = str(e)[:200]
        if status in (500, 503) or "connect" in err_msg.lower():
            _ollama_cooldown_until = time.monotonic() + OLLAMA_COOLDOWN_SECONDS
        logger.warning("[%s] Ollama call failed (HTTP %s, %dms): %s", CHAR_ID, status, elapsed_ms, err_msg)
        if r:
            _log_llm_call(r, call_label, OLLAMA_MODEL, system_prompt, user_prompt, "", False, err_msg, elapsed_ms)
        return {"content": "", "error": err_msg}
    finally:
        _ollama_active -= 1


def call_llm(system_prompt: str, user_prompt: str, model: str = "", r=None, call_label: str = "") -> dict:
    from npc_redis_helpers import _log_llm_call

    models_to_try = []
    if NVIDIA_API_KEY:
        if model:
            models_to_try.append(model)
        if PRIMARY_MODEL:
            models_to_try.append(PRIMARY_MODEL)
        if FALLBACK_MODEL_1:
            models_to_try.append(FALLBACK_MODEL_1)
        if FALLBACK_MODEL_2:
            models_to_try.append(FALLBACK_MODEL_2)
    elif not OPENROUTER_API_KEY:
        return {"content": "", "error": "No NVIDIA_API_KEY or OPENROUTER_API_KEY set"}
    if not models_to_try and OPENROUTER_API_KEY:
        logger.info("[%s] No NIM models configured, going straight to OR free pool", CHAR_ID)
        return _call_openrouter_free(system_prompt, user_prompt, r, call_label)
    if not models_to_try:
        return {"content": "", "error": "No models configured"}

    timeout = ARTIFACT_TIMEOUT if call_label in ("artifact", "code") else REQUEST_TIMEOUT

    last_error = ""
    total_start = time.monotonic()
    for attempt_model in models_to_try:
        if (time.monotonic() - total_start) * 1000 > MAX_TOTAL_BUDGET_MS:
            logger.warning("[%s] Total budget %dms exceeded, aborting fallback chain", CHAR_ID, MAX_TOTAL_BUDGET_MS)
            last_error = f"Total budget {MAX_TOTAL_BUDGET_MS}ms exceeded"
            break

        # Circuit breaker: skip a model that has been tripped (recently failed
        # repeatedly) so we don't burn 20-90s on a known-bad/flaky model.
        if _cb_is_open(attempt_model):
            logger.info("[%s] Skipping circuit-open model %s", CHAR_ID, attempt_model)
            last_error = f"circuit_open:{attempt_model}"
            continue

        attempt_key = _api_key_for_model(attempt_model)
        key_tag = "primary" if attempt_key == NVIDIA_API_KEY else "fallback"
        start = time.monotonic()
        try:
            _model_l = attempt_model.lower()
            _is_nemotron_reasoning = "nemotron-3" in _model_l or "reasoning" in _model_l
            eff_max_tokens = max(MAX_OUTPUT_TOKENS, 2048) if _is_nemotron_reasoning else MAX_OUTPUT_TOKENS
            body = {
                "model": attempt_model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.7,
                "max_tokens": eff_max_tokens,
            }
            # Models verified live (2026-12-22) to accept top-level reasoning_budget;
            # prevents thinking tokens from exhausting max_tokens and leaving content=None.
            # (nemotron-3-ultra-550b rejects reasoning_budget with HTTP 400, so scope strictly.)
            if "nemotron-3.5-" in _model_l or "nemotron-3-nano-omni" in _model_l:
                body["reasoning_budget"] = min(384, eff_max_tokens // 4)
            if MODEL_EXTRA_BODY:
                try:
                    extra = json.loads(MODEL_EXTRA_BODY)
                    body.update(extra)
                except json.JSONDecodeError:
                    pass
            if MODEL_ENABLE_THINKING and MODEL_REASONING_BUDGET > 0:
                body["chat_template_kwargs"] = {"enable_thinking": True}
                if "nemotron-3.5-" in _model_l or "nemotron-3-nano-omni" in _model_l:
                    body["reasoning_budget"] = min(MODEL_REASONING_BUDGET, eff_max_tokens // 2)

            attempt_key = _api_key_for_model(attempt_model)
            with httpx.Client(timeout=timeout) as client:
                resp = client.post(
                    f"{NVIDIA_BASE}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {attempt_key}",
                        "Content-Type": "application/json",
                    },
                    json=body,
                )
                resp.raise_for_status()
                data = resp.json()
                _msg = (data.get("choices") or [{}])[0].get("message") or {}
                _raw = _msg.get("content")
                if not isinstance(_raw, str) or not _raw.strip():
                    raise ValueError("empty content in model response")
                content = _raw.strip()
                elapsed_ms = int((time.monotonic() - start) * 1000)
                _cb_record_success(attempt_model)
                logger.info("[%s] LLM OK — model: %s (%dms)", CHAR_ID, attempt_model, elapsed_ms)
                if r:
                    _log_llm_call(r, call_label, attempt_model, system_prompt, user_prompt, content, True, "", elapsed_ms)
                return {"content": content, "model": attempt_model}
        except Exception as e:
            elapsed_ms = int((time.monotonic() - start) * 1000)
            status = getattr(e, "response", None)
            status_code = getattr(status, "status_code", 0) if status else 0
            err_msg = str(e)[:200]
            _cb_record_failure(attempt_model)
            if attempt_model == PRIMARY_MODEL:
                logger.warning(
                    "[%s] PRIMARY_MODEL %s failed (HTTP %s, %dms): %s — falling back",
                    CHAR_ID, attempt_model, status_code, elapsed_ms, err_msg,
                )
            else:
                logger.warning(
                    "[%s] FALLBACK_MODEL %s failed (HTTP %s, %dms): %s — trying next",
                    CHAR_ID, attempt_model, status_code, elapsed_ms, err_msg,
                )
            if status_code in (400, 401, 403, 404):
                logger.warning("[%s] Skipping permanent failure %s for %s", CHAR_ID, status_code, attempt_model)
                if r:
                    _log_llm_call(r, call_label, attempt_model, system_prompt, user_prompt, "", False, f"HTTP {status_code}", elapsed_ms)
                last_error = f"HTTP {status_code}"
                continue
            if status_code == 429:
                jitter = random.uniform(1.0, 5.0)
                logger.info("[%s] 429 rate limit on %s — backing off %.1fs before fallback", CHAR_ID, attempt_model, jitter)
                time.sleep(jitter)
            if r:
                _log_llm_call(r, call_label, attempt_model, system_prompt, user_prompt, "", False, err_msg, elapsed_ms)
            last_error = err_msg
            continue

    logger.warning("[%s] All %d NIM models failed. Last error: %s", CHAR_ID, len(models_to_try), last_error)

    # ── Local Ollama (RTX 5060) before flaky OpenRouter free ─────────
    # Ollama is a reliable free local model; OpenRouter free models are flaky
    # (circuit breakers trip often). Prefer the reliable local GPU first.
    if _check_ollama_available():
        logger.warning("[%s] NIM failed; trying local Ollama (%s)", CHAR_ID, OLLAMA_MODEL)
        ollama_result = _call_ollama(system_prompt, user_prompt, r, call_label)
        if ollama_result.get("content"):
            return ollama_result
        ollama_error = ollama_result.get("error", "")
        logger.warning("[%s] Ollama failed too (%s); falling back to OpenRouter free", CHAR_ID, ollama_error)
    else:
        ollama_error = "ollama unavailable"

    # ── OpenRouter free pool (last) ──────────────────────────────────
    or_result = _call_openrouter_free(system_prompt, user_prompt, r, call_label)
    if or_result.get("content"):
        return or_result

    return {"content": "", "error": f"All models failed. NIM: {last_error}; Ollama: {ollama_error}; OR: {or_result.get('error', '')}"}
