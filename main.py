"""Home page for registration, login and account recovery."""

import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import (
    generate_recovery_code,
    get_user,
    login_user,
    register_user,
    reset_password_with_recovery,
)

st.set_page_config(page_title="CST1510 Data App", layout="wide")
init_session()

conn = connect_database()
create_user_table(conn)
st.title("CST1510 Data App")

if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left to open **Data**, **Dashboard**, **Manage**, **Ask AI** or **My account**.")
    st.page_link("pages/1_Data.py", label="Open Data", icon="📊")
    st.page_link("pages/5_Account.py", label="Edit my account", icon="👤")
    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    login_tab, register_tab, forgot_tab = st.tabs(["Log in", "Register", "Forgot password?"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])
                conn.close()
                st.switch_page("pages/1_Data.py")
            else:
                st.error(message)

    with register_tab:
        st.caption("Usernames: 4-20 letters, numbers or underscores. Passwords need uppercase, lowercase, a number and a special character.")
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")
        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                recovery_code = generate_recovery_code()
                ok, message = register_user(conn, new_name, new_password, recovery_code)
                if ok:
                    st.session_state["pending_recovery_code"] = recovery_code
                    user = get_user(conn, new_name.strip())
                    log_in(user[1], user[3])
                    conn.close()
                    st.switch_page("pages/1_Data.py")
                else:
                    st.error(message)

    with forgot_tab:
        st.warning("You need the one-time recovery code that was shown when you created your account. After 3 incorrect recovery-code attempts, recovery is locked for 30 minutes.")
        with st.form("forgot_password_form"):
            recovery_username = st.text_input("Username", key="recovery_username")
            recovery_code = st.text_input("Recovery code", type="password")
            new_recovery_password = st.text_input("New password", type="password")
            confirm_recovery_password = st.text_input("Confirm new password", type="password")
            reset_submitted = st.form_submit_button("Reset password")
        if reset_submitted:
            if new_recovery_password != confirm_recovery_password:
                st.error("The new passwords do not match.")
            else:
                ok, message, new_code = reset_password_with_recovery(
                    conn, recovery_username, recovery_code, new_recovery_password
                )
                if ok:
                    st.success(message)
                    st.info("Your new recovery code is displayed below. Save it somewhere safe; it will not be shown again.")
                    st.code(new_code)
                else:
                    st.error(message)

conn.close()
