"""
operator_view.py — Pure operational logic and briefing prompt helpers.

Contains prompt construction and context formatting helpers for operator/volunteer
decision-making. UI rendering is hosted in app/pages_content/operator_portal.py.
"""

import logging
from typing import Any

from app.llm_service import call_llm

logger = logging.getLogger(__name__)


def generate_operator_brief(context: dict[str, Any]) -> str:
    """Generate a GenAI volunteer action briefing based on current stadium telemetry.

    Args:
        context: Live stadium context dictionary.

    Returns:
        3-point operational action brief string.
    """
    crowd = context.get("crowd_density", {})
    occupancy = context.get("zone_occupancy_pct", {})
    kickoff = context.get("kickoff_in_minutes", "unknown")

    high_density_gates = [g for g, d in crowd.items() if d == "high"]
    critical_zones = [z for z, pct in occupancy.items() if pct >= 85]
    delayed_transport = [
        r for r, s in context.get("transport", {}).items()
        if "delayed" in s or s == "congested"
    ]

    operator_prompt = (
        f"You are advising FIFA stadium volunteer coordinators. Kickoff is in {kickoff} minutes. "
        f"High crowd density gates: {', '.join(high_density_gates) or 'None'}. "
        f"Critical occupancy zones (>85%): {', '.join(critical_zones) or 'None'}. "
        f"Delayed/congested transport: {', '.join(delayed_transport) or 'None'}. "
        f"\nProvide 3 specific, prioritized action items for volunteers RIGHT NOW. "
        f"Each item must name the exact gate or zone and the action required. Be direct and urgent."
    )

    try:
        return call_llm(prompt=operator_prompt, language="en")
    except Exception as exc:
        logger.error("Failed to generate operator brief: %s", exc)
        return "Deploy extra volunteers to high-load gates (Gate 3) and direct overflow to Gate 5."
