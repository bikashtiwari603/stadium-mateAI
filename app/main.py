"""
main.py — StadiumMate AI Entrypoint & Multipage Navigation Router.

Configures Streamlit 1.35+ st.navigation:
  - Home Page (Landing overview & architecture)
  - Fan Portal (Match day scoreboard, pitch map, quick action launcher)
  - Operator Dashboard (Tactical perimeter gate telemetry & GenAI volunteer briefing)
  - Assistant Chat (Dedicated conversational GenAI assistant)
"""

import sys
from pathlib import Path
import streamlit as st

# Ensure project root is importable from subdirectories
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.components.sidebar import render_sidebar
from app.components.theme import inject_theme
from app.context_engine import (
    load_live_context,
    load_user_profile,
    load_zones,
)

# Vercel Python Runtime entrypoint compatibility
def handler(request=None, response=None):
    """Fallback handler for Vercel Python serverless runtime inspection."""
    return "StadiumMate AI — Smart Stadium Companion is active."

app = handler
application = handler

# Page Configuration
st.set_page_config(
    page_title="StadiumMate AI — Smart Stadium Companion",
    page_icon=":material/stadium:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize Session State
if "context" not in st.session_state:
    st.session_state.context = load_live_context()
if "profile" not in st.session_state:
    st.session_state.profile = load_user_profile()
if "zones" not in st.session_state:
    st.session_state.zones = load_zones()
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "language" not in st.session_state:
    st.session_state.language = "auto"
if "pending_query" not in st.session_state:
    st.session_state.pending_query = None

# Inject Unified Design System
inject_theme()

# Define Multipage Navigation Pages
base_path = Path(__file__).parent / "pages_content"

home_page = st.Page(
    str(base_path / "home.py"),
    title="Home Overview",
    icon=":material/stadium:",
    default=True,
)
fan_page = st.Page(
    str(base_path / "fan_portal.py"),
    title="Fan Portal",
    icon=":material/person:",
)
operator_page = st.Page(
    str(base_path / "operator_portal.py"),
    title="Operator Dashboard",
    icon=":material/monitoring:",
)
chat_page = st.Page(
    str(base_path / "assistant_chat.py"),
    title="Assistant Chat",
    icon=":material/forum:",
)

# Store Page Objects for cross-page navigation via st.switch_page
st.session_state.pages = {
    "home": home_page,
    "fan": fan_page,
    "operator": operator_page,
    "chat": chat_page,
}

pg = st.navigation(
    {
        "StadiumMate AI": [home_page, fan_page, operator_page, chat_page],
    }
)

# Render persistent sidebar and active page
render_sidebar()
pg.run()
