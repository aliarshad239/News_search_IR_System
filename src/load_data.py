import pandas as pd
from preprocess import preprocess_text


def load_dataset(file_path: str) -> pd.DataFrame:
    df = pd.read_csv(file_path)
    df = df.dropna(subset=["title", "content"]).copy()

    if "category" not in df.columns:
        df["category"] = "Unknown"

    df["combined_text"] = df["title"].astype(str) + " " + df["content"].astype(str)
    df["processed_text"] = df["combined_text"].apply(preprocess_text)

    return df