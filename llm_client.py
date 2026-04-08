"""LLM client abstraction supporting OpenAI and Groq providers."""

import os
from dotenv import load_dotenv

load_dotenv()

PROVIDER_CONFIG = {
    "openai": {
        "env_key": "OPENAI_API_KEY",
        "default_model": "gpt-4o-mini",
    },
    "groq": {
        "env_key": "GROQ_API_KEY",
        "default_model": "llama-3.3-70b-versatile",
    },
}


def get_provider() -> str:
    """Return the configured LLM provider name."""
    provider = os.getenv("LLM_PROVIDER", "groq").lower()
    if provider not in PROVIDER_CONFIG:
        raise ValueError(f"Unknown provider '{provider}'. Use 'openai' or 'groq'.")
    return provider


def _get_api_key(provider: str) -> str:
    env_key = PROVIDER_CONFIG[provider]["env_key"]
    key = os.getenv(env_key)
    if not key:
        raise ValueError(
            f"Missing {env_key}. Set it in your .env file or environment."
        )
    return key


def call_llm(system_prompt: str, user_prompt: str, model: str | None = None) -> str:
    """Send a prompt to the configured LLM and return the response text."""
    provider = get_provider()
    api_key = _get_api_key(provider)
    model = model or PROVIDER_CONFIG[provider]["default_model"]

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    if provider == "openai":
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.3,
            max_tokens=4096,
        )
        return response.choices[0].message.content

    # groq
    from groq import Groq

    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.3,
        max_tokens=4096,
    )
    return response.choices[0].message.content
