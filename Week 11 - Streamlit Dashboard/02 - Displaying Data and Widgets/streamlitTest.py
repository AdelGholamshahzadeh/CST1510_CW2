# your code here
import streamlit as st
import pandas as pd

dict_3 = {"A" : ["a", "b", "c", "d", "e", "f"], "Value" : [1,2,3,4,5,6]}

df = pd.DataFrame(dict_3)

threshold = st.slider(
    label = "Slider",
    min_value=int(df['Value'].min()),
    max_value=int(df['Value'].max()),
    value=1  # Default starting value
)

# Filter the DataFrame and display it
filtered_df = df[df['Value'] > threshold]   #filtered dataframe showing only the values that are above the threshold

selected_val = st.selectbox("Select a value", df["Value"])  #selecting a value out of the list


filtered_df = df[(df["Value"] < selected_val) & (df["Value"] > threshold)] #only showing those values that meet both conditions
st.dataframe(filtered_df)
st.metric("Matching rows", len(filtered_df))    #looking at the metric length



"""
only_flagged = st.checkbox("Show flagged only")
st.dataframe(df[df["Value"] > 4] if only_flagged else df)
"""