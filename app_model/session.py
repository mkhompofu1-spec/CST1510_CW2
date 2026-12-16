"""Streamlit session helpers."""

import streamlit as st


def init_session():
    defaults = {"logged_in": False, "username": "", "role": ""}
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def log_in(username, role):
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role or "user"


def log_out():
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""
    st.session_state.pop("chat", None)
    st.session_state.pop("pending_recovery_code", None)


def require_login():
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop()
    st.sidebar.write(f"Logged in as **{st.session_state['username']}**")
    st.sidebar.page_link("main.py", label="Home")
    st.sidebar.page_link("pages/5_Account.py", label="My account")
