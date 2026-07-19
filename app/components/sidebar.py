"""
sidebar.py — Shared navigation sidebar and simulation controls.

Consistent branding header across all pages with a collapsed 'Simulation Controls'
expander at the bottom for testing real-time context changes.
"""

from typing import Any
import streamlit as st

from app.llm_service import clear_cache, get_active_provider


def render_sidebar() -> None:
    """Render the persistent sidebar navigation and simulation controls."""
    context = st.session_state.get("context", {})
    profile = st.session_state.get("profile", {})

    with st.sidebar:
        st.markdown(
            """
            <div style="padding-bottom: 12px;">
                <h2 style="font-size: 1.5rem; margin: 0; color: #38bdf8;">StadiumMate AI</h2>
                <div style="font-size: 0.8rem; color: #94a3b8;">FIFA World Cup 2026 Companion</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Provider status (clean status pill — no raw "MOCK MODE" text)
        provider = get_active_provider()
        if provider == "mock":
            st.markdown(
                '<div style="background: rgba(56, 189, 248, 0.15); border: 1px solid rgba(56, 189, 248, 0.3); color: #38bdf8; padding: 4px 10px; border-radius: 8px; font-size: 0.75rem; font-weight: 700; text-align: center; margin-bottom: 16px;">⚡ SYSTEM ACTIVE — DEMO ENGINE</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div style="background: rgba(16, 185, 129, 0.15); border: 1px solid #10b981; color: #34d399; padding: 4px 10px; border-radius: 8px; font-size: 0.75rem; font-weight: 700; text-align: center; margin-bottom: 16px;">🤖 LIVE AI — {provider.upper()}</div>',
                unsafe_allow_html=True,
            )

        st.divider()

        # Collapsed Simulation Controls at the bottom
        with st.expander("⚙️ Simulation & Profile Controls", expanded=False):
            st.caption("Adjust simulated IoT feeds to test dynamic AI responses.")
            
            # Kickoff Countdown
            kickoff = st.slider(
                label="Kickoff Countdown (Minutes)",
                min_value=0,
                max_value=90,
                value=int(context.get("kickoff_in_minutes", 18)),
            )
            if kickoff != context.get("kickoff_in_minutes"):
                st.session_state.context["kickoff_in_minutes"] = kickoff
                clear_cache()
                st.session_state.pop("operator_recommendation", None)

            # Gate 3 Load
            gate3_density = st.select_slider(
                label="Gate 3 Perimeter Load",
                options=["low", "medium", "high"],
                value=context.get("crowd_density", {}).get("Gate 3", "high"),
            )
            st.session_state.context.setdefault("crowd_density", {})["Gate 3"] = gate3_density

            st.markdown("---")
            st.markdown("**Accessibility Preferences**")
            needs = profile.get("accessibility_needs", [])
            wheelchair = st.checkbox("Wheelchair Access", value="wheelchair" in needs)
            sensory = st.checkbox("Sensory Friendly", value="sensory" in needs)
            visual = st.checkbox("Visual Guide", value="visual" in needs)
            hearing = st.checkbox("Hearing Loop", value="hearing" in needs)

            new_needs = []
            if wheelchair:
                new_needs.append("wheelchair")
            if sensory:
                new_needs.append("sensory")
            if visual:
                new_needs.append("visual")
            if hearing:
                new_needs.append("hearing")
            st.session_state.profile["accessibility_needs"] = new_needs

            st.markdown("---")
            if st.button("Reset Chat Session", use_container_width=True):
                st.session_state.chat_history = []
                clear_cache()
                st.rerun()
