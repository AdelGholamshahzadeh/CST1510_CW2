
import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user
import re
import os
import sqlite3
import gdown
import streamlit as st

DB_PATH = "red_wine.db"  # Use the exact filename your code already expects

@st.cache_resource
def setup_database():
    # Only download if the file isn't already on the machine (keeps your local copy safe!)
    if not os.path.exists(DB_PATH):
        gdown.download(st.secrets["db_url"], DB_PATH, quiet=True)
    return DB_PATH

setup_database()

# Your existing code continues normally:
conn = sqlite3.connect(DB_PATH)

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

st.set_page_config(page_title="CST1510_CW2_M01156654", layout="wide")
init_session()

conn = connect_database()
create_user_table(conn)

st.title("Data Application")
st.write("CST1510: Course Work 2")

def pw_strength(password):
    strength_check = {
        "Password must be more than 8 characters": len(password) >= 8,
        "Password must contain 1 uppercase character": bool(re.search(r"[A-Z]", password)),
        "Password must contain 1 lowercase character": bool(re.search(r"[a-z]", password)),
        "Password must contain a number": bool(re.search(r"\d", password)),
        "Password must contain a special character, like (!@#$%^&*())": bool(re.search(r"[!@#$%^&*(),.?\":{}|<]", password))
    }
    return strength_check

if st.session_state["logged_in"]:
    st.success(f"You have logged in with the following username: {st.session_state['username']}.")
    st.write("Use the menu on the left to explore further.")
    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        with st.form("login_form"):
            
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            pw_strength(password)
            submitted = st.form_submit_button("Log in")
        
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])          # the username and role stored in the database
                st.rerun()
            else:
                st.error(message)

    with register_tab:
        with st.form("register_form"):
            st.warning("Password must be more than 8 characters,  \n contain 1 uppercase character,  \n 1 lowercase character,  \n a number,  \n and a special character, like (!@#$%^&*())")
        
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")
        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                if registered:
                    results = pw_strength(new_password)
                    
                            # Gather the names of every rule that evaluated to False
                    missing_rules = [rule for rule, passed in results.items() if not passed]
                
                    if missing_rules:
                        for rule in missing_rules:
                            st.error(rule)
                            
                    else:
                        ok, message = register_user(conn, new_name, new_password)
                        if ok:
                            st.success(message)
                            st.success("Account created!")
                        else:
                            st.error(message)
                        
                                
                
            

conn.close()
