import json
import re
import urllib.error
import urllib.request

from src.core.config import GEMMA_BASE_URL, GEMMA_MODEL


def call_gemma(task, prompt, fallback, temperature=0.2, max_tokens=220):
    body = {
        "model": GEMMA_MODEL,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You write concise Korean financial service messages. "
                    "Never reveal private account details. Return only the final Korean message."
                ),
            },
            {"role": "user", "content": f"{task}\n\n{prompt}"},
        ],
    }
    request = urllib.request.Request(
        f"{GEMMA_BASE_URL}/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
        content = payload["choices"][0]["message"]["content"].strip()
    except (urllib.error.URLError, KeyError, IndexError, json.JSONDecodeError, TimeoutError):
        return fallback, "fallback"

    if not _looks_like_korean_service_message(content):
        return fallback, "fallback"
    return content, "gemma"


def _looks_like_korean_service_message(text):
    hangul_count = len(re.findall(r"[가-힣]", text))
    if hangul_count < 12:
        return False
    bad_phrases = ["Please provide", "I need more information", "As an AI"]
    return not any(phrase in text for phrase in bad_phrases)
