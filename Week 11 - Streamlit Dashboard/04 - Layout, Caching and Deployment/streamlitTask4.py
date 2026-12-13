
import time                                         #importing libraries
import streamlit as st
import pandas as pd
import bcrypt

@st.cache_data                                      #saves a cached version of code and then reloads that cache when reloading

def load_slowly(x):                                 #simluating loading something that takes a while to load
    time.sleep(5)
    return pd.DataFrame({"x": range (x)})

df = load_slowly(12)
st.write("It worked! Refresh to check if it takes the same amount of time")



st.set_page_config(page_title="Challenge Task 4 ")  #a title

left, right = st.columns(2)     #creating two columns and giving them to each value
left.metric("Left metric", 1)   #creating metrics for both the left and right
right.metric("Right metric", 2)

st.sidebar.selectbox("A Sidebar", ["Option 1", "Option 2", "Option 2"])      #example side bar