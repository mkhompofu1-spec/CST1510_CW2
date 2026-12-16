"""
pages/3_Manage.py - add, edit and delete rows.
"""

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import require_login


st.set_page_config(page_title="Manage", layout="wide")
require_login()

st.title("Manage the data")
conn = connect_database()

df = get_all_records(conn)
columns = get_columns(conn)
if not columns:
    st.info("The records table has not been created. Run `python load_data.py` first.")
    conn.close()
    st.stop()
if df.empty:
    st.info("There are currently no records. You can add the first record below.")
is_number = {column: pd.api.types.is_numeric_dtype(df[column]) for column in columns}

add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])

with add_tab:
    with st.form("add_form"):
        values = {}
        for column in columns:
            if is_number[column]:
                values[column] = st.number_input(column, value=0.0)
            else:
                values[column] = st.text_input(column)
        if st.form_submit_button("Add row"):
            try:
                add_record(conn, values)
                st.success("Row added.")
            except ValueError as error:
                st.error(str(error))

with edit_tab:
    if df.empty:
        st.info("Add a record before editing one.")
    else:
        row_id = st.number_input("row_id (shown on the Data page)", min_value=1, step=1, key="edit_id")
        column = st.selectbox("Column to change", columns, key="edit_col")
        if is_number[column]:
            new_value = st.number_input("New value", value=0.0, key="edit_number")
        else:
            new_value = st.text_input("New value", key="edit_text")
        if st.button("Save change"):
            if update_record(conn, int(row_id), column, new_value):
                st.success("Updated.")
            else:
                st.error("No row has that id.")
with delete_tab:
    if df.empty:
        st.info("There are no records to delete.")
    else:
        delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")
        sure = st.checkbox("Yes, delete it for good")
        if st.button("Delete row", disabled=not sure):
            if delete_record(conn, int(delete_id)):
                st.success("Deleted.")
            else:
                st.error("No row has that id.")

    conn.close()