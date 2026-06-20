"""Centralized, validated Groq configuration."""

from __future__ import annotations

import os
from functools import lru_cache

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()


class ConfigurationError(RuntimeError):
    """Raised when required runtime configuration is absent or invalid."""


@lru_cache(maxsize=1)
def get_llm() -> ChatGroq:
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise ConfigurationError(
            "GROQ_API_KEY is not configured. Add it to .env or the process environment."
        )
    try:
        temperature = float(os.getenv("GROQ_TEMPERATURE", "0"))
        retries = int(os.getenv("GROQ_MAX_RETRIES", "2"))
        timeout = float(os.getenv("GROQ_TIMEOUT_SECONDS", "60"))
    except ValueError as exc:
        raise ConfigurationError("Groq numeric environment settings are invalid.") from exc

    return ChatGroq(
        api_key=api_key,
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        temperature=temperature,
        max_retries=retries,
        timeout=timeout,
    )

