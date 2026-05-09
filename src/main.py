from load_data import load_dataset
from search_engine import NewsIRSystem


def display_results(results):
    if not results:
        print("\nNo relevant articles found for this query.\n")
        return

    print("\nTop matching articles:\n")

    for i, result in enumerate(results, start=1):
        preview = result["content"][:120]
        if len(result["content"]) > 120:
            preview += "..."

        print(f"{i}. {result['title']}")
        print(f"   Category: {result['category']}")
        print(f"   Relevance Score: {result['score']:.4f}")
        print(f"   Preview: {preview}\n")


def main():
    print("=" * 60)
    print(" Enhanced News Article Information Retrieval System ")
    print("=" * 60)

    file_path = "../data/news_articles.csv"

    try:
        df = load_dataset(file_path)
        print(f"\nDocuments loaded successfully: {len(df)}")
        print("TF-IDF indexing completed.\n")
    except Exception as error:
        print(f"Error loading dataset: {error}")
        return

    ir_system = NewsIRSystem(df)

    while True:
        query = input("Enter your search query (or type 'exit' to quit): ").strip()

        if query.lower() == "exit":
            print("Exiting the system.")
            break

        if not query:
            print("Please enter a valid query.\n")
            continue

        results = ir_system.search(query=query, top_k=5, category="All", min_score=0.0)
        display_results(results)


if __name__ == "__main__":
    main()