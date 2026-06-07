import json
import time
from typing import Any, List, Optional, cast

from openai import OpenAI
from openai import OpenAIError

from app.cache.execution_cache import (
    get_cached_response,
    set_cached_response
)
from app.config.settings import (
    ENABLE_CACHE,
    OPENROUTER_API_KEY,
    OPENROUTER_BASE_URL,
    MODEL_CALL_MAX_RETRIES,
    MODEL_CALL_TIMEOUT_SECS,
    RETRY_BACKOFF_BASE_SECS,
    RETRY_BACKOFF_MAX_SECS,
    TOKEN_ESTIMATE_CHARS_PER_TOKEN
)
from app.metrics.metrics_tracker import (
    track_cache_hit,
    track_provider_call,
    track_token_savings
)
from app.observability.structured_logger import (
    log_error,
    log_info
)

client = OpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url=OPENROUTER_BASE_URL
)


def _build_messages(
    prompt: str,
    system_prompt: Optional[str]
) -> List[dict[str, str]]:

    messages = []

    if system_prompt:
        messages.append({
            "role": "system",
            "content": system_prompt
        })

    messages.append({
        "role": "user",
        "content": prompt
    })

    return messages


def _cache_key(
    model_name: str,
    prompt: str,
    system_prompt: Optional[str],
    temperature: float
) -> str:

    payload = {
        "model": model_name,
        "prompt": prompt,
        "system_prompt": system_prompt,
        "temperature": temperature
    }

    return json.dumps(
        payload,
        sort_keys=True
    )


def call_model(
    model_name: str,
    prompt: str,
    system_prompt: Optional[str] = None,
    temperature: float = 0.2
) -> str:

    cache_key = _cache_key(
        model_name,
        prompt,
        system_prompt,
        temperature
    )

    if ENABLE_CACHE:
        cached = get_cached_response(cache_key)
        if cached:
            track_cache_hit()
            estimated_tokens = max(
                1,
                int(
                    len(prompt)
                    / TOKEN_ESTIMATE_CHARS_PER_TOKEN
                )
            )
            track_token_savings(estimated_tokens)
            log_info(
                "model_cache_hit",
                {
                    "model": model_name
                }
            )
            return cached

    messages = _build_messages(
        prompt,
        system_prompt
    )

    for attempt in range(1, MODEL_CALL_MAX_RETRIES + 1):
        track_provider_call()
        log_info(
            "model_call_attempt",
            {
                "model": model_name,
                "attempt": attempt
            }
        )
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=cast(Any, messages),
                temperature=temperature,
                timeout=MODEL_CALL_TIMEOUT_SECS
            )

            content = response.choices[0].message.content or ""

            if ENABLE_CACHE and content:
                set_cached_response(
                    cache_key,
                    content
                )

            return content

        except (OpenAIError, TimeoutError) as exc:
            if isinstance(exc, TimeoutError):
                log_error(
                    "openrouter_timeout",
                    {
                        "model": model_name,
                        "attempt": attempt
                    }
                )

            log_error(
                "openrouter_error",
                {
                    "model": model_name,
                    "attempt": attempt,
                    "error": str(exc)
                }
            )

            if attempt >= MODEL_CALL_MAX_RETRIES:
                raise

            backoff = min(
                RETRY_BACKOFF_BASE_SECS
                * (2 ** (attempt - 1)),
                RETRY_BACKOFF_MAX_SECS
            )
            time.sleep(backoff)

    raise RuntimeError(
        "Model call failed after retries"
    )


async def call_model_async(
    model_name: str,
    prompt: str,
    system_prompt: Optional[str] = None,
    temperature: float = 0.2
) -> str:

    import asyncio

    return await asyncio.to_thread(
        call_model,
        model_name,
        prompt,
        system_prompt,
        temperature
    )