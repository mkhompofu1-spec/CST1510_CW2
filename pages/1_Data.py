"""
pages/1_Data.py - look at the data, search it, filter it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login


st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
if st.session_state.get("pending_recovery_code"):
    st.warning("Save this one-time account recovery code. It will only be displayed once.")
    st.code(st.session_state.pop("pending_recovery_code"))
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:
    conn.close()
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

if df.empty:
    st.info("There are no records to display yet. Add records from the Manage page or run `python load_data.py`.")
    conn.close()
    st.stop()

left, right = st.columns([1, 2])
columns = get_columns(conn)
if not columns:
    st.info("The records table has no columns. Run `python load_data.py` first.")
    conn.close()
    st.stop()
search_column = left.selectbox("Search in column", columns)
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)
    if df.empty:
        st.warning("No records found. Try a different search.")
        conn.close()
        st.stop()

number_columns = list(df.select_dtypes("number").columns)
number_columns = [column for column in number_columns if column != "row_id"]
if number_columns:
    range_column = st.selectbox("Filter by number column", number_columns)
    valid_values = df[range_column].dropna()
    if not valid_values.empty:
        low, high = float(valid_values.min()), float(valid_values.max())
        if low < high:
            chosen = st.slider(
                f"{range_column} range", min_value=low, max_value=high, value=(low, high)
            )
            df = df[df[range_column].between(*chosen)]

if df.empty:
    st.warning("No records match the selected filters.")
    conn.close()
    st.stop()

sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True)
conn.close()
