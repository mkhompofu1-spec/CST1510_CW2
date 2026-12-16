"""Dashboard statistics and charts for the earthquake dataset."""

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()
st.title("Dashboard")

conn = connect_database()
try:
    df = get_all_records(conn)
finally:
    conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [column for column in df.select_dtypes("number").columns if column != "row_id"]
if not text_columns or not number_columns:
    st.warning("The dashboard needs at least one text column and one numeric column.")
    st.stop()

category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)
choices = sorted(df[category].dropna().unique().tolist(), key=str)
if not choices:
    st.warning(f"There are no usable values in {category}.")
    st.stop()
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if "mag" in df.columns:
    magnitudes = df["mag"].dropna()
    if not magnitudes.empty:
        mag_low, mag_high = float(magnitudes.min()), float(magnitudes.max())
        if mag_low < mag_high:
            minimum_mag = st.sidebar.slider("Minimum magnitude", mag_low, mag_high, mag_low)
            df = df[df["mag"] >= minimum_mag]

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

c1, c2, c3 = st.columns(3)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())
st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))
