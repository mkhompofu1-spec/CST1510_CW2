"""Allow the signed-in user to update their own account details."""

import streamlit as st

from app_model.db import connect_database
from app_model.session import require_login
from app_model.users import create_recovery_code_for_user, update_account

st.set_page_config(page_title="My account", layout="wide")
require_login()

st.title("My account")
st.write("Change your username or password. Your current password is required to save changes.")
current_username = st.session_state["username"]

with st.form("edit_account_form"):
    st.text_input("Current username", value=current_username, disabled=True)
    new_username = st.text_input("New username", value=current_username)
    current_password = st.text_input("Current password", type="password")
    change_password = st.checkbox("I also want to change my password")
    new_password = ""
    confirm_password = ""
    if change_password:
        new_password = st.text_input("New password", type="password")
        confirm_password = st.text_input("Confirm new password", type="password")
    submitted = st.form_submit_button("Save account changes")

if submitted:
    if change_password and new_password != confirm_password:
        st.error("The new passwords do not match.")
    else:
        conn = connect_database()
        ok, result = update_account(
            conn,
            current_username,
            current_password,
            new_username=new_username,
            new_password=new_password if change_password else None,
        )
        conn.close()
        if ok:
            st.session_state["username"] = result
            st.success("Your account has been updated.")
            st.rerun()
        else:
            st.error(result)

st.info("Forgotten your password? Use the recovery option on the Home page and your saved recovery code.")


st.divider()
st.subheader("Account recovery code")
st.write("Your recovery code lets you reset your password if you forget it. Renewing it invalidates your previous code.")
with st.form("renew_recovery_code_form"):
    recovery_current_password = st.text_input("Current password to renew recovery code", type="password")
    renew_submitted = st.form_submit_button("Generate a new recovery code")
if renew_submitted:
    conn = connect_database()
    ok, message, code = create_recovery_code_for_user(
        conn, st.session_state["username"], recovery_current_password
    )
    conn.close()
    if ok:
        st.success(message)
        st.code(code)
    else:
        st.error(message)
