import json
import re
import urllib.error
import urllib.request

from src.core.config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL


_CHAT_CACHE = {}


def _chat_completion(system_prompt, user_prompt, temperature=0.2, max_tokens=220, timeout=20):
    cache_key = (LLM_BASE_URL, LLM_MODEL, system_prompt, user_prompt, temperature, max_tokens)
    if cache_key in _CHAT_CACHE:
        return _CHAT_CACHE[cache_key]

    body = {
        "model": LLM_MODEL,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    headers = {"Content-Type": "application/json"}
    if LLM_API_KEY:
        headers["Authorization"] = f"Bearer {LLM_API_KEY}"
    request = urllib.request.Request(
        f"{LLM_BASE_URL}/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    content = payload["choices"][0]["message"]["content"].strip()
    _CHAT_CACHE[cache_key] = content
    return content


def call_llm(task, prompt, fallback, temperature=0.2, max_tokens=220):
    try:
        content = _chat_completion(
            (
                "You write concise Korean financial service messages. "
                "Never reveal private account details. Return only the final Korean message."
            ),
            f"{task}\n\n{prompt}",
            temperature=temperature,
            max_tokens=max_tokens,
        )
    except (urllib.error.URLError, KeyError, IndexError, json.JSONDecodeError, TimeoutError):
        return fallback, "fallback"

    if not _looks_like_korean_service_message(content):
        return fallback, "fallback"
    return content, "llm"


def call_llm_json(task, context, fallback, temperature=0.1, max_tokens=420):
    prompt = (
        f"{task}\n\n"
        "Return JSON only. Do not wrap it in markdown.\n\n"
        f"Context:\n{json.dumps(context, ensure_ascii=False)}"
    )
    try:
        content = _chat_completion(
            (
                "You are the reasoning brain of a Korean financial care agent. "
                "Use the given observations to choose priorities and explain next actions. "
                "Do not invent account numbers, exact tax amounts, or product recommendations. "
                "Respect privacy and consent constraints."
            ),
            prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        parsed = _parse_json_object(content)
    except (urllib.error.URLError, KeyError, IndexError, json.JSONDecodeError, TimeoutError, ValueError):
        return fallback, "fallback"
    return _merge_with_fallback(parsed, fallback), "llm"


def _parse_json_object(text):
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?", "", stripped, flags=re.IGNORECASE).strip()
        stripped = re.sub(r"```$", "", stripped).strip()
    if not stripped.startswith("{"):
        start = stripped.find("{")
        end = stripped.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise ValueError("No JSON object found")
        stripped = stripped[start : end + 1]
    return json.loads(stripped)


def _merge_with_fallback(parsed, fallback):
    if not isinstance(parsed, dict):
        return fallback
    merged = dict(fallback)
    for key, value in parsed.items():
        if key in fallback and isinstance(value, type(fallback[key])):
            merged[key] = value
    return merged


def _looks_like_korean_service_message(text):
    hangul_count = len(re.findall(r"[가-힣]", text))
    if hangul_count < 12:
        return False
    bad_phrases = ["Please provide", "I need more information", "As an AI"]
    return not any(phrase in text for phrase in bad_phrases)
