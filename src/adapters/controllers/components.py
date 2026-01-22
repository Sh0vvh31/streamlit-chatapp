# components.py
"""Re‑usable UI components to keep app.py tidy."""

import streamlit as st
from typing import List, Dict

def render_chat_history(history: List[Dict[str, str]]) -> None:
    """
    Display the chat conversation in a simple vertical stack.

    Each message dict should have keys:
      - "role"  : "user" | "assistant"
      - "content": string
    """
    for msg in history:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        if role == "assistant":
            st.markdown(f"**Assistant:** {content}")
        else:
            st.markdown(f"**You:** {content}")

def chat_input(label: str = "Your message") -> str | None:
    """
    A single-line text input + send button that returns the typed text
    when the button is pressed (or None otherwise).
    """
    with st.form(key="chat_form", clear_on_submit=True):
        user_input = st.text_input(label, key="chat_input")
        submitted = st.form_submit_button("Send")
    if submitted and user_input.strip():
        return user_input.strip()
    return None
