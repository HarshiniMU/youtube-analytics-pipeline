import os
from dotenv import load_dotenv
import requests

load_dotenv()

api_key = os.getenv("YOUTUBE_API_KEY")

url = "https://www.googleapis.com/youtube/v3/videos"
params = {
    "part": "snippet,statistics",
    "id": "dQw4w9WgXcQ",
    "key": api_key,
}

response = requests.get(url, params=params)
print(response.status_code)
print(response.json())
