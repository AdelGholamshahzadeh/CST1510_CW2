"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login
import os
import gdown


@st.cache_resource
def setup_databases():
    os.makedirs("DATA", exist_ok=True)
    
    # Remove any empty/blank .db files created earlier (under 20 KB)
    for f in os.listdir("DATA"):
        filepath = os.path.join("DATA", f)
        if f.endswith(".db") and os.path.getsize(filepath) <= 20000:
            os.remove(filepath)

    # Check if real .db files are in DATA/
    real_dbs = [f for f in os.listdir("DATA") if f.endswith(".db")]
    if not real_dbs:
        gdown.download_folder(
            url=st.secrets["db_url"],
            output="DATA",
            quiet=True,
            use_cookies=False
        )

setup_databases()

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
