#allowing the file to look at CST1510_CW2
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


#importing packages and modules
import sqlite3
import streamlit as st
import pandas as pd
from io import StringIO
from app_model.db import connect_database
from app_model.records import RecordManager, count_records, load_csv
from app_model.schema import create_user_table
from app_model.users import migrate_users_file
from app_model.session import require_login
from pathlib import Path
import sys
import streamlit as st

import plotly.express as px
import gdown
import os


REQUIRED_DBS = [
    "red_wine.db",
    "cybersecurity_incidents.db",
    "cybersecurity_incidents.db",
]

@st.cache_resource
def setup_databases():
    os.makedirs("DATA", exist_ok=True)
    
    needs_download = False
    for db_name in REQUIRED_DBS:
        filepath = os.path.join("DATA", db_name)
        # If the file is missing OR is an empty 16KB shell, delete it and flag for download
        if not os.path.exists(filepath) or os.path.getsize(filepath) <= 20000:
            if os.path.exists(filepath):
                os.remove(filepath)
            needs_download = True

    if needs_download:
        gdown.download_folder(
            url=st.secrets["db_url"],
            output="DATA",
            quiet=True,
            use_cookies=False
        )

setup_databases()




#creating a database
#DB_FILE = Path(__file__).parent / "DATA" / "cybersecurity_incidents.db"
#TABLE_NAME = "cybersecurity_incidents"


#def save_to_database(df, db_path, table_name):
#    """Save the DataFrame into a SQLite database table."""
#    db_path.parent.mkdir(exist_ok=True)
#    with sqlite3.connect(db_path) as conn:
#        df.to_sql(table_name, conn, if_exists="replace", index=False)
#    print(f"Saved {len(df)} rows to table '{table_name}' in {db_path}")


#if __name__ == "__main__":
#    table = pd.read_csv(r"C:\Users\shahi\OneDrive\Documents\CST1510_CW2\DATA\cybersecurity_incidents.csv")
#    if table is not None:
#        save_to_database(table, DB_FILE, TABLE_NAME)


#loading the database

DATA_FOLDER = Path(__file__).resolve().parents[1] / "DATA"

DB_PATH = Path(__file__).parent.parent / "DATA" / "cybersecurity_incidents.db"

def connect_database(path=DB_PATH):
    """Open the database file (it is created if it does not exist) and return the connection."""
    path.parent.mkdir(exist_ok=True)
    return sqlite3.connect(path)

if __name__ == "__main__":
    conn = connect_database()
    create_user_table(conn)

    csv_file = DATA_FOLDER / "cybersecurity_incidents.csv"
    if csv_file.exists():
        load_csv(conn, csv_file)
        print(f"Loaded {count_records(conn)} rows into the records table.")
    else:
        print("DATA/cybersecurity_incidents.csv not found - run fetch_data.py first.")

    moved = migrate_users_file(conn, DATA_FOLDER / "users.txt")
    print(f"Moved {moved} user(s) from users.txt into the users table.")
    conn.close()

#-------

if "bg_color" not in st.session_state:
    st.session_state["bg_color"] = "place_holder"
st.session_state.bg_color = st.color_picker("Pick a color below for the background")

st.markdown(
    """
    <style>
    /* Force main page background */
    .stApp, [data-testid="stAppViewContainer"] {
        background-color: bg_color !important;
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
    """.replace("bg_color", st.session_state.bg_color),
    unsafe_allow_html=True,
)

st.set_page_config(page_title="Cyber Security Data", layout="wide")
require_login()

st.title("Cyber Security Data")
conn = connect_database()
manager = RecordManager(conn)

try:
    df = manager.get_all()
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", manager.columns())
search_text = right.text_input("Contains")
if search_text:
    df = manager.search(search_column, search_text)

# sort
sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

low, high = float(df["estimated_loss_usd"].min()), float(df["estimated_loss_usd"].max())
chosen = st.slider("estimated_loss_usd range", low, high, (low, high))
df = df[df["estimated_loss_usd"].between(*chosen)]

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True)
conn.close()

#-------

st.set_page_config(page_title="Cyber Security Dashboard", layout="wide")
require_login()
conn = connect_database()
manager = RecordManager(conn)
df = manager.get_all()
conn.close()
st.title("Cyber Security Dashboard")
st.subheader("Change the sidebars on the left to create new graphs and charts")
conn = connect_database()
df = manager.get_all()
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what to look at
# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

# Fallback for all-numeric datasets (e.g., wine quality ratings)
group_columns = text_columns if text_columns else [
    c for c in number_columns if df[c].nunique() <= 15
]

category = st.sidebar.selectbox("Group by", group_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)

choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())
c4.metric(f"Highest Average {value}", df.groupby(category)[value].mean().max())
c5.metric(f"Lowest {value}", df[value].min())

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.line_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())
left1, right1 = st.columns(2)
left1.subheader(f"Every row: {value}")
left1.scatter_chart(df[value].reset_index(drop=True))
right1.subheader("Estimated loss over time")

df["timestamp"] = pd.to_datetime(df["timestamp"])
fig = px.scatter(
    df,
    x = "timestamp",
    y = "estimated_loss_usd",
    trendline = "ols",
    trendline_color_override="red"
)


right1.plotly_chart(fig, use_container_width = True)
right1.caption("The graph may take some time to load")



#-----------



st.set_page_config(page_title="Cyber Security - Manage", layout="wide")
require_login()

st.title("Cyber Security - Manage the data")
conn = connect_database()
manager = RecordManager(conn)
df = manager.get_all()
conn.close()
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

def reset_widget():
    st.session_state.user_input = ""

if "user_input" not in st.session_state:
    st.session_state.user_input = ""

the_left, the_middle, the_right = st.columns(3)
the_middle.divider()
the_middle.text_area("Write Feedback!", placeholder="Write your feedback here...", key="user_input")
the_middle.button("Submit Feedback", on_click=reset_widget)
the_middle.write("   Give Feedback!")
the_middle.feedback("stars")
the_middle.pills("Rating!", ["Very Helpful!", "Okay", "Not Helpful."])