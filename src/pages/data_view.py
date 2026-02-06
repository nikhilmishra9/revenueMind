import streamlit as st

def render(df, api_key):
    st.subheader("Raw Data")
    st.dataframe(df.head(100))
