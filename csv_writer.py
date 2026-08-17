import pandas as pd
import os


def save_to_csv(rows, filename="youtube_data.csv"):
    new_df = pd.DataFrame(rows)

    if os.path.exists(filename):
        existing_df = pd.read_csv(filename)
        combined_df = pd.concat([existing_df, new_df], ignore_index=True)
    else:
        combined_df = new_df

    combined_df.to_csv(filename, index=False)
    print(
        f"Saved {len(new_df)} new row(s). Total rows in file: {len(combined_df)}")
