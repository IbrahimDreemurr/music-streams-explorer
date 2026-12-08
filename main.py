import io
from contextlib import redirect_stdout
from pathlib import Path

import pandas as pd # type: ignore
import streamlit as st # type: ignore

st.set_page_config(page_title="My Data Quest", layout="wide")

# 1. THE QUESTION
st.title("Do higher-energy songs get streamed more than calmer ones?")
st.caption("By Ibrahim Alyatama · Dataset: Music Tracks")

# 2. LOAD THE DATA
@st.cache_data
def load_data():
    csv_path = Path(__file__).resolve().parent / "music_tracks.csv"
    return pd.read_csv(csv_path)

df = load_data()
with st.expander("Peek at the raw data"):
    st.dataframe(df.head(20))
    st.write("Missing values:", df.isna().sum())
    info = io.StringIO()
    with redirect_stdout(info):
        df.info()
    st.text(info.getvalue())

# 3. CLEAN IT
clean = df.copy()
# Remove rows without the fields needed to identify a track.
clean = clean.dropna(subset=["track_id", "title", "artist"])

# Remove values outside the valid ranges for these music fields.
current_year = pd.Timestamp.now().year
valid_values = (
    (clean["release_year"].isna() | clean["release_year"].between(1900, current_year))
    & (clean["duration_sec"].isna() | clean["duration_sec"].between(30, 900))
    & (clean["bpm"].isna() | clean["bpm"].between(30, 300))
    & clean["danceability"].between(0, 1)
    & clean["energy"].between(0, 1)
    & clean["acousticness"].between(0, 1)
    & (clean["streams_millions"].isna() | clean["streams_millions"].ge(0))
)
clean = clean[valid_values].copy()

# Trim whitespace from text fields, standardize genre capitalization, and fill gaps.
text_columns = clean.select_dtypes(include=["object", "string"]).columns
clean[text_columns] = clean[text_columns].apply(lambda column: column.str.strip())
clean["genre"] = clean["genre"].str.title()
for column in clean.select_dtypes(include="number").columns:
    clean[column] = clean[column].fillna(clean[column].median())
clean[text_columns] = clean[text_columns].fillna("Unknown")

# Keep the year as a number for analysis and also parse it into a date.
clean["release_date"] = pd.to_datetime(
    clean["release_year"].astype("Int64").astype("string"),
    format="%Y",
    errors="coerce",
)
clean = clean.dropna(subset=["release_date"]).drop_duplicates()
st.header("What I cleaned")
st.write(
    "I removed tracks missing an ID, title, or artist, and I removed extra spaces from text and "
    "I filled in any missing values into their respective columns and filled in any missing text with 'Unknown'"
    "I converted release years to dates and removed duplicate rows."
)

# 4. CHARTS (at least 3)
st.header("What the data shows")
col1, col2 = st.columns(2)
with col1:
    st.subheader("Energy vs. streams")
    st.scatter_chart(clean, x="energy", y="streams_millions")
with col2:
    st.subheader("Average streams by genre")
    genre_streams = clean.groupby("genre")["streams_millions"].mean().sort_values(ascending=False)
    st.bar_chart(genre_streams)

st.subheader("Average streams across energy levels")
energy_levels = pd.cut(clean["energy"], bins=5, include_lowest=True)
energy_streams = clean.groupby(energy_levels, observed=False)["streams_millions"].mean()
energy_streams.index = energy_streams.index.astype(str)
st.line_chart(energy_streams)

st.subheader("Area chart: average streams by release year")
yearly_streams = clean.groupby("release_year")["streams_millions"].mean().sort_index()
st.area_chart(yearly_streams)

# 5. THE ANSWER
st.header("The answer")
st.success("it does not show that energy level causes more streams.")
