import requests
import pandas as pd

NEWS_API_URL = "https://newsapi.org/v2/everything"


def fetch_live_news(query: str, api_key: str, page_size: int = 20) -> pd.DataFrame:
    headers = {"X-Api-Key": api_key}
    params = {
        "q": query,
        "language": "en",
        "sortBy": "relevancy",
        "pageSize": page_size,
    }

    response = requests.get(NEWS_API_URL, headers=headers, params=params, timeout=20)
    response.raise_for_status()

    data = response.json()

    if data.get("status") != "ok":
        raise ValueError(data.get("message", "Unknown NewsAPI error."))

    articles = data.get("articles", [])

    rows = []
    for article in articles:
        title = article.get("title") or "Untitled"
        content = article.get("description") or article.get("content") or ""
        source_name = (article.get("source") or {}).get("name", "Unknown Source")
        published_at = article.get("publishedAt", "")
        url = article.get("url", "")

        rows.append(
            {
                "title": title,
                "content": content,
                "category": "Live News",
                "source_name": source_name,
                "published_at": published_at,
                "url": url,
            }
        )

    return pd.DataFrame(rows)