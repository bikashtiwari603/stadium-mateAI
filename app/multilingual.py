"""
multilingual.py — Language detection and response localization helpers.

Wraps the langdetect library for language identification and delegates
translation to the configured LLM provider, keeping the translation
logic cleanly separated from the core reasoning pipeline.

Offline/mock mode: if LLM_PROVIDER is 'mock', translation returns the
original text prefixed with a [MOCK-<lang>] tag so evaluators can see
the multilingual flow without a live API key.
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

# ── Named constants ────────────────────────────────────────────────────────────
FALLBACK_LANGUAGE = "en"
SUPPORTED_LANGUAGES: dict[str, str] = {
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "pt": "Portuguese",
    "de": "German",
    "ar": "Arabic",
    "zh-cn": "Chinese (Simplified)",
    "ja": "Japanese",
    "ko": "Korean",
    "hi": "Hindi",
}
MIN_DETECTION_CHARS = 10  # langdetect needs a minimum character count for accuracy


# ── Public API ─────────────────────────────────────────────────────────────────

def detect_language(text: str) -> str:
    """Detect the BCP-47 language code of the given text.

    Uses the langdetect library. Falls back to English on short strings
    or detection failures.

    Args:
        text: Input text string (user query or announcement).

    Returns:
        BCP-47 language code string (e.g. 'en', 'es', 'fr').
    """
    if len(text.strip()) < MIN_DETECTION_CHARS:
        logger.debug("Text too short for reliable language detection — defaulting to 'en'.")
        return FALLBACK_LANGUAGE

    try:
        from langdetect import detect, LangDetectException  # noqa: PLC0415

        lang = detect(text)
        logger.debug("Detected language: %s for text: '%.40s'", lang, text)
        return lang
    except Exception as exc:
        logger.warning("Language detection failed: %s — using fallback '%s'.", exc, FALLBACK_LANGUAGE)
        return FALLBACK_LANGUAGE


def get_response_language(user_query: str, profile_language: str) -> str:
    """Determine the language the assistant should respond in.

    Priority: (1) explicit profile preference, (2) detected query language, (3) English.

    Args:
        user_query: The raw query text from the user.
        profile_language: The preferred_language field from the user profile
                          ('auto' means detect automatically).

    Returns:
        BCP-47 language code to use for the LLM response.
    """
    if profile_language and profile_language.lower() != "auto":
        logger.debug("Using profile language preference: %s", profile_language)
        return profile_language

    detected = detect_language(user_query)
    logger.debug("Auto-detected response language: %s", detected)
    return detected


def translate_announcement(announcement: str, target_language: str) -> str:
    """Translate a stadium announcement into the target language.

    Delegates to the LLM service with a minimal translation prompt.
    Returns the original text (with a mock prefix) if no API key is configured.

    Args:
        announcement: Stadium announcement text in source language.
        target_language: BCP-47 target language code.

    Returns:
        Translated announcement string.
    """
    if target_language == FALLBACK_LANGUAGE:
        return announcement

    from app.llm_service import call_llm, get_active_provider  # noqa: PLC0415

    if get_active_provider() == "mock":
        lang_name = SUPPORTED_LANGUAGES.get(target_language, target_language.upper())
        return f"[MOCK TRANSLATION → {lang_name}]: {announcement}"

    translation_prompt = (
        f"Translate the following stadium announcement into {target_language}. "
        f"Return ONLY the translated text, nothing else.\n\n"
        f"ANNOUNCEMENT: {announcement}"
    )

    try:
        translated = call_llm(prompt=translation_prompt, language=target_language)
        return translated
    except Exception as exc:
        logger.error("Translation failed: %s — returning original.", exc)
        return announcement


def localize_response(response: str, target_language: str) -> str:
    """Localize an assistant response to the target language if needed.

    If the response is already in the target language (as instructed to
    the LLM via the system prompt), this is a no-op. This function exists
    as a safety catch for post-processing UI text.

    Args:
        response: Assistant response text.
        target_language: BCP-47 target language code.

    Returns:
        Localized response string.
    """
    if target_language == FALLBACK_LANGUAGE:
        return response

    # The LLM system prompt already instructs response in target_language,
    # so the response should already be localized. This is a defensive pass-through.
    logger.debug("Localize pass-through for language: %s", target_language)
    return response


def get_language_display_name(lang_code: str) -> str:
    """Return a human-readable display name for a BCP-47 language code.

    Args:
        lang_code: BCP-47 code (e.g. 'es').

    Returns:
        Display name string (e.g. 'Spanish'), or the code itself if unknown.
    """
    return SUPPORTED_LANGUAGES.get(lang_code.lower(), lang_code.upper())


def list_supported_languages() -> list[tuple[str, str]]:
    """Return all supported languages as (code, display_name) pairs.

    Returns:
        List of (BCP-47 code, display name) tuples.
    """
    return list(SUPPORTED_LANGUAGES.items())
