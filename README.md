# 🏟️ StadiumMate AI
### GenAI-Powered Smart Stadium Companion — FIFA World Cup 2026

> *Built for the GenAI Hackathon 2026 | Works in fully offline/mock mode — no API key required to evaluate*

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.35-red.svg)](https://streamlit.io/)
[![Google GenAI SDK](https://img.shields.io/badge/Google_GenAI-2.12-green.svg)](https://pypi.org/project/google-genai/)
[![Test Suite](https://img.shields.io/badge/pytest-56_passed-brightgreen.svg)](tests/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 1. Chosen Vertical — Fan-First Smart Stadium Companion

**Why this vertical?**

FIFA World Cup 2026 will be the largest World Cup in history — 48 teams, 16 cities, 3 host nations (USA, Canada, Mexico), and projected attendance of 3.4+ million. That scale creates a genuinely hard problem: how do you give 70,000+ fans simultaneously arriving at a stadium *specific, contextual guidance* that accounts for their individual seat section, mobility needs, language, and live crowd conditions — not generic FAQs?

**What StadiumMate AI solves:**

| Problem | StadiumMate Solution |
|---|---|
| **Navigation** | Context-aware gate recommendations based on live crowd density + kickoff countdown + seat section — naming the *exact* gate, not "head to a less busy entrance". |
| **Visual Pitch Map** | Interactive turnstile load visualizer displaying real-time congestion per gate (`🟢 Low`, `🟡 Medium`, `🔴 High`). |
| **Crowd Congestion** | Real-time crowd density per gate/zone with proactive re-routing before fans hit queues. |
| **Multilingual** | Automatic language detection (`langdetect`); full response in the fan's language; on-demand stadium announcement translation. |
| **Accessibility** | Proactive wheelchair routes, sensory rooms, accessible restrooms — flagged automatically from the user profile, no need to ask. |
| **Transport** | Live transit status with specific route recommendations (e.g., "take Metro Line A, not B — B is running 10min late"). |
| **Operational Intelligence** | Secondary volunteer command dashboard with GenAI-generated crowd management action items for organizers. |

---

## 2. Approach and Logic

### Multipage Streamlit Architecture & Reasoning Pipeline

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                            SIMULATED IOT FEEDS                              │
├───────────────────────────────┬─────────────────────────────┬───────────────┤
│    data/live_context.json     │      data/zones.json        │ data/user_... │
│  - Gate crowd density         │  - Section → Gate mappings  │ - Seat & row  │
│  - Kickoff countdown          │  - Accessible routes        │ - Disability  │
│  - Transport & weather status │  - Quiet rooms & restrooms  │ - Preferred   │
└───────────────┬───────────────┴──────────────┬──────────────┴───────┬───────┘
                │                              │                      │
                └──────────────────────┬───────┴──────────────────────┘
                                       │
                                       ▼
                       ┌───────────────────────────────┐
                       │      context_engine.py        │
                       │  1. sanitize_input()          │
                       │  2. extract_relevant_fields() │
                       │  3. accessibility.check_...() │
                       │  4. build_prompt()            │
                       └───────────────┬───────────────┘
                                       │
                                       ▼
                       ┌───────────────────────────────┐
                       │        llm_service.py         │
                       │  - SHA-256 prompt caching      │
                       │  - google-genai (Gemini 2.0)  │
                       │  - OpenAI / Anthropic         │
                       │  - Offline mock fallback      │
                       └───────────────┬───────────────┘
                                       │
                                       ▼
                       ┌───────────────────────────────┐
                       │        multilingual.py        │
                       │  - detect_language()          │
                       │  - translate_announcement()   │
                       └───────────────┬───────────────┘
                                       │
                                       ▼
 ┌─────────────────────────────────────┴─────────────────────────────────────┐
 │               MULTIPAGE STADIUMMATE AI (st.navigation)                    │
 ├───────────────────┬──────────────────┬─────────────────┬──────────────────┤
 │      Home         │    Fan Portal    │ Operator View   │  Assistant Chat  │
 │ (home.py)         │ (fan_portal.py)  │(operator_por...)│(assistant_chat..)│
 └───────────────────┴──────────────────┴─────────────────┴──────────────────┘
```

**Key Design Principle:** `extract_relevant_fields()` selects only the 6–8 most relevant data fields per query rather than dumping raw JSON. This keeps prompt token counts minimal and forces the LLM to reason strictly over structured situational data.

---

## 3. How the Solution Works

### Multipage User & Operator Flow

```
1. Home Landing Page (pages_content/home.py)
   └─ Displays match day live status strip & high-impact value proposition
   └─ Features 3 solution tiles linking directly to Fan Portal, Operator Dashboard, and Assistant Chat
   └─ Highlights 3-step architecture flow: Live Context Feed → GenAI Reasoning → Real-Time Guidance

2. Fan Portal Page (pages_content/fan_portal.py)
   └─ Live match day scoreboard & kickoff countdown banner
   └─ Interactive turnstile load visualizer (render_stadium_pitch)
   └─ Proactive Accessibility panel auto-injected if user profile flags mobility/sensory needs
   └─ Quick action buttons (Fastest Gate, Wheelchair Path, Food Nearby, Transit Alert) that route directly to Assistant Chat with pre-populated queries

3. Operator Dashboard Page (pages_content/operator_portal.py)
   └─ High information density, tactical command layout for venue organizers
   └─ Real-time perimeter gate load cards & checkpoint lane status
   └─ Concourse & fan zone capacity progress meters with CRITICAL LOAD threshold alerts
   └─ GenAI-generated volunteer action briefings (generate_operator_brief)

4. Assistant Chat Page (pages_content/assistant_chat.py)
   └─ Full-height conversational interface supporting multi-turn dialogues
   └─ Top language selector dropdown (Auto-detect, English, Spanish, French, German, Japanese, Arabic, etc.)
   └─ Auto-submits pending queries passed from Fan Portal quick actions
   └─ Clean assistant message bubbles with zero raw "MOCK MODE" text displayed
```

### Running Locally

```bash
# 1. Clone the repository
git clone <repo-url>
cd StadiumMate

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate     # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env to set your API key, or leave LLM_PROVIDER=gemini (or mock)

# 5. Run the Streamlit application
streamlit run app/main.py
```

Access the app in your browser at **`http://localhost:8501`**.

---

## 4. Assumptions Made

### Simulated Live Data

The three data files (`data/live_context.json`, `data/zones.json`, `data/user_profile.json`) simulate real-time data feeds that **do not exist yet** for FIFA World Cup 2026:

| Simulated File | What it represents | Production equivalent |
|---|---|---|
| `live_context.json` | Crowd density per gate, kickoff countdown, transport status, weather | FIFA venue IoT sensors + crowd management API + transit APIs (e.g., LA Metro GTFS-RT) |
| `zones.json` | Venue layout, accessible routes, section-to-gate mappings | FIFA venue operations database, updated pre-match by stadium managers |
| `user_profile.json` | Fan's seat section, accessibility needs, language | FIFA+ account API (official FIFA fan identity platform) with registered accessibility accommodations |

- **Security & PII**: Zero PII persisted. User profile JSON is read-only. Chat history lives purely in Streamlit session memory. Input queries pass through prompt injection sanitization (`sanitize_input`).
- **SDK & Model**: Uses the latest official `google-genai` SDK with `gemini-2.0-flash` (with fallback to OpenAI, Anthropic, or Mock).

---

## How to Run Unit Tests

```bash
# Run the complete test suite (no API key required — all tests run in mock mode)
pytest tests/ -v

# Run individual test modules
pytest tests/test_accessibility.py -v
pytest tests/test_context_engine.py -v
pytest tests/test_llm_service.py -v
```

**Test Results:** `56 passed in 2.36s` (100% pass rate).

---

## Project Structure

```
StadiumMate/
├── app/
│   ├── main.py                  # Entrypoint: sets up st.navigation router & page config
│   ├── pages_content/
│   │   ├── home.py               # Landing page (hero banner, solution tiles, 3-step flow)
│   │   ├── fan_portal.py         # Fan companion (scoreboard, pitch visualizer, quick launcher)
│   │   ├── operator_portal.py    # Operator/volunteer command view (telemetry & briefing)
│   │   └── assistant_chat.py     # Dedicated full chat interface & language selector
│   ├── components/
│   │   ├── theme.py              # Shared CSS design system tokens
│   │   ├── sidebar.py             # Shared sidebar branding & simulation controls
│   │   └── cards.py               # Reusable UI cards & pitch visualizer
│   ├── llm_service.py           # Provider-agnostic LLM layer (google-genai / OpenAI / Anthropic / Mock)
│   ├── context_engine.py        # Prompt builder & input sanitizer
│   ├── accessibility.py         # Proactive accessibility flag engine
│   ├── multilingual.py          # BCP-47 language detection & translation
│   └── operator_view.py         # Pure operational decision logic
├── data/
│   ├── live_context.json        # Simulated live stadium IoT feed
│   ├── zones.json               # Venue layout + accessible routes
│   └── user_profile.json       # Fan profile (simulates FIFA+ account)
├── tests/
│   ├── test_context_engine.py
│   ├── test_accessibility.py
│   └── test_llm_service.py
├── .env.example                 # Environment template
├── .gitignore
├── requirements.txt
├── README.md
└── LICENSE
```
