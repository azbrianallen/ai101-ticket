# \projects\ai101\ai101-ticket-triage\classifier.py

from collections import Counter
from tickets import load_tickets
from vectors import build_vocabulary, bag_of_words, cosine

def predict_knn(
    text: str,
    train_examples: list[dict],
    vocab: list[str],
    train_vectors: list[list[int]],
    k: int = 3,
) -> tuple[str, float]:
    """Predict a ticket's category and confidence using k-Nearest Neighbors."""
    if not train_examples or k <= 0:
        raise ValueError("train_examples must be non-empty and k must be > 0.")

    k = min(k, len(train_examples))

    # 1. Vectorize the incoming ticket using the training vocabulary
    query_vec = bag_of_words(text, vocab)

    # 2. Compute cosine similarity against every training example
    scored_neighbors = []
    for example, train_vec in zip(train_examples, train_vectors):
        sim = cosine(query_vec, train_vec)
        scored_neighbors.append((sim, example["category"], example["text"]))

    # 3. Rank all examples from most similar to least similar and take top k
    scored_neighbors.sort(key=lambda item: item[0], reverse=True)
    top_k = scored_neighbors[:k]

    # 4. Count votes per category among the top k neighbors
    vote_counts = Counter(category for _, category, _ in top_k)
    max_votes = max(vote_counts.values())

    # 5. Break any tie by picking the category of the single nearest neighbor overall
    tied_categories = {cat for cat, count in vote_counts.items() if count == max_votes}
    if len(tied_categories) == 1:
        predicted_category = next(iter(tied_categories))
    else:
        predicted_category = next(
            cat for _, cat, _ in top_k if cat in tied_categories
        )

    # 6. Compute confidence as winning_votes / k
    confidence = vote_counts[predicted_category] / k
    return predicted_category, confidence

if __name__ == "__main__":
    # Load training examples and precompute vocabulary + vectors
    train_tickets = load_tickets("train")
    vocab = build_vocabulary([t["text"] for t in train_tickets])
    train_vectors = [bag_of_words(t["text"], vocab) for t in train_tickets]

    # Three self-written sample tickets
    sample_queries = [
        "my credit card was charged twice",
        "cannot login after password reset",
        "site is down getting 500 error",
    ]

    for query in sample_queries:
        pred_1, conf_1 = predict_knn(query, train_tickets, vocab, train_vectors, k=1)
        pred_5, conf_5 = predict_knn(query, train_tickets, vocab, train_vectors, k=5)

        if query == "site is down getting 500 error":
            # Inspect the top 5 neighbors behind the k=5 prediction
            query_vec = bag_of_words(query, vocab)
            scored_neighbors = []
            for example, train_vec in zip(train_tickets, train_vectors):
                sim = cosine(query_vec, train_vec)
                scored_neighbors.append((sim, example["category"], example["text"]))

            scored_neighbors.sort(key=lambda item: item[0], reverse=True)
            top5 = scored_neighbors[:5]

            print("  Top 5 neighbors for this query:")
            for sim, cat, text in top5:
                print(f"    sim={sim:.3f} | category={cat:<10} | text={text!r}")
            print()

        print(f"Query: {query!r}")
        print(f"  k=1 -> Prediction: {pred_1:<10} | Confidence: {conf_1:.2f}")
        print(f"  k=5 -> Prediction: {pred_5:<10} | Confidence: {conf_5:.2f}")
        print()

