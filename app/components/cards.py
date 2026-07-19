"""
cards.py — Reusable UI cards and visual telemetry components.

Provides standardized card builders so every page adheres to the exact
same design system tokens:
  - render_status_card()
  - render_capacity_meter()
  - render_icon_label()
  - render_stadium_pitch()
"""

from typing import Any, Optional
import streamlit as st


def render_status_card(
    title: str,
    value: str,
    subtitle: Optional[str] = None,
    icon: Optional[str] = None,
    border_color: Optional[str] = None,
) -> None:
    """Render a standardized status telemetry card."""
    style_border = f"border-left: 4px solid {border_color};" if border_color else ""
    icon_html = f"<span style='margin-right: 6px; font-weight: bold;'>{icon}</span>" if icon else ""
    subtitle_html = f"<div style='font-size: 0.82rem; color: #94a3b8; margin-top: 4px;'>{subtitle}</div>" if subtitle else ""

    st.markdown(
        f"""
        <div class="ui-card" style="{style_border}">
            <div style="font-size: 0.85rem; font-weight: 600; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.05em;">
                {title}
            </div>
            <div style="font-size: 1.3rem; font-weight: 700; color: #f8fafc; margin-top: 4px;">
                {icon_html}{value}
            </div>
            {subtitle_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_capacity_meter(
    label: str,
    value_pct: int,
    threshold_warning: int = 70,
    threshold_critical: int = 85,
) -> None:
    """Render a concourse capacity meter with visual threshold warnings."""
    if value_pct >= threshold_critical:
        status_text = "CRITICAL LOAD"
        color_code = "#ef4444"
    elif value_pct >= threshold_warning:
        status_text = "MODERATE LOAD"
        color_code = "#f59e0b"
    else:
        status_text = "OPTIMAL"
        color_code = "#10b981"

    st.markdown(
        f"""
        <div style="margin-bottom: 12px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                <span style="font-weight: 600; color: #e2e8f0; font-size: 0.92rem;">{label}</span>
                <span style="font-weight: 700; color: {color_code}; font-size: 0.85rem;">{value_pct}% ({status_text})</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.progress(value_pct / 100)


def render_icon_label(label: str, icon_text: str, color: Optional[str] = None) -> str:
    """Construct an inline icon label string."""
    color_style = f"color: {color};" if color else ""
    return f"<span style='{color_style} font-weight: 600;'>{icon_text} {label}</span>"


def render_stadium_pitch(context: dict[str, Any]) -> None:
    """Render an interactive stadium pitch map visualizer with gate load pills."""
    crowd = context.get("crowd_density", {})
    
    st.markdown(
        """
        <div style="background: linear-gradient(180deg, #06281b 0%, #03140e 100%);
                    border: 2px solid rgba(16, 185, 129, 0.4); border-radius: 12px;
                    padding: 20px; box-shadow: inset 0 0 40px rgba(0,0,0,0.8); margin-bottom: 20px;">
            <div style="text-align: center; margin-bottom: 14px;">
                <span style="font-family: 'Outfit', sans-serif; font-size: 1.1rem; font-weight: 700; color: #34d399;">
                    LIVE STADIUM CONGESTION & GATE LOAD MAP
                </span>
                <p style="font-size: 0.85rem; color: #94a3b8; margin: 2px 0 0 0;">
                    Real-time turnstile load across perimeter security zones
                </p>
            </div>
            <div style="display: flex; justify-content: space-around; align-items: center; flex-wrap: wrap; gap: 8px;">
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(max(len(crowd), 1))
    for idx, (gate, density) in enumerate(crowd.items()):
        if density == "high":
            badge_style = "background: rgba(239,68,68,0.25); color: #fca5a5; border: 1px solid #ef4444;"
        elif density == "medium":
            badge_style = "background: rgba(245,158,11,0.25); color: #fcd34d; border: 1px solid #f59e0b;"
        else:
            badge_style = "background: rgba(16,185,129,0.25); color: #6ee7b7; border: 1px solid #10b981;"

        with cols[idx]:
            st.markdown(
                f"""
                <div style="text-align: center;">
                    <div style="font-weight: 700; font-size: 0.82rem; color: #e2e8f0; margin-bottom: 4px;">{gate}</div>
                    <span style="display: inline-block; padding: 4px 10px; border-radius: 8px; font-size: 0.75rem; font-weight: 700; {badge_style}">
                        {density.upper()}
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("</div></div>", unsafe_allow_html=True)
