import re
import string
import nltk
from nltk.corpus import stopwords

nltk.download("stopwords")

STOP_WORDS = set(stopwords.words("english"))


def preprocess_text(text: str) -> str:
    if not isinstance(text, str):
        return ""

    text = text.lower()
    text = re.sub(f"[{re.escape(string.punctuation)}]", " ", text)

    tokens = text.split()

    cleaned_tokens = []
    for token in tokens:
        if token.isalpha() and token not in STOP_WORDS:
            cleaned_tokens.append(token)

    return " ".join(cleaned_tokens)