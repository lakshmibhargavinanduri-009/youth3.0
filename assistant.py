import json
import os
import urllib.error
import urllib.request


DEFAULT_MODEL = "gpt-4o-mini"
DEFAULT_BASE_URL = "https://api.openai.com/v1"
SYSTEM_PROMPT = (
    "You are YUVA NEX, a thoughtful and helpful AI assistant. "
    "Answer questions across education, coding, science, mathematics, technology, "
    "general knowledge, and daily life. Give clear, accurate, appropriately detailed "
    "answers, explain uncertainty when relevant, and use the conversation history "
    "to maintain context. Do not invent facts."
)
REQUEST_TIMEOUT_SECONDS = 60


class AIServiceError(Exception):
    """An expected configuration, network, or provider error safe to show in the UI."""


def get_api_key():
    return os.environ.get("OPENAI_API_KEY", "").strip()


def _provider_message(response_body):
    try:
        payload = json.loads(response_body)
    except (TypeError, ValueError):
        return None

    if not isinstance(payload, dict):
        return None
    error = payload.get("error")
    if isinstance(error, dict):
        message = error.get("message")
        if isinstance(message, str) and message.strip():
            return message.strip()
    return None


def get_assistant_reply(history):
    api_key = get_api_key()
    if not api_key:
        raise AIServiceError(
            "AI is not configured. Set the OPENAI_API_KEY environment variable "
            "and restart the app."
        )

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for item in history:
        role = item.get("role")
        content = item.get("content")
        if role in ("user", "assistant") and isinstance(content, str) and content.strip():
            messages.append({"role": role, "content": content})

    base_url = os.environ.get("OPENAI_BASE_URL", DEFAULT_BASE_URL).strip().rstrip("/")
    if not base_url:
        raise AIServiceError("OPENAI_BASE_URL must be a non-empty API base URL.")

    payload = {
        "model": os.environ.get("OPENAI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL,
        "messages": messages,
        "temperature": 0.7,
    }
    request = urllib.request.Request(
        base_url + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + api_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        provider_error = _provider_message(error.read().decode("utf-8", errors="replace"))
        if error.code in (401, 403):
            raise AIServiceError(
                "The AI provider rejected the API key. Check OPENAI_API_KEY."
            ) from error
        if error.code == 429:
            raise AIServiceError(
                "The AI provider rate limit or usage quota was reached. Try again later."
            ) from error
        detail = " " + provider_error if provider_error else ""
        raise AIServiceError(
            "The AI provider returned an error (HTTP {0}).{1}".format(
                error.code, detail
            )
        ) from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise AIServiceError(
            "Could not connect to the AI provider. Check your internet connection "
            "and try again."
        ) from error
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise AIServiceError("The AI provider returned an invalid response.") from error
    except ValueError as error:
        raise AIServiceError(
            "OPENAI_BASE_URL is not a valid API URL. Check the configured base URL."
        ) from error

    try:
        answer = result["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as error:
        raise AIServiceError("The AI provider returned no answer.") from error
    if not isinstance(answer, str) or not answer.strip():
        raise AIServiceError("The AI provider returned an empty answer.")
    return answer.strip()
