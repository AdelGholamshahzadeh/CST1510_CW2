"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login
import gdown
import os
DB_PATH = "red_wine.db"  # Use the exact filename your code already expects

@st.cache_resource
def setup_database():
    # Only download if the file isn't already on the machine (keeps your local copy safe!)
    if not os.path.exists(DB_PATH):
        gdown.download(st.secrets["db_url"], DB_PATH, quiet=True)
    return DB_PATH

setup_database()

st.markdown(
    """
    <style>
    /* Force main page background */
    .stApp, [data-testid="stAppViewContainer"] {
        background-color: #361138 !important;
    }

    /* Force top header bar to match or become transparent */
    [data-testid="stHeader"] {
        background-color: rgba(0, 0, 0, 0) !important;
    }

    /* Force sidebar background */
    [data-testid="stSidebar"] {
        background-color: #0c4d82 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

# sort
sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

low, high = float(df["fixed_acidity"].min()), float(df["fixed_acidity"].max())
chosen = st.slider("fixed_acidity range", low, high, (low, high))
df = df[df["fixed_acidity"].between(*chosen)]

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True)
conn.close()
