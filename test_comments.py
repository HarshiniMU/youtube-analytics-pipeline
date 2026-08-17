from youtube_client import get_video_comments, analyze_sentiment

comments = get_video_comments("kJQP7kiw5Fk")  # Despacito

print(f"Fetched {len(comments)} comments\n")

for c in comments[:5]:
    label, score = analyze_sentiment(c)
    print(f"[{label} ({score})] {c}")