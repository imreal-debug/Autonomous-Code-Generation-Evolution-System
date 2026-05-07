import json
import time
from typing import Any


async def call_llm(
    system_prompt: str,
    user_prompt: str,
    provider: str = "openai",
    model: str = "gpt-4o",
    api_key: str = "",
    temperature: float = 0.1,
    max_tokens: int = 4096,
    response_format: str = "json",
) -> dict:
    """Unified LLM call interface with OpenAI + Anthropic support."""
    start = time.time()

    if provider == "openai":
        result = await _call_openai(
            system_prompt, user_prompt, model, api_key,
            temperature, max_tokens, response_format
        )
    elif provider == "anthropic":
        result = await _call_anthropic(
            system_prompt, user_prompt, model, api_key,
            temperature, max_tokens
        )
    else:
        raise ValueError(f"Unsupported provider: {provider}")

    result["duration_ms"] = int((time.time() - start) * 1000)
    return result


async def _call_openai(
    system_prompt: str,
    user_prompt: str,
    model: str,
    api_key: str,
    temperature: float,
    max_tokens: int,
    response_format: str,
) -> dict:
    from openai import AsyncOpenAI

    client = AsyncOpenAI(api_key=api_key)

    kwargs: dict[str, Any] = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if response_format == "json":
        kwargs["response_format"] = {"type": "json_object"}

    response = await client.chat.completions.create(**kwargs)

    content = response.choices[0].message.content or ""
    usage = response.usage

    return {
        "content": content,
        "usage": {
            "input_tokens": usage.prompt_tokens if usage else 0,
            "output_tokens": usage.completion_tokens if usage else 0,
            "total_tokens": usage.total_tokens if usage else 0,
        },
        "model": model,
    }


async def _call_anthropic(
    system_prompt: str,
    user_prompt: str,
    model: str,
    api_key: str,
    temperature: float,
    max_tokens: int,
) -> dict:
    from anthropic import AsyncAnthropic

    client = AsyncAnthropic(api_key=api_key)

    response = await client.messages.create(
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )

    content = response.content[0].text if response.content else ""
    usage = response.usage

    return {
        "content": content,
        "usage": {
            "input_tokens": usage.input_tokens if usage else 0,
            "output_tokens": usage.output_tokens if usage else 0,
            "total_tokens": (usage.input_tokens + usage.output_tokens) if usage else 0,
        },
        "model": model,
    }


def parse_json_response(content: str) -> dict | list:
    """Parse JSON from LLM response, handling code blocks."""
    content = content.strip()
    if content.startswith("```"):
        lines = content.split("\n")
        content = "\n".join(lines[1:-1])
    return json.loads(content)
