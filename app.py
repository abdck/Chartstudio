import streamlit as st
import pandas as pd
import requests
import plotly.express as px

st.set_page_config(layout="wide")
st.title("Stock Scanner Dashboard")

# Sidebar
mode = st.sidebar.selectbox("Mode", ["eod", "open", "premarket"])
min_score = st.sidebar.slider("Min Score", 0, 100, 60)
max_results = st.sidebar.number_input("Max Results", 1, 100, 50)

if st.button("Run Scan"):
    with st.spinner("Scanning..."):
        try:
            response = requests.get(f'http://localhost:8000/scan?mode={mode}&min_score={min_score}&max_results={max_results}')
            if response.status_code == 200:
                data = response.json()['data']
                df = pd.DataFrame(data)
                st.dataframe(df)
            else:
                st.error("Error connecting to backend API. Ensure it is running.")
        except Exception as e:
            st.error(f"Error: {e}")
