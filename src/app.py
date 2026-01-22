# app.py
"""Main Streamlit entry point."""

import streamlit as st
from typing import Dict, List, Optional

from adapters.controllers.api_client import send_message, debug_buffer
from adapters.controllers.components import render_chat_history, chat_input

# ----------------------------------------------------
# Page config & header
# ----------------------------------------------------
st.set_page_config(page_title="LLM Chat app", page_icon="🧠", layout="wide")
st.title("🧠 LLM Chat app")
st.caption(
    "Type a message, hit **Enter** (or press the button), and see the reply. "
    "Switch users or models from the sidebar."
)

# ----------------------------------------------------
# Session‑state helpers
# ----------------------------------------------------
if "users_data" not in st.session_state:
    # { username : { "history": [...], "conversation_id": Optional[str] } }
    st.session_state.users_data: dict[str, dict[str, List[Dict[str, str]]]] = {}

if "current_user" not in st.session_state:
    st.session_state.current_user: str | None = None

if "selected_model" not in st.session_state:
    st.session_state.selected_model = "gpt-oss:20b"

if "history" not in st.session_state:
    st.session_state.history: List[Dict[str, str]] = []

# ----------------------------------------------------
# Sidebar – login & model selector
# ----------------------------------------------------
st.sidebar.title("⚙️ Settings")

# ---- login ---------------------------------------------------------
login_username = st.sidebar.text_input(
    label="Username",
    placeholder="Enter your name",
    key="login_input",
)
if st.sidebar.button("Login", key="login_btn"):
    # remember the user
    st.session_state.current_user = login_username.strip()
    # create a new entry if this user hasn’t chatted yet
    if st.session_state.current_user not in st.session_state:
        st.session_state.users_data[st.session_state.current_user] = {
            "history": [],
            "conversation_id": None,
        }

    # load that user’s data into the main session
    st.session_state.history = st.session_state.users_data[
        st.session_state.current_user
    ]["history"]
    st.session_state.conversation_id = st.session_state.users_data[
        st.session_state.current_user
    ]["conversation_id"]

# ---- user switch ----------------------------------------------------
st.sidebar.header("🧑‍🤝‍🧑 Users")
for user in sorted(st.session_state.users_data.keys()):
    # a button per user – each button has a unique key
    if st.sidebar.button(user, key=f"user_btn_{user}"):
        # switch the active user
        st.session_state.current_user = user
        st.session_state.history = st.session_state.users_data[user]["history"]
        st.session_state.conversation_id = st.session_state.users_data[user][
            "conversation_id"
        ]

# ---- model selector ------------------------------------------------
st.sidebar.header("Model")
st.session_state.selected_model = st.sidebar.selectbox(
    label="Choose a model",
    options=["gpt-oss:20b", "gemma3:12b"],
    index=0,
)

# ---------- Sidebar – debug toggle ----------
if st.sidebar.checkbox("Show debug info", key="debug_toggle"):
    st.sidebar.subheader("Debug log")
    for line in debug_buffer:
        st.sidebar.write(line)

if st.sidebar.button("Print debug to console", key="debug_print_btn"):
    for line in debug_buffer:
        print(line)
        
# ----------------------------------------------------
# Main chat loop
# ----------------------------------------------------
if not st.session_state.current_user:
    st.info('please login first')
else:
    user_msg = chat_input()  # returns None if the user hasn’t typed anything yet

    # ---------- Reset button ----------
    if st.button("🧹 Reset conversation", key="reset_btn"):
        # clear current user data
        st.session_state.history = []
        st.session_state.conversation_id = None
        st.session_state.users_data[st.session_state.current_user] = {
            "history": [],
            "conversation_id": None,
        }
        st.experimental_rerun()


    if user_msg:
        # *** Show a spinner while waiting for the LLM ***
        with st.spinner("LLM is thinking…"):
            reply = send_message(
                user_msg,
                model=st.session_state.selected_model,
                conversation_id=st.session_state.conversation_id,
            )

        # Store both sides in the *current* user’s data
        st.session_state.history.append({"role": "user", "content": user_msg})
        st.session_state.history.append(
            {"role": "assistant", "content": reply["response"]}
        )
        # keep the conversation ID for next turn
        st.session_state.conversation_id = reply.get("conversation_id")

        # Persist back into the global dict
        st.session_state.users_data[st.session_state.current_user] = {
            "history": st.session_state.history,
            "conversation_id": st.session_state.conversation_id,
        }

        # Rerun so the sidebar buttons keep working correctly
        st.experimental_rerun()

    # ----------------------------------------------------
    # Render the chat
    # ----------------------------------------------------
    render_chat_history(st.session_state.history)
