"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
import plotly.express as px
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
import os
import streamlit as st

# Print all .db files currently on the Streamlit server so you can see their exact paths
found_dbs = []
for root, dirs, files in os.walk("."):
    for f in files:
        if f.endswith(".db"):
            full_path = os.path.join(root, f)
            found_dbs.append(f"{full_path} ({os.path.getsize(full_path)} bytes)")

st.write("Found DBs on server:", found_dbs)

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

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
st.subheader("Reminder: Analyses will not match the graph when the variables are altered")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()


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
c4.metric(f"Highest Average {value}", df[value].mean().max())
c5.metric(f"Lowest {value}", df[value].min())

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.line_chart(df[category].value_counts())
left.write("There are more rows per quality around 5 and 6, with the other quality's having less rows. Quality 6 have the highest rows at around 681 rows, and quality 0 having the least at around 2")
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())
right.write(f"Every quality of an aeverage fixed_acidity, except quality 0, has an average of around {df[value].mean().max()}, with the highest being quality 7 of around 8.8")
left1, right1 = st.columns(2)
left1.subheader(f"Every row: {value}")
left1.scatter_chart(df[value].reset_index(drop=True))
left1.write("The graph above showcases the fixed_acidity of every row, which showcases the average fixed acidity (around 8.31).")
right1.subheader(f"Regression line for Graph of {value} against pH")

fig = px.scatter(
    df,
    x = "pH",
    y = "fixed_acidity",
    trendline = "ols",
    trendline_color_override="red"
)


right1.plotly_chart(fig, use_container_width = True)
right1.caption("The graph may take some time to load")
right1.write("The regression line is around -3.927 which is a moderate negative correlation between fixed acidity and pH. Since an increase in pH causes a decrease in acidity and an increase in basicity, showcasing a plausible graph")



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