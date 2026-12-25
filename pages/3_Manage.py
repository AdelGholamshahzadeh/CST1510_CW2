"""
pages/3_Manage.py - Week 11: add, edit and delete rows.
"""

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record, RecordManager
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

st.set_page_config(page_title="Manage", layout="wide")
require_login()

st.title("Manage the data")
conn = connect_database()
manager = RecordManager(conn)

df = manager.get_all()
if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

columns = manager.columns()
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}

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
            manager.add(values)
            st.success("Row added.")

with edit_tab:
    row_id = st.number_input("row_id (shown on the Data page)", min_value=1, step=1, key="edit_id")
    column = st.selectbox("Column to change", columns, key="edit_col")
    if is_number[column]:
        new_value = st.number_input("New value", value=0.0, key="edit_number")
    else:
        new_value = st.text_input("New value", key="edit_text")
    if st.button("Save change"):
        if manager.update(int(row_id), column, new_value):
            st.success("Updated.")
        else:
            st.error("No row has that id.")

with delete_tab:
    delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")
    sure = st.checkbox("Yes, delete it for good")
    if st.button("Delete row", disabled=not sure):
        if manager.delete(int(delete_id)):
            st.success("Deleted.")
        else:
            st.error("No row has that id.")

conn.close()
