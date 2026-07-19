"""
operator_portal.py — Dedicated Operator & Volunteer Command Dashboard Page.

Renders high-density tactical operational telemetry:
  - Perimeter gate load cards with security lane status
  - Concourse & Fan zone capacity meters with warning/critical threshold flags
  - Transit route status indicators
  - GenAI-generated volunteer briefing dispatch
  - Active venue PA bulletins
"""

import logging
import streamlit as st
from app.components.cards import render_capacity_meter
from app.llm_service import call_llm

logger = logging.getLogger(__name__)


def render_operator_portal() -> None:
    """Render the high-density tactical operator dashboard."""
    context = st.session_state.get("context", {})
    zones = st.session_state.get("zones", {})

    # 1. Header Banner
    st.markdown(
        """
        <div style="background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.95) 100%);
                    border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 12px; padding: 20px 24px; margin-bottom: 20px;">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
                <div>
                    <div style="font-size: 0.78rem; font-weight: 700; color: #38bdf8; text-transform: uppercase; letter-spacing: 0.08em;">
                        STADIUM OPERATIONS COMMAND CENTER
                    </div>
                    <h2 style="font-size: 1.75rem; margin: 2px 0 0 0; color: #f8fafc;">Tactical Crowd Intelligence</h2>
                    <p style="color: #94a3b8; margin: 4px 0 0 0; font-size: 0.9rem;">
                        Real-time perimeter turnstile load, concourse occupancy, and automated GenAI volunteer dispatch briefing.
                    </p>
                </div>
                <div style="background: rgba(14, 165, 233, 0.2); color: #38bdf8; border: 1px solid #0284c7;
                            padding: 6px 14px; border-radius: 20px; font-weight: 700; font-size: 0.8rem;">
                    📡 LIVE TELEMETRY FEED
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_gates, col_capacity = st.columns(2)

    # 2. Perimeter Gate Load Telemetry Cards
    with col_gates:
        st.markdown("### 🚪 Perimeter Gate Load Telemetry")
        crowd = context.get("crowd_density", {})
        security = context.get("security_checkpoints", {})

        if not crowd:
            st.info("No crowd telemetry available.")
        else:
            for gate, density in crowd.items():
                if density == "high":
                    border_color = "#ef4444"
                    status_text = "HIGH CONGESTION"
                elif density == "medium":
                    border_color = "#f59e0b"
                    status_text = "MODERATE LOAD"
                else:
                    border_color = "#10b981"
                    status_text = "OPTIMAL FLOW"

                checkpoint_status = security.get(gate, "unknown").replace("_", " ").title()

                st.markdown(
                    f"""
                    <div style="background: rgba(15, 23, 42, 0.7); border-left: 4px solid {border_color};
                                border-radius: 8px; padding: 10px 14px; margin-bottom: 8px; border-top: 1px solid rgba(255,255,255,0.05); border-right: 1px solid rgba(255,255,255,0.05); border-bottom: 1px solid rgba(255,255,255,0.05);">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <strong style="color: #f8fafc; font-size: 1rem;">{gate}</strong>
                            <span style="font-size: 0.8rem; font-weight: 700; color: {border_color};">{status_text}</span>
                        </div>
                        <div style="font-size: 0.8rem; color: #94a3b8; margin-top: 2px;">
                            Checkpoint Lane: <em>{checkpoint_status}</em>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    # 3. Concourse & Fan Zone Capacity Progress Meters
    with col_capacity:
        st.markdown("### 📊 Concourse & Zone Capacity")
        occupancy = context.get("zone_occupancy_pct", {})

        if not occupancy:
            st.info("No capacity telemetry available.")
        else:
            for zone, pct in occupancy.items():
                render_capacity_meter(zone, pct)

    st.markdown("---")

    # 4. Transit & Access Route Status
    st.markdown("### 🚇 Perimeter Transit & Access Status")
    transport = context.get("transport", {})
    if transport:
        t_cols = st.columns(min(len(transport), 3))
        for idx, (route, status) in enumerate(transport.items()):
            icon = "🔴" if "delayed" in status or status == "congested" else "🟢"
            label = status.replace("_", " ").title()
            with t_cols[idx % 3]:
                st.markdown(
                    f"""
                    <div style="background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(56, 189, 248, 0.2);
                                border-radius: 8px; padding: 10px 14px; margin-bottom: 8px;">
                        <div style="font-size: 0.8rem; color: #94a3b8; font-weight: 600;">{route}</div>
                        <div style="font-size: 1rem; font-weight: 700; color: #f8fafc; margin-top: 2px;">
                            {icon} {label}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.markdown("---")

    # 5. GenAI Volunteer Action Briefing
    st.markdown("### 🤖 GenAI Operational Action Briefing")

    cache_key = "operator_recommendation"
    if cache_key in st.session_state:
        st.success(st.session_state[cache_key])
    else:
        crowd = context.get("crowd_density", {})
        occupancy = context.get("zone_occupancy_pct", {})
        kickoff = context.get("kickoff_in_minutes", "unknown")

        high_density_gates = [g for g, d in crowd.items() if d == "high"]
        critical_zones = [z for z, pct in occupancy.items() if pct >= 85]

        operator_prompt = (
            f"You are advising FIFA stadium volunteer coordinators. Kickoff is in {kickoff} minutes. "
            f"High crowd density gates: {', '.join(high_density_gates) or 'None'}. "
            f"Critical occupancy zones (>85%): {', '.join(critical_zones) or 'None'}. "
            f"Provide 3 specific, prioritized action items for volunteers RIGHT NOW. "
            f"Each item must name the exact gate or zone and the action required. Be direct and urgent."
        )

        with st.spinner("Generating real-time volunteer action brief..."):
            try:
                brief = call_llm(prompt=operator_prompt, language="en")
                st.session_state[cache_key] = brief
                st.success(brief)
            except Exception as exc:
                logger.error("Operator brief generation failed: %s", exc)
                st.warning("Unable to generate operational briefing at this time.")

    st.markdown("---")

    # 6. Active PA Bulletins
    st.markdown("### 📢 Active Venue PA Bulletins")
    announcements = context.get("active_announcements", [])
    if announcements:
        for ann in announcements:
            st.info(f"📣 {ann}")
    else:
        st.caption("No active operational alerts.")


if __name__ == "__main__":
    render_operator_portal()
else:
    render_operator_portal()
