"""
fan_portal.py — Dedicated Fan Portal Page.

Displays:
  - Match scoreboard banner & kickoff timer
  - Interactive pitch congestion visualizer
  - Proactive accessibility notices (if flagged on profile)
  - Quick action launcher buttons that route directly to Assistant Chat
"""

import streamlit as st
from app.accessibility import check_accessibility_needs
from app.components.cards import render_stadium_pitch, render_status_card


def render_fan_portal() -> None:
    """Render the Fan Portal interface."""
    context = st.session_state.get("context", {})
    profile = st.session_state.get("profile", {})
    zones = st.session_state.get("zones", {})
    pages = st.session_state.get("pages", {})

    venue = context.get("venue", {})
    kickoff = context.get("kickoff_in_minutes", 18)
    match_name = venue.get("match", "USA vs MEXICO")
    stadium_name = venue.get("name", "SoFi Stadium")
    seat_section = profile.get("seat_section", "Section C")

    # 1. Match Scoreboard Banner
    st.markdown(
        f"""
        <div style="background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(2, 132, 199, 0.15) 100%);
                    border: 1px solid rgba(16, 185, 129, 0.3); border-radius: 12px; padding: 20px 24px; margin-bottom: 20px;">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
                <div>
                    <div style="font-size: 0.8rem; font-weight: 700; color: #34d399; text-transform: uppercase;">
                        MATCH DAY FAN COMPANION
                    </div>
                    <h2 style="font-size: 1.8rem; margin: 2px 0 0 0; color: #f8fafc;">{match_name}</h2>
                    <div style="color: #94a3b8; font-size: 0.95rem; margin-top: 4px;">
                        📍 {stadium_name} &nbsp;|&nbsp; 🎟️ Assigned Ticket: <strong>{seat_section}</strong>
                    </div>
                </div>
                <div>
                    <span class="urgent-badge">⏱️ Kickoff in {kickoff} min</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 2. Key Metrics Row
    col1, col2, col3 = st.columns(3)
    weather = context.get("weather", {})
    crowd = context.get("crowd_density", {})
    gate3_load = crowd.get("Gate 3", "high")

    with col1:
        render_status_card("Current Zone", context.get("current_zone", "Gate 3 Plaza"), "Fan turnstile perimeter", "📍")
    with col2:
        render_status_card("Gate 3 Load", gate3_load.upper(), "Assigned nearest entrance", "🚪", border_color="#ef4444" if gate3_load == "high" else "#10b981")
    with col3:
        render_status_card("Weather", f"{weather.get('temp_c', 28)}°C {weather.get('condition', 'Sunny').title()}", "Moderate heat index", "🌤️")

    st.markdown("---")

    # 3. Proactive Accessibility Panel
    a11y_flags = check_accessibility_needs(profile, context, zones)
    if a11y_flags:
        with st.expander("♿ Proactive Accessibility Assistance", expanded=True):
            for flag in a11y_flags:
                st.markdown(flag)
        st.markdown("---")

    # 4. Interactive Stadium Pitch Visualizer
    render_stadium_pitch(context)

    st.markdown("---")

    # 5. Quick Action Hub (Routes to Assistant Chat with pre-filled query)
    st.markdown("## ⚡ Quick Assistance Actions")
    st.caption("Clicking an action launches the GenAI Assistant Chat with that query pre-populated.")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        if st.button("Fastest Gate Route", use_container_width=True, key="btn_quick_gate"):
            st.session_state.pending_query = f"Which gate has the shortest queue to reach {seat_section} before kickoff in {kickoff} minutes?"
            if "chat" in pages:
                st.switch_page(pages["chat"])

    with c2:
        if st.button("Wheelchair Path", use_container_width=True, key="btn_quick_a11y"):
            st.session_state.pending_query = f"Where is the nearest accessible wheelchair entrance and restroom for {seat_section}?"
            if "chat" in pages:
                st.switch_page(pages["chat"])

    with c3:
        if st.button("Halal / Food Nearby", use_container_width=True, key="btn_quick_food"):
            st.session_state.pending_query = f"Where can I find halal food options near {seat_section} with short lines?"
            if "chat" in pages:
                st.switch_page(pages["chat"])

    with c4:
        if st.button("Transit Status Alert", use_container_width=True, key="btn_quick_transit"):
            st.session_state.pending_query = "What is the live status of Metro lines and rideshare drop-off zones after the match?"
            if "chat" in pages:
                st.switch_page(pages["chat"])


if __name__ == "__main__":
    render_fan_portal()
else:
    render_fan_portal()
