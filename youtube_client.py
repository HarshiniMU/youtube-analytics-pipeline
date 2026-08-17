import os
import html
from dotenv import load_dotenv
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import requests

load_dotenv()

API_KEY = os.getenv("YOUTUBE_API_KEY")
BASE_URL = "https://www.googleapis.com/youtube/v3/videos"
analyzer = SentimentIntensityAnalyzer()


def get_video_data(video_id):
    params = {
        "part": "snippet,statistics",
        "id": video_id,
        "key": API_KEY,
    }

    response = requests.get(BASE_URL, params=params)
    data = response.json()

    video_info = data["items"][0]

    title = video_info["snippet"]["title"]
    channel = video_info["snippet"]["channelTitle"]
    published = video_info["snippet"]["publishedAt"]

    views = video_info["statistics"]["viewCount"]
    likes = video_info["statistics"].get("likeCount", 0)
    comments = video_info["statistics"].get("commentCount", 0)

    views_int = int(views)
    likes_int = int(likes)
    comments_int = int(comments)

    if views_int > 0:
        engagement_rate = round(
            (likes_int + comments_int) / views_int * 100, 3)
    else:
        engagement_rate = 0

    clean_row = {
        "video_id": video_id,
        "title": title,
        "channel": channel,
        "published": published,
        "views": views_int,
        "likes": likes_int,
        "comments": comments_int,
        "engagement_rate": engagement_rate,
    }

    return clean_row


SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"


def search_video_id(query):
    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": 1,
        "key": API_KEY,
    }

    response = requests.get(SEARCH_URL, params=params)
    data = response.json()

    if not data.get("items"):
        return None

    video_id = data["items"][0]["id"]["videoId"]
    return video_id


COMMENTS_URL = "https://www.googleapis.com/youtube/v3/commentThreads"


def get_video_comments(video_id, max_results=50):
    params = {
        "part": "snippet",
        "videoId": video_id,
        "maxResults": max_results,
        "order": "relevance",
        "key": API_KEY,
    }

    response = requests.get(COMMENTS_URL, params=params)
    data = response.json()

    if "items" not in data:
        return []

    comments = []
    for item in data["items"]:
        comment_text = item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
        comment_text = html.unescape(comment_text)
        comment_text = comment_text.replace("<br>", " ").replace("<br/>", " ")
        comments.append(comment_text)

    return comments


def analyze_sentiment(text):
    scores = analyzer.polarity_scores(text)
    compound = scores["compound"]

    if compound >= 0.05:
        label = "Positive"
    elif compound <= -0.05:
        label = "Negative"
    else:
        label = "Neutral"

    return label, compound


def get_sentiment_summary(comments):
    if not comments:
        return {"positive_pct": 0, "neutral_pct": 0, "negative_pct": 0, "avg_sentiment": 0}

    positive = 0
    neutral = 0
    negative = 0
    total_score = 0

    for comment in comments:
        label, score = analyze_sentiment(comment)
        total_score += score

        if label == "Positive":
            positive += 1
        elif label == "Negative":
            negative += 1
        else:
            neutral += 1

    total = len(comments)

    return {
        "positive_pct": round(positive / total * 100, 1),
        "neutral_pct": round(neutral / total * 100, 1),
        "negative_pct": round(negative / total * 100, 1),
        "avg_sentiment": round(total_score / total, 3),
    }
