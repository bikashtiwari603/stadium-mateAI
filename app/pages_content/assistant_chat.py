"""
assistant_chat.py — Dedicated Multilingual GenAI Assistant Chat Page.

Displays:
  - Header controls (language selector & chat history reset)
  - Auto-submission of pending queries routed from Fan Portal quick actions
  - Full chat message history rendering
  - Suggested follow-up prompts below input form
"""

import logging
import streamlit as st

from app.accessibility import check_accessibility_needs
from app.context_engine import build_prompt
from app.llm_service import call_llm
from app.multilingual import (
    get_language_display_name,
    get_response_language,
    list_supported_languages,
)

logger = logging.getLogger(__name__)


def render_assistant_chat() -> None:
    """Render the full-height conversational Assistant Chat interface."""
    context = st.session_state.get("context", {})
    profile = st.session_state.get("profile", {})
    zones = st.session_state.get("zones", {})
    history = st.session_state.get("chat_history", [])

    # 1. Page Header & Language Bar
    col_header, col_lang, col_clear = st.columns([3, 2, 1])

    with col_header:
        st.markdown(
            """
            <div style="margin-bottom: 8px;">
                <h2 style="font-size: 1.6rem; margin: 0; color: #f8fafc;">GenAI Stadium Assistant</h2>
                <div style="font-size: 0.85rem; color: #94a3b8;">Context-aware real-time decision assistance for fans</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_lang:
        lang_options = [("auto", "Auto-detect")] + list_supported_languages()
        lang_codes = [c for c, _ in lang_options]
        lang_labels = [n for _, n in lang_options]
        current_idx = lang_codes.index(st.session_state.language) if st.session_state.language in lang_codes else 0
        
        selected_idx = st.selectbox(
            label="Response Language",
            options=range(len(lang_options)),
            format_func=lambda i: lang_labels[i],
            index=current_idx,
            label_visibility="collapsed",
        )
        st.session_state.language = lang_codes[selected_idx]

    with col_clear:
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

    st.markdown("---")

    # 2. Check for pending quick action query from Fan Portal
    if st.session_state.get("pending_query"):
        query = st.session_state.pending_query
        st.session_state.pending_query = None
        _process_chat_query(query, context, profile, zones)

    # 3. Chat History Display
    _render_chat_messages(history)

    st.markdown("---")

    # 4. Chat Input Form
    with st.form(key="chat_input_form", clear_on_submit=True):
        user_input = st.text_input(
            label="Message StadiumMate AI",
            placeholder="Ask anything — gate routes, halal food, transit status, wheelchair path...",
            label_visibility="collapsed",
        )
        col_btn, col_info = st.columns([1, 4])
        submitted = col_btn.form_submit_button("Send Message ➤", use_container_width=True)
        col_info.caption("Multilingual AI • Type in English, Spanish, French, German, Japanese, Arabic, etc.")

    if submitted and user_input.strip():
        _process_chat_query(user_input, context, profile, zones)

    # 5. Suggested Follow-Up Prompts
    _render_suggested_prompts(context, profile, zones)


def _render_chat_messages(history: list[dict]) -> None:
    """Render conversation history in styled bubbles, cleaning raw mock tags."""
    if not history:
        st.info("👋 Welcome! Ask me anything about turnstile gates, concourse food, accessible routes, or transit options.")
        return

    for msg in history[-25:]:
        content = msg.get("content", "")
        # Strip internal mock mode header tag if present for clean UI display
        clean_content = content.replace("[MOCK MODE — No API key configured]\n\n", "")

        if msg["role"] == "user":
            st.markdown(
                f'<div class="chat-user">🙋 <strong>You:</strong><br>{clean_content}</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="chat-assistant">🤖 <strong>StadiumMate AI:</strong><br>{clean_content}</div>',
                unsafe_allow_html=True,
            )


def _process_chat_query(
    user_query: str,
    context: dict,
    profile: dict,
    zones: dict,
) -> None:
    """Process query through context_engine and llm_service."""
    a11y_flags = check_accessibility_needs(profile, context, zones)
    lang_pref = st.session_state.get("language", "auto")
    response_lang = get_response_language(user_query, lang_pref if lang_pref != "auto" else "auto")

    prompt = build_prompt(
        user_query=user_query,
        context=context,
        profile=profile,
        zones=zones,
        accessibility_flags=a11y_flags,
    )

    with st.spinner("🤖 Reasoning over live stadium context..."):
        try:
            response = call_llm(prompt=prompt, language=response_lang)
            is_mock = "[MOCK MODE" in response
        except Exception as exc:
            logger.error("Chat query failed: %s", exc)
            response = "⚠️ I encountered an issue analyzing stadium telemetry. Please ask a venue volunteer for assistance."
            is_mock = True

    st.session_state.chat_history.append({"role": "user", "content": user_query})
    st.session_state.chat_history.append({"role": "assistant", "content": response, "is_mock": is_mock})

    lang_name = get_language_display_name(response_lang)
    if lang_name != "English":
        st.toast(f"Response localized to {lang_name}")

    st.rerun()


def _render_suggested_prompts(context: dict, profile: dict, zones: dict) -> None:
    """Render suggested follow-up prompts below the input form."""
    st.markdown("##### 💡 Suggested Questions")
    p1, p2, p3 = st.columns(3)

    seat_section = profile.get("seat_section", "Section C")

    with p1:
        if st.button(f"Shortest Gate for {seat_section}", use_container_width=True, key="sug_1"):
            st.session_state.pending_query = f"Which gate is shortest for {seat_section} right now?"
            st.rerun()

    with p2:
        if st.button("Water Refill & Quiet Rooms", use_container_width=True, key="sug_2"):
            st.session_state.pending_query = "Where are the free water refill stations and sensory quiet rooms located?"
            st.rerun()

    with p3:
        if st.button("Post-Match Transit Status", use_container_width=True, key="sug_3"):
            st.session_state.pending_query = "What is the post-match Metro Line A and rideshare drop-off status?"
            st.rerun()


if __name__ == "__main__":
    render_assistant_chat()
else:
    render_assistant_chat()
