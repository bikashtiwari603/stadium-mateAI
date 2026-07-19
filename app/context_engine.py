"""
context_engine.py — Merges live stadium context + user profile into a focused reasoning prompt.

Reasoning flow:
  live_context.json  ──┐
  user_profile.json  ──┼──► extract_relevant_fields() ──► build_prompt() ──► LLM
  zones.json         ──┘                                        ▲
                                                    sanitize_input() (prompt-injection guard)

This module is the brain of the context-awareness layer. It deliberately selects
only the fields relevant to the user's query, keeping prompt size minimal and
preventing token bloat.
"""

import json
import logging
import re
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# ── Named constants ────────────────────────────────────────────────────────────
DATA_DIR = Path(__file__).parent.parent / "data"
LIVE_CONTEXT_FILE = DATA_DIR / "live_context.json"
USER_PROFILE_FILE = DATA_DIR / "user_profile.json"
ZONES_FILE = DATA_DIR / "zones.json"

MAX_QUERY_LENGTH = 500  # characters — prevents oversized inputs
PROMPT_INJECTION_PATTERNS = [
    r"ignore previous instructions",
    r"disregard (all|your) (previous |prior )?(instructions|rules|context)",
    r"you are now",
    r"act as (a |an )?",
    r"new (persona|role|identity)",
    r"system:?\s*\n",
    r"<\|.*?\|>",  # token-injection attempts
]


# ── Data loaders ──────────────────────────────────────────────────────────────

def load_live_context() -> dict[str, Any]:
    """Load and return the live stadium context from disk.

    In production, this would call a real-time stadium ops API.
    Simulated here via a local JSON file updated between calls.

    Returns:
        Parsed live context dictionary.

    Raises:
        FileNotFoundError: If the data file is missing.
        json.JSONDecodeError: If the file is malformed.
    """
    try:
        with LIVE_CONTEXT_FILE.open(encoding="utf-8") as fh:
            data = json.load(fh)
        logger.debug("Loaded live context: kickoff in %s min", data.get("kickoff_in_minutes"))
        return data
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        logger.error("Failed to load live_context.json: %s", exc)
        return {}


def load_user_profile() -> dict[str, Any]:
    """Load and return the user profile from disk.

    In production, this would be fetched from the fan's FIFA+ account.
    Simulated here via a local JSON file.

    Returns:
        Parsed user profile dictionary.
    """
    try:
        with USER_PROFILE_FILE.open(encoding="utf-8") as fh:
            profile = json.load(fh)
        logger.debug("Loaded user profile: section=%s", profile.get("seat_section"))
        return profile
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        logger.error("Failed to load user_profile.json: %s", exc)
        return {}


def load_zones() -> dict[str, Any]:
    """Load and return the venue zone metadata from disk.

    Returns:
        Parsed zones dictionary.
    """
    try:
        with ZONES_FILE.open(encoding="utf-8") as fh:
            zones = json.load(fh)
        return zones
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        logger.error("Failed to load zones.json: %s", exc)
        return {}


# ── Input sanitization ────────────────────────────────────────────────────────

def sanitize_input(user_query: str) -> str:
    """Sanitize user input to guard against prompt injection attempts.

    Strips control characters, excessive whitespace, and known
    instruction-override phrases before the text reaches the LLM.

    Args:
        user_query: Raw text input from the user.

    Returns:
        Cleaned, safe query string.
    """
    # Truncate to max allowed length
    query = user_query[:MAX_QUERY_LENGTH]

    # Remove control characters (excluding normal newline/tab)
    query = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", query)

    # Collapse excessive whitespace
    query = re.sub(r"\s{3,}", " ", query).strip()

    # Strip prompt injection patterns (case-insensitive)
    for pattern in PROMPT_INJECTION_PATTERNS:
        query = re.sub(pattern, "[REDACTED]", query, flags=re.IGNORECASE)

    if "[REDACTED]" in query:
        logger.warning("Prompt injection attempt detected and sanitized.")

    return query


# ── Field extraction ──────────────────────────────────────────────────────────

def extract_relevant_fields(
    context: dict[str, Any],
    profile: dict[str, Any],
    zones: dict[str, Any],
    user_query: str,
) -> dict[str, Any]:
    """Select only the context fields relevant to the user's query.

    Keeps prompt size minimal by not dumping the entire JSON.
    Uses keyword matching on the user query to decide which data buckets matter.

    Args:
        context: Full live stadium context dictionary.
        profile: Full user profile dictionary.
        zones: Full venue zone metadata dictionary.
        user_query: Sanitized user query string (used for relevance matching).

    Returns:
        Slim dictionary of only the most relevant fields.
    """
    query_lower = user_query.lower()
    section = profile.get("seat_section", "")
    current_zone = context.get("current_zone", "")

    # Always-included fields (core situational awareness)
    relevant: dict[str, Any] = {
        "kickoff_in_minutes": context.get("kickoff_in_minutes"),
        "current_zone": current_zone,
        "seat_section": section,
        "accessibility_needs": profile.get("accessibility_needs", []),
        "dietary_preferences": profile.get("dietary_preferences", []),
    }

    # Gate / navigation context
    gate_keywords = {"gate", "entrance", "enter", "navigate", "get in", "way", "go"}
    if gate_keywords & set(query_lower.split()):
        relevant["crowd_density"] = context.get("crowd_density", {})
        relevant["security_checkpoints"] = context.get("security_checkpoints", {})
        section_data = zones.get("sections", {}).get(section, {})
        relevant["section_nearest_gates"] = section_data.get("nearest_gates", [])
        relevant["accessible_gate"] = section_data.get("accessible_gate")

    # Transport context
    transport_keywords = {"transport", "metro", "bus", "train", "rideshare", "uber", "taxi", "travel"}
    if transport_keywords & set(query_lower.split()):
        relevant["transport"] = context.get("transport", {})

    # Weather / heat context
    weather_keywords = {"weather", "hot", "heat", "cold", "rain", "sunny", "temperature"}
    if weather_keywords & set(query_lower.split()):
        relevant["weather"] = context.get("weather", {})

    # Food context
    food_keywords = {"food", "eat", "drink", "concession", "halal", "vegan", "snack", "hungry"}
    if food_keywords & set(query_lower.split()):
        section_data = zones.get("sections", {}).get(section, {})
        concourse = section_data.get("concourse", "")
        relevant["food_nearby"] = zones.get("food_concessions", {}).get(concourse, [])
        relevant["nearest_concourse"] = concourse

    # Accessibility context (always injected if flagged in profile)
    if profile.get("accessibility_needs"):
        relevant["accessible_restroom"] = zones.get("accessible_restrooms", {}).get(
            zones.get("sections", {}).get(section, {}).get("concourse", ""), ""
        )
        relevant["accessible_route"] = zones.get("accessible_routes", {}).get(
            f"{profile.get('accessibility_needs', [])}", ""
        )
        relevant["sensory_friendly_zones"] = [
            z["name"] + " — " + z["location"]
            for z in zones.get("sensory_friendly_zones", [])
        ]

    # Active announcements (always include — may contain critical safety info)
    relevant["active_announcements"] = context.get("active_announcements", [])

    return relevant


# ── Prompt builder ────────────────────────────────────────────────────────────

def build_prompt(
    user_query: str,
    context: dict[str, Any],
    profile: dict[str, Any],
    zones: dict[str, Any],
    accessibility_flags: list[str],
) -> str:
    """Assemble the final reasoning prompt for the LLM.

    Combines the sanitized user query with selected context fields and
    any proactive accessibility flags identified by accessibility.py.

    Args:
        user_query: Sanitized user query string.
        context: Full live context dictionary.
        profile: Full user profile dictionary.
        zones: Full zones dictionary.
        accessibility_flags: List of proactive accessibility notices from accessibility.py.

    Returns:
        Fully assembled prompt string ready for LLM consumption.
    """
    clean_query = sanitize_input(user_query)
    relevant = extract_relevant_fields(context, profile, zones, clean_query)

    context_block = json.dumps(relevant, indent=2, ensure_ascii=False)

    accessibility_section = ""
    if accessibility_flags:
        flags_text = "\n".join(f"  - {flag}" for flag in accessibility_flags)
        accessibility_section = (
            f"\n⚠️ PROACTIVE ACCESSIBILITY NOTICES (address these first):\n{flags_text}\n"
        )

    prompt = (
        f"LIVE STADIUM CONTEXT:\n{context_block}\n"
        f"{accessibility_section}"
        f"\nFAN QUERY: {clean_query}\n\n"
        f"Based on the live context above, provide a specific, actionable recommendation. "
        f"Name exact gates, routes, or zones. Do not give generic advice."
    )

    logger.debug("Built prompt (%d chars) for query: '%s'", len(prompt), clean_query[:60])
    return prompt
