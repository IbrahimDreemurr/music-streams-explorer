import pandas as pd
import streamlit as st

st.set_page_config(page_title="My Data Quest", layout="wide")

# 1. THE QUESTION
st.title("Do higher-energy songs get streamed more than calmer ones?")
st.caption("By Ibrahim Alyatama · Dataset: Music Tracks")

# 2. LOAD THE DATA
@st.cache_data
def load_data():
    return pd.read_csv("C:\Users\user\Desktop\Data Quest\music_tracks.csv")

df = load_data()
with st.expander("Peek at the raw data"):
    st.dataframe(df.head(20))
    st.write("Missing values:", df.isna().sum())

# 3. CLEAN IT
clean = df.copy()
# TODO: dropna / fillna / str.strip / to_datetime / drop_duplicates
st.header("What I cleaned")
st.write("TODO: what was messy and how you fixed it.")

# 4. CHARTS (at least 3)
st.header("What the data shows")
col1, col2 = st.columns(2)
with col1:
    st.subheader("Chart 1: TODO")
    # st.line_chart(clean, x="TODO", y="TODO")
with col2:
    st.subheader("Chart 2: TODO")
    # st.bar_chart(clean.groupby("TODO")["TODO"].mean())
st.subheader("Chart 3: TODO")
# st.scatter_chart(clean, x="TODO", y="TODO")

# 5. THE ANSWER
st.header("The answer")
st.success("TODO: answer your question in 1-2 sentences, with a number.")
