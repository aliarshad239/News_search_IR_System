import streamlit as st
import pandas as pd

from load_data import load_dataset
from search_engine import NewsIRSystem
from news_api import fetch_live_news


st.set_page_config(
    page_title="News IR System",
    page_icon="📰",
    layout="wide"
)


@st.cache_data
def get_local_data():
    return load_dataset("data/news_articles.csv")


@st.cache_resource
def get_ir_system(df):
    return NewsIRSystem(df)


def show_result_card(result, index, live=False):
    st.markdown(f"### {index}. {result['title']}")

    col1, col2, col3 = st.columns([1, 1, 2])

    with col1:
        if "category" in result:
            st.write(f"**Category:** {result['category']}")

    with col2:
        if "score" in result:
            st.write(f"**Score:** {result['score']:.4f}")
        elif "published_at" in result:
            st.write(f"**Published:** {result['published_at'][:10]}")

    with col3:
        if live and result.get("source_name"):
            st.write(f"**Source:** {result['source_name']}")
        else:
            st.write(f"**Source:** {result.get('source', 'Local Dataset')}")

    preview = result.get("content", "")
    if preview:
        st.write(preview[:300] + ("..." if len(preview) > 300 else ""))

    if live and result.get("url"):
        st.markdown(f"[Read full article]({result['url']})")

    st.divider()


def main():
    st.title("📰 Enhanced News Article Information Retrieval System")
    st.write("Search local indexed news articles and optionally fetch live news results.")

    if "history" not in st.session_state:
        st.session_state.history = []

    try:
        df = get_local_data()
        ir_system = get_ir_system(df)
    except Exception as e:
        st.error(f"Failed to load local dataset: {e}")
        return

    with st.sidebar:
        st.header("Search Settings")

        search_mode = st.radio(
            "Choose Search Mode",
            ["Local Dataset", "Live News API"]
        )

        query = st.text_input("Enter search query")

        top_k = st.slider("Number of results", min_value=3, max_value=15, value=5)

        category_options = ["All"] + sorted(df["category"].dropna().unique().tolist())
        selected_category = st.selectbox("Filter by category (local only)", category_options)

        min_score = st.slider("Minimum similarity score (local only)", 0.0, 1.0, 0.0, 0.01)

        api_key = ""
        if search_mode == "Live News API":
            api_key = st.text_input(
                "NewsAPI Key",
                value=st.secrets.get("NEWS_API_KEY", ""),
                type="password"
            )

        search_clicked = st.button("Search")

        st.markdown("---")
        st.subheader("Project Info")
        st.write(f"Local documents indexed: {len(df)}")

        if st.session_state.history:
            st.subheader("Search History")
            for item in st.session_state.history[-5:][::-1]:
                st.write(f"- {item}")

    if search_clicked:
        if not query.strip():
            st.warning("Please enter a query.")
            return

        st.session_state.history.append(query)

        if search_mode == "Local Dataset":
            results = ir_system.search(
                query=query,
                top_k=top_k,
                category=selected_category,
                min_score=min_score
            )

            st.subheader("Local Search Results")

            if not results:
                st.info("No relevant local articles found.")
            else:
                for i, result in enumerate(results, start=1):
                    show_result_card(result, i, live=False)

        else:
            if not api_key.strip():
                st.warning("Please enter your NewsAPI key.")
                return

            try:
                live_df = fetch_live_news(query=query, api_key=api_key, page_size=top_k)

                st.subheader("Live News Results")

                if live_df.empty:
                    st.info("No live articles found.")
                else:
                    for i, row in enumerate(live_df.to_dict(orient="records"), start=1):
                        show_result_card(row, i, live=True)

            except Exception as e:
                st.error(f"Live news fetch failed: {e}")


if __name__ == "__main__":
    main()