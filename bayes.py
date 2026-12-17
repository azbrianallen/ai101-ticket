# \projects\ai101\ai101-ticket-triage\bayes.py

import re
from tickets import load_tickets

try:
    from vectors import tokenize
except ImportError:
    def tokenize(text: str) -> list[str]:
        return re.findall(r"[a-z0-9]+", text.lower())

def build_vocab(examples: list[dict]) -> set[str]:
    """Build the set of all distinct tokens seen in the training examples."""
    vocab: set[str] = set()
    for ex in examples:
        vocab.update(tokenize(ex["text"]))
    return vocab

def bayes_scores(
    text: str,
    examples: list[dict],
    vocab: set[str] | None = None,
) -> dict[str, float]:
    """Return normalized Naive Bayes confidence scores across all categories."""
    if not examples:
        return {}

    if vocab is None:
        vocab = build_vocab(examples)

    # 1. Pick distinct known words in the incoming ticket
    known_words = {word for word in tokenize(text) if word in vocab}

    # 2. Group training tickets by category and pre-tokenize each ticket once
    tickets_by_cat: dict[str, list[set[str]]] = {}
    for ex in examples:
        cat = ex["category"]
        tickets_by_cat.setdefault(cat, []).append(set(tokenize(ex["text"])))

    total_tickets = len(examples)
    raw_scores: dict[str, float] = {}

    # 3. Compute unnormalized score = prior * product of smoothed likelihoods
    for cat, cat_ticket_word_sets in tickets_by_cat.items():
        cat_count = len(cat_ticket_word_sets)
        score = cat_count / total_tickets  # prior(cat)

        for word in known_words:
            word_count = sum(1 for word_set in cat_ticket_word_sets if word in word_set)
            smoothed_likelihood = (word_count + 1) / (cat_count + 2)
            score *= smoothed_likelihood

        raw_scores[cat] = score

    # 4. Normalize scores so they sum to 1.0
    total_score = sum(raw_scores.values())
    if total_score == 0:
        equal_prob = 1.0 / len(raw_scores)
        return {cat: equal_prob for cat in raw_scores}

    return {cat: score / total_score for cat, score in raw_scores.items()}

def bayes_classify(
    text: str,
    examples: list[dict],
    vocab: set[str] | None = None,
) -> tuple[str, float]:
    """Return (predicted_category, confidence) for the given ticket text."""
    scores = bayes_scores(text, examples, vocab=vocab)
    if not scores:
        return ("", 0.0)

    best_category = max(scores, key=scores.get)
    return best_category, scores[best_category]

if __name__ == "__main__":
    train_tickets = load_tickets("train")
    vocab = build_vocab(train_tickets)

    sample_queries = [
        "my credit card was charged twice",
        "cannot login after password reset",
        "site is down getting 500 error",
        "need a refund for duplicate invoice",
    ]

    for query in sample_queries:
        scores = bayes_scores(query, train_tickets, vocab=vocab)
        pred, conf = bayes_classify(query, train_tickets, vocab=vocab)

        print(f"Query: {query!r}")
        print(f"  Prediction: {pred:<10} | Confidence: {conf:.3f}")
        formatted_scores = ", ".join(
            f"{cat}: {prob:.3f}"
            for cat, prob in sorted(scores.items(), key=lambda item: item[1], reverse=True)
        )
        print(f"  Scores:     {{{formatted_scores}}}")
        print()
