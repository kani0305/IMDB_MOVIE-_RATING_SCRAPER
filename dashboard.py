import os
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ======================
# PAGE CONFIG
# ======================
st.set_page_config(page_title="IMDb Enhanced Dashboard", layout="wide")

# ======================
# LOAD CSV
# ======================
CSV_PATH = r"C:\Users\acer\Downloads\IMDb_Movie+Rating\imdb_top250.csv"

if not os.path.exists(CSV_PATH):
    st.error("❌ imdb_top250.csv file not found")
    st.stop()

df = pd.read_csv(CSV_PATH, engine="python", on_bad_lines="skip")

# Convert columns
df["IMDb_Rating"] = pd.to_numeric(df["IMDb_Rating"], errors="coerce")
df["Votes"] = pd.to_numeric(df["Votes"], errors="coerce")
df["Rank"] = pd.to_numeric(df["Rank"], errors="coerce")
df["Scrape_Date"] = pd.to_datetime(df["Scrape_Date"], errors="coerce")

# ======================
# DASHBOARD TITLE
# ======================
st.title("🎬 IMDb Top Movies Dashboard")
st.caption("Interactive Dashboard with Enhanced Features")

# ======================
# KPI METRICS
# ======================
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Movies", len(df))
col2.metric("Average Rating", round(df["IMDb_Rating"].mean(), 2))
col3.metric("Highest Rating", df["IMDb_Rating"].max())
col4.metric("Most Voted Movie", df.loc[df["Votes"].idxmax()]["Title"])

st.divider()

# ======================
# FILTERS
# ======================
st.sidebar.header("🔍 Filters")

# Rating filter
min_rating = st.sidebar.slider(
    "Minimum IMDb Rating",
    float(df["IMDb_Rating"].min()),
    float(df["IMDb_Rating"].max()),
    8.0
)

# Rank filter
rank_range = st.sidebar.slider(
    "Rank Range",
    int(df["Rank"].min()),
    int(df["Rank"].max()),
    (1, 250)
)

# Search filter
search_title = st.sidebar.text_input("Search Movie Title")

# Filter dataframe
filtered_df = df[
    (df["IMDb_Rating"] >= min_rating) &
    (df["Rank"].between(rank_range[0], rank_range[1]))
]

if search_title:
    filtered_df = filtered_df[
        filtered_df["Title"].str.contains(search_title, case=False)
    ]

# ======================
# MOVIE TABLE
# ======================
st.subheader("📋 Filtered Movie List")
st.dataframe(
    filtered_df[["Rank", "Title", "IMDb_Rating", "Votes", "Scrape_Date"]],
    use_container_width=True
)

# Download button
st.download_button(
    "📥 Download Filtered Data",
    filtered_df.to_csv(index=False),
    "filtered_movies.csv"
)

# ======================
# VISUALIZATIONS
# ======================
st.subheader("📊 Visual Analysis")

col1, col2 = st.columns(2)

with col1:
    st.write("### IMDb Rating Distribution")
    plt.figure()
    plt.hist(filtered_df["IMDb_Rating"], bins=10, color='skyblue', edgecolor='black')
    plt.xlabel("Rating")
    plt.ylabel("Number of Movies")
    st.pyplot(plt)

with col2:
    st.write("### Votes vs IMDb Rating")
    plt.figure()
    plt.scatter(filtered_df["Votes"], filtered_df["IMDb_Rating"], color='orange')
    plt.xlabel("Votes")
    plt.ylabel("IMDb Rating")
    st.pyplot(plt)

# Rank vs Rating Trend
st.subheader("📈 Rank vs IMDb Rating Trend")
trend_df = filtered_df.sort_values("Rank")
plt.figure()
plt.plot(trend_df["Rank"], trend_df["IMDb_Rating"], marker="o", color='green')
plt.xlabel("Rank")
plt.ylabel("IMDb Rating")
st.pyplot(plt)

# ======================
# CORRELATION
# ======================
st.subheader("🔗 Correlation Analysis")
corr = filtered_df["IMDb_Rating"].corr(filtered_df["Votes"])
st.metric("Rating–Votes Correlation", round(corr, 3))

# ======================
# HIDDEN GEM SCORE
# ======================
st.subheader("💎 Hidden Gems")
filtered_df["Gem_Score"] = filtered_df["IMDb_Rating"] / (filtered_df["Votes"]+1)  # +1 to avoid division by zero
gems = filtered_df.sort_values("Gem_Score", ascending=False).head(5)
for _, movie in gems.iterrows():
    st.markdown(f"### 🎥 {movie['Title']}")
    st.write(f"⭐ Rating: {movie['IMDb_Rating']}  |  👥 Votes: {movie['Votes']}")
    st.markdown(f"[🔗 IMDb Link]({movie['Movie_URL']})")
    st.divider()

# ======================
# RECOMMENDATION SYSTEM
# ======================
st.subheader("⭐ Recommendations")

option = st.radio("Choose type", ["Top Rated", "Most Popular", "Hidden Gems"])

if option == "Top Rated":
    recs = df.sort_values("IMDb_Rating", ascending=False).head(5)
elif option == "Most Popular":
    recs = df.sort_values("Votes", ascending=False).head(5)
else:  # Hidden Gems
    avg_votes = df["Votes"].mean()
    recs = df[(df["IMDb_Rating"] >= 8.5) & (df["Votes"] < avg_votes)]
    recs = recs.sort_values("IMDb_Rating", ascending=False).head(5)

for _, m in recs.iterrows():
    st.markdown(f"### 🎥 {m['Title']}")
    st.write(f"⭐ Rating: {m['IMDb_Rating']}")
    st.write(f"👥 Votes: {m['Votes']}")
    st.markdown(f"[🔗 IMDb Link]({m['Movie_URL']})")
    st.divider()


