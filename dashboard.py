from youtube_client import get_video_comments
import streamlit as st
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="YouTube Analytics Dashboard",
                   page_icon="📊", layout="wide")

st.title("📊 YouTube Video Analytics")
st.markdown("Live stats pulled from the YouTube Data API")

df = pd.read_csv("youtube_data.csv")

st.subheader("Comment Word Cloud")
selected_video = st.selectbox("Choose a video", df["title"])
selected_id = df[df["title"] == selected_video]["video_id"].values[0]

comments = get_video_comments(selected_id)
text = " ".join(comments)

if text.strip():
    wordcloud = WordCloud(width=700, height=350,
                          background_color="white", colormap="viridis").generate(text)

    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.imshow(wordcloud, interpolation="bilinear")
    ax.axis("off")
    st.pyplot(fig)
else:
    st.warning("No comments available for this video.")

col1, col2, col3 = st.columns(3)
col1.metric("Total Videos", len(df))
col2.metric("Total Views", f"{df['views'].sum():,}")
col3.metric("Total Likes", f"{df['likes'].sum():,}")

df["short_title"] = df["title"].str.slice(0, 25) + "..."

st.subheader("Views by Video")
fig_views = px.bar(
    df.sort_values("views", ascending=True),
    x="short_title",
    y="views",
    color="title",
    title="Views Comparison",
    height=500,
    hover_data={"title": True, "short_title": False},
)
fig_views.update_layout(
    xaxis_tickangle=0,
    title_font_size=22,
    title_x=0.5,
    showlegend=False,
)

st.plotly_chart(fig_views, width="stretch")

st.subheader("Engagement Rate by Video")
fig_engagement = px.bar(
    df.sort_values("engagement_rate", ascending=True),
    x="short_title",
    y="engagement_rate",
    color="engagement_rate",
    color_continuous_scale="Viridis",
    title="Engagement Rate by Video (Likes + Comments relative to Views)",
    height=500,
    hover_data={"title": True, "short_title": False},
)
fig_engagement.update_layout(xaxis_tickangle=0,
                             title_font_size=22,
                             title_x=0.5,
                             showlegend=False,
                             )
st.plotly_chart(fig_engagement, width="stretch")

top_video = df.loc[df["engagement_rate"].idxmax()]
st.info(
    f"📊 **{top_video['title']}** has the highest engagement rate ({top_video['engagement_rate']}%) — "
    f"meaning a large share of its viewers actively liked or commented, relative to its view count. "
    f"This doesn't necessarily mean other videos are less loved — a video can have massive reach (like Baby Shark's "
    f"17B+ views) while still showing a lower engagement rate, especially if comments are disabled."
)

st.subheader("Raw Data")
st.dataframe(df)

st.subheader("Audience Sentiment by Video")

fig_sentiment = px.bar(
    df.sort_values("positive_pct", ascending=False),
    x="short_title",
    y=["positive_pct", "neutral_pct", "negative_pct"],
    title="Comment Sentiment Breakdown (%)",
    height=500,
    color_discrete_map={
        "positive_pct": "#2ECC71",
        "neutral_pct": "#95A5A6",
        "negative_pct": "#E74C3C",
    },
    hover_data={"title": True},
)
fig_sentiment.update_layout(
    xaxis_tickangle=0,
    title_font_size=22,
    title_x=0.5,
    legend_title_text="Sentiment",
    yaxis_title="Percentage of Comments",
)
st.plotly_chart(fig_sentiment, width="stretch")

most_positive = df.loc[df["positive_pct"].idxmax()]
most_negative = df.loc[df["negative_pct"].idxmax()]

col1, col2 = st.columns(2)
col1.success(
    f"😊 Most Positive: **{most_positive['title']}** ({most_positive['positive_pct']}% positive)")
col2.error(
    f"😠 Most Negative: **{most_negative['title']}** ({most_negative['negative_pct']}% negative)")

st.subheader("Overall Sentiment Across All Videos")

avg_positive = df["positive_pct"].mean()
avg_neutral = df["neutral_pct"].mean()
avg_negative = df["negative_pct"].mean()

pie_df = pd.DataFrame({
    "Sentiment": ["Positive", "Neutral", "Negative"],
    "Percentage": [avg_positive, avg_neutral, avg_negative],
})

fig_pie = px.pie(
    pie_df,
    names="Sentiment",
    values="Percentage",
    title="Average Sentiment Distribution",
    height=450,
    color="Sentiment",
    color_discrete_map={
        "Positive": "#2ECC71",
        "Neutral": "#95A5A6",
        "Negative": "#E74C3C",
    },
)
fig_pie.update_layout(title_font_size=22, title_x=0.5)
fig_pie.update_traces(textinfo="percent+label")
st.plotly_chart(fig_pie, width="stretch")
