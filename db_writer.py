import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": "localhost",
    "port": "5432",
    "dbname": "youtube_pipeline",
    "user": "postgres",
    "password": os.getenv("POSTGRES_PASSWORD"),
}


def save_to_db(rows):
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    insert_query = """
        INSERT INTO videos (
            video_id, title, channel, published,
            views, likes, comments, engagement_rate,
            positive_pct, neutral_pct, negative_pct, avg_sentiment
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
        )
    """

    for row in rows:
        cursor.execute(insert_query, (
            row["video_id"],
            row["title"],
            row["channel"],
            row["published"],
            row["views"],
            row["likes"],
            row["comments"],
            row["engagement_rate"],
            row["positive_pct"],
            row["neutral_pct"],
            row["negative_pct"],
            row["avg_sentiment"],
        ))

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Inserted {len(rows)} row(s) into PostgreSQL")
