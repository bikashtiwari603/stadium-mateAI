"""
home.py — StadiumMate AI Product Landing Page.

Displays:
  - Live status strip (Match details, Kickoff countdown, Stadium status)
  - Hero banner with high-impact value proposition
  - 3 interactive feature tiles linking to Fan Portal, Operator Dashboard, and Assistant Chat
  - 3-step 'How It Works' visual architecture flow
"""

import streamlit as st


def render_home_page() -> None:
    """Render the main landing page overview."""
    context = st.session_state.get("context", {})
    venue = context.get("venue", {})
    kickoff = context.get("kickoff_in_minutes", 18)
    match_name = venue.get("match", "USA vs MEXICO")
    stadium_name = venue.get("name", "SoFi Stadium")

    # 1. Live Status Strip
    col_status_left, col_status_right = st.columns([3, 1])
    with col_status_left:
        st.markdown(
            f"""
            <div style="background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(56, 189, 248, 0.2);
                        padding: 10px 18px; border-radius: 10px; font-size: 0.9rem; color: #cbd5e1; margin-bottom: 20px;">
                ⚽ <strong>MATCH DAY LIVE:</strong> {match_name} @ {stadium_name} &nbsp;|&nbsp;
                <span class="urgent-badge">⏱️ Kickoff in {kickoff} mins</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_status_right:
        st.markdown(
            """
            <div style="text-align: right; margin-bottom: 20px;">
                <span class="status-badge">STADIUM TELEMETRY: ONLINE</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # 2. Hero Section
    st.markdown(
        """
        <div class="hero-banner">
            <h1 style="font-size: 2.6rem; margin: 0 0 10px 0; background: linear-gradient(90deg, #34d399, #38bdf8, #818cf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                StadiumMate AI
            </h1>
            <h3 style="font-size: 1.25rem; font-weight: 600; color: #38bdf8; margin: 0 0 14px 0;">
                Real-time GenAI guidance for every fan, every gate, every moment — FIFA World Cup 2026
            </h3>
            <p style="color: #94a3b8; font-size: 1.05rem; line-height: 1.6; max-width: 800px; margin: 0;">
                StadiumMate AI unifies live venue IoT telemetry, transit updates, and individual fan seat profiles
                to deliver situation-specific entry routes, accessibility accommodations, and operational crowd dispatch intelligence.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 3. Three Feature Tiles (linking to portals)
    st.markdown("## Platform Solutions")
    col_fan, col_op, col_chat = st.columns(3)

    pages = st.session_state.get("pages", {})

    with col_fan:
        st.markdown(
            """
            <div class="ui-card" style="height: 220px; display: flex; flex-direction: column; justify-content: space-between;">
                <div>
                    <h3 style="color: #34d399 !important; font-size: 1.25rem; margin-top: 0;">Fan Portal</h3>
                    <p style="color: #94a3b8; font-size: 0.9rem; line-height: 1.5;">
                        Interactive stadium pitch congestion map, turnstile load telemetry, seat navigation, and 1-click quick assistance.
                    </p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Explore Fan Portal →", use_container_width=True, key="btn_home_fan"):
            if "fan" in pages:
                st.switch_page(pages["fan"])

    with col_op:
        st.markdown(
            """
            <div class="ui-card" style="height: 220px; display: flex; flex-direction: column; justify-content: space-between;">
                <div>
                    <h3 style="color: #38bdf8 !important; font-size: 1.25rem; margin-top: 0;">Operator Command</h3>
                    <p style="color: #94a3b8; font-size: 0.9rem; line-height: 1.5;">
                        High-density perimeter gate telemetry, concourse capacity alerts, and automated GenAI volunteer briefings.
                    </p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Open Operator Dashboard →", use_container_width=True, key="btn_home_operator"):
            if "operator" in pages:
                st.switch_page(pages["operator"])

    with col_chat:
        st.markdown(
            """
            <div class="ui-card" style="height: 220px; display: flex; flex-direction: column; justify-content: space-between;">
                <div>
                    <h3 style="color: #818cf8 !important; font-size: 1.25rem; margin-top: 0;">Assistant Chat</h3>
                    <p style="color: #94a3b8; font-size: 0.9rem; line-height: 1.5;">
                        Dedicated conversational assistant supporting natural language queries in over 10 languages with context reasoning.
                    </p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Launch Assistant Chat →", use_container_width=True, key="btn_home_chat"):
            if "chat" in pages:
                st.switch_page(pages["chat"])

    st.markdown("---")

    # 4. 'How It Works' 3-Step Visual
    st.markdown("## Architecture & Reasoning Flow")
    step1, step2, step3 = st.columns(3)

    with step1:
        st.markdown(
            """
            <div class="ui-card" style="border-left: 4px solid #34d399;">
                <div style="font-size: 0.8rem; font-weight: 700; color: #34d399; text-transform: uppercase;">STEP 01</div>
                <h4 style="margin: 4px 0 8px 0; color: #f8fafc;">Live Context Feed</h4>
                <p style="color: #94a3b8; font-size: 0.85rem; margin: 0; line-height: 1.4;">
                    Ingests real-time gate turnstile load, transit delays, weather heat index, and ticket seat section data.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with step2:
        st.markdown(
            """
            <div class="ui-card" style="border-left: 4px solid #38bdf8;">
                <div style="font-size: 0.8rem; font-weight: 700; color: #38bdf8; text-transform: uppercase;">STEP 02</div>
                <h4 style="margin: 4px 0 8px 0; color: #f8fafc;">GenAI Reasoning</h4>
                <p style="color: #94a3b8; font-size: 0.85rem; margin: 0; line-height: 1.4;">
                    Context engine sanitizes input, extracts relevant fields, and prompts the LLM for situation-specific logic.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with step3:
        st.markdown(
            """
            <div class="ui-card" style="border-left: 4px solid #818cf8;">
                <div style="font-size: 0.8rem; font-weight: 700; color: #818cf8; text-transform: uppercase;">STEP 03</div>
                <h4 style="margin: 4px 0 8px 0; color: #f8fafc;">Real-Time Guidance</h4>
                <p style="color: #94a3b8; font-size: 0.85rem; margin: 0; line-height: 1.4;">
                    Delivers specific entry recommendations to fans and prioritized action dispatches to stadium volunteers.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )


if __name__ == "__main__":
    render_home_page()
else:
    render_home_page()
