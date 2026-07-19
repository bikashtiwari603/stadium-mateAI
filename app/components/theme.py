"""
theme.py — Shared CSS styling and design system tokens.

Injected across all pages to guarantee visual consistency:
  - Single primary accent color (#10b981 / green pitch accent)
  - Single border-radius value (12px)
  - Unified typography scale (Plus Jakarta Sans & Outfit)
  - Clean Material icon support without emojis
"""

import streamlit as st


def inject_theme() -> None:
    """Inject unified global CSS tokens and components across all pages."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Outfit:wght@400;600;700;800&display=swap');

        :root {
            --primary-accent: #10b981;
            --primary-hover: #059669;
            --secondary-accent: #0284c7;
            --bg-gradient: radial-gradient(circle at 50% -20%, #0d2338 0%, #06111e 50%, #02070f 100%);
            --card-bg: rgba(15, 23, 42, 0.75);
            --card-border: rgba(56, 189, 248, 0.18);
            --border-radius: 12px;
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --font-main: 'Plus Jakarta Sans', sans-serif;
            --font-title: 'Outfit', sans-serif;
        }

        html, body, [class*="css"] {
            font-family: var(--font-main);
        }

        .stApp {
            background: var(--bg-gradient);
            color: var(--text-main);
        }

        /* Sidebar Styling */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #091526 0%, #040914 100%) !important;
            border-right: 1px solid var(--card-border) !important;
        }
        [data-testid="stSidebar"] * {
            color: #cbd5e1 !important;
        }

        /* Typography */
        h1, h2, h3 {
            font-family: var(--font-title);
            font-weight: 700;
            color: var(--text-main) !important;
        }

        /* Reusable UI Cards */
        .ui-card {
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: var(--border-radius);
            padding: 20px;
            backdrop-filter: blur(12px);
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
            margin-bottom: 16px;
        }

        .hero-banner {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(2, 132, 199, 0.15) 100%);
            border: 1px solid rgba(16, 185, 129, 0.3);
            border-radius: var(--border-radius);
            padding: 28px;
            margin-bottom: 24px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.4);
        }

        .status-badge {
            background: rgba(16, 185, 129, 0.18);
            border: 1px solid var(--primary-accent);
            color: #34d399;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 700;
            display: inline-block;
        }

        .urgent-badge {
            background: linear-gradient(90deg, #ef4444, #b91c1c);
            color: #ffffff;
            padding: 6px 14px;
            border-radius: 20px;
            font-weight: 700;
            font-size: 0.85rem;
            display: inline-block;
        }

        /* Chat bubbles */
        .chat-user {
            background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%);
            border-radius: var(--border-radius) var(--border-radius) 4px var(--border-radius);
            padding: 14px 18px;
            margin: 10px 0;
            color: #ffffff;
            font-size: 0.95rem;
            box-shadow: 0 4px 12px rgba(2, 132, 199, 0.2);
        }

        .chat-assistant {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            border-radius: var(--border-radius) var(--border-radius) var(--border-radius) 4px;
            padding: 18px 22px;
            margin: 10px 0;
            border: 1px solid var(--card-border);
            color: #f1f5f9;
            font-size: 0.95rem;
            line-height: 1.6;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
        }

        /* Streamlit Input Fixes */
        .stTextInput input {
            background: rgba(15, 23, 42, 0.8) !important;
            border: 1px solid var(--card-border) !important;
            color: #f8fafc !important;
            border-radius: var(--border-radius) !important;
        }
        .stTextInput input:focus {
            border-color: var(--primary-accent) !important;
        }

        .stButton>button {
            border-radius: var(--border-radius) !important;
            font-weight: 600 !important;
            transition: all 0.2s ease-in-out !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
