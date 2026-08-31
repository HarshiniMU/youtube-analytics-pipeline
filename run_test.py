from youtube_client import search_video_id, get_video_data, get_video_comments, get_sentiment_summary
from csv_writer import save_to_csv
from db_writer import save_to_db

title = input("Enter a video title to search: ")

video_id = search_video_id(title)

if video_id is None:
    print("No video found.")
else:
    row = get_video_data(video_id)

    comments = get_video_comments(video_id)
    sentiment = get_sentiment_summary(comments)
    row.update(sentiment)

    print(row)
    save_to_csv([row])
    save_to_db([row])
