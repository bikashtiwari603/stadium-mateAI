"""
accessibility.py — Proactive accessibility flag detection and route resolution.

Pure functions — no LLM calls, no I/O side effects. Fully testable in isolation.

The module inspects the user profile for accessibility needs and cross-references
the venue zone data to produce proactive notices that are injected into the LLM
prompt BEFORE the user even asks — ensuring fans with disabilities always get
the right info without having to know to ask for it.
"""

import logging
from typing import Any

logger = logging.getLogger(__name__)

# ── Named constants ────────────────────────────────────────────────────────────
WHEELCHAIR_NEED = "wheelchair"
SENSORY_NEED = "sensory"
VISUAL_NEED = "visual"
HEARING_NEED = "hearing"

HIGH_CROWD_DENSITY = "high"
KICKOFF_URGENT_THRESHOLD_MINUTES = 20  # Under this → urgency flag triggered


# ── Public API ─────────────────────────────────────────────────────────────────

def check_accessibility_needs(
    profile: dict[str, Any],
    context: dict[str, Any],
    zones: dict[str, Any],
) -> list[str]:
    """Detect accessibility needs from the user profile and produce proactive notices.

    Inspects the profile's `accessibility_needs` list and generates
    context-aware notices for each identified need, without requiring
    the user to ask.

    Args:
        profile: User profile dictionary (from user_profile.json).
        context: Live stadium context dictionary (from live_context.json).
        zones: Venue zone metadata dictionary (from zones.json).

    Returns:
        List of proactive accessibility notice strings.
    """
    needs: list[str] = profile.get("accessibility_needs", [])
    if not needs:
        return []

    flags: list[str] = []
    section = profile.get("seat_section", "")
    kickoff_minutes = context.get("kickoff_in_minutes", 999)

    if WHEELCHAIR_NEED in needs:
        flags.extend(_wheelchair_flags(section, zones, kickoff_minutes))

    if SENSORY_NEED in needs:
        flags.extend(_sensory_flags(zones))

    if VISUAL_NEED in needs:
        flags.extend(_visual_flags(section, zones))

    if HEARING_NEED in needs:
        flags.extend(_hearing_flags())

    if flags:
        logger.info("Generated %d accessibility flags for profile section=%s", len(flags), section)

    return flags


def get_accessible_route(section: str, zones: dict[str, Any]) -> str:
    """Resolve the accessible route description for a given seat section.

    Looks up the section's accessible gate from zones.json and finds
    the matching route from the accessible_routes map.

    Args:
        section: Seat section identifier (e.g. 'Section C').
        zones: Venue zone metadata dictionary.

    Returns:
        Human-readable accessible route string, or a fallback message.
    """
    sections = zones.get("sections", {})
    section_data = sections.get(section, {})
    accessible_gate = section_data.get("accessible_gate", "")

    if not accessible_gate:
        logger.warning("No accessible gate found for section: %s", section)
        return "Please ask a venue volunteer for accessible route assistance."

    route_key = f"{accessible_gate} to {section}"
    routes = zones.get("accessible_routes", {})
    route = routes.get(route_key, "")

    if route:
        return route

    # Construct a generic description from available data
    return (
        f"Enter via {accessible_gate} (designated accessible entry) → "
        f"follow blue tactile floor path and elevator signs → {section} accessible seating."
    )


def get_nearest_accessible_restroom(section: str, zones: dict[str, Any]) -> str:
    """Find the nearest accessible restroom for a given seat section.

    Resolves via: section → concourse → accessible_restrooms map.

    Args:
        section: Seat section identifier.
        zones: Venue zone metadata dictionary.

    Returns:
        Location string for the nearest accessible restroom.
    """
    sections = zones.get("sections", {})
    section_data = sections.get(section, {})
    concourse = section_data.get("concourse", "")

    if not concourse:
        return "Ask a venue volunteer for the nearest accessible restroom."

    restrooms = zones.get("accessible_restrooms", {})
    location = restrooms.get(concourse, "")

    return location or f"Accessible restroom in {concourse} — follow the universal access symbol signage."


def is_crowd_density_high_at_accessible_gate(
    section: str,
    zones: dict[str, Any],
    context: dict[str, Any],
) -> bool:
    """Check whether the accessible gate for a section is currently at high crowd density.

    Args:
        section: Seat section identifier.
        zones: Venue zone metadata dictionary.
        context: Live stadium context dictionary.

    Returns:
        True if the accessible gate has high crowd density, False otherwise.
    """
    sections = zones.get("sections", {})
    accessible_gate = sections.get(section, {}).get("accessible_gate", "")
    crowd_density = context.get("crowd_density", {})
    return crowd_density.get(accessible_gate, "") == HIGH_CROWD_DENSITY


# ── Private helpers ────────────────────────────────────────────────────────────

def _wheelchair_flags(
    section: str,
    zones: dict[str, Any],
    kickoff_minutes: int,
) -> list[str]:
    """Generate wheelchair-specific proactive notices.

    Args:
        section: Seat section identifier.
        zones: Venue zone metadata dictionary.
        kickoff_minutes: Minutes until kickoff (urgency signal).

    Returns:
        List of wheelchair-related flag strings.
    """
    flags: list[str] = []
    sections = zones.get("sections", {})
    section_data = sections.get(section, {})
    accessible_gate = section_data.get("accessible_gate", "Gate 5")
    concourse = section_data.get("concourse", "")

    route = get_accessible_route(section, zones)
    restroom = get_nearest_accessible_restroom(section, zones)

    flags.append(f"♿ Accessible Entry: Use {accessible_gate} for priority wheelchair boarding.")
    flags.append(f"🗺️ Accessible Route: {route}")
    flags.append(f"🚻 Nearest Accessible Restroom: {restroom}")

    if kickoff_minutes <= KICKOFF_URGENT_THRESHOLD_MINUTES:
        flags.append(
            f"⏱️ Urgency: Only {kickoff_minutes} minutes to kickoff — proceed to {accessible_gate} now "
            f"to use the priority accessible lane and avoid queue buildup."
        )

    return flags


def _sensory_flags(zones: dict[str, Any]) -> list[str]:
    """Generate sensory-friendly zone notices.

    Args:
        zones: Venue zone metadata dictionary.

    Returns:
        List of sensory-related flag strings.
    """
    sensory_zones = zones.get("sensory_friendly_zones", [])
    if not sensory_zones:
        return ["🔇 Sensory Support: Please ask a venue volunteer for the nearest quiet room."]

    notices = []
    for zone in sensory_zones:
        name = zone.get("name", "Quiet Room")
        location = zone.get("location", "")
        amenities = ", ".join(zone.get("amenities", []))
        notices.append(f"🔇 Sensory-Friendly Zone — {name}: {location}. Amenities: {amenities}.")

    return notices


def _visual_flags(section: str, zones: dict[str, Any]) -> list[str]:
    """Generate visual impairment navigation notices.

    Args:
        section: Seat section identifier.
        zones: Venue zone metadata dictionary.

    Returns:
        List of visual-assistance flag strings.
    """
    sections = zones.get("sections", {})
    accessible_gate = sections.get(section, {}).get("accessible_gate", "the designated accessible gate")
    return [
        f"👁️ Visual Assistance: Tactile floor paths are available from {accessible_gate} to your section. "
        f"Request a sighted guide service at the Accessibility Desk near {accessible_gate}."
    ]


def _hearing_flags() -> list[str]:
    """Generate hearing impairment notices.

    Returns:
        List of hearing-assistance flag strings.
    """
    return [
        "👂 Hearing Loop: Induction loop systems are active in all seating areas. "
        "Switch your hearing aid to T-mode for best reception.",
        "📱 Match info and announcements are available in real-time via the StadiumMate app "
        "text feed — no audio required.",
    ]
