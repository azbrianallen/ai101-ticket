# \projects\ai101\ai101-ticket-triage\tune.py

import random
from tickets import load_tickets
from vectors import build_vocabulary, bag_of_words
from bayes import build_vocab, bayes_classify
import classifier

def split_training(tickets: list[dict]) -> tuple[list[dict], list[dict]]:
    """Return (fit, tuning): the first 180 and the last 60 of a seeded shuffle."""
    shuffled = list(tickets)
    random.Random(101).shuffle(shuffled)
    return shuffled[:180], shuffled[180:]

def extract_label(prediction) -> str:
    """Handle classifiers returning either 'category' or ('category', score)."""
    if isinstance(prediction, tuple):
        return prediction[0]
    return prediction

def count_misses(predict_fn, eval_tickets: list[dict]) -> int:
    """Count how many tickets in eval_tickets predict_fn gets wrong."""
    misses = 0
    for ticket in eval_tickets:
        predicted = extract_label(predict_fn(ticket["text"]))
        if predicted != ticket["category"]:
            misses += 1
    return misses

def make_knn_predictor(fit_tickets: list[dict], k: int):
    """Wrap your classifier.py k-NN function with precomputed fit vectors and k."""
    knn_fn = getattr(classifier, "knn_classify", None) or getattr(
        classifier, "predict_knn", None
    )
    if knn_fn is None:
        raise AttributeError(
            "Could not find knn_classify or predict_knn in classifier.py"
        )

    fit_texts = [ticket["text"] for ticket in fit_tickets]
    vocab = build_vocabulary(fit_texts)
    train_vectors = [bag_of_words(ticket["text"], vocab) for ticket in fit_tickets]

    return lambda text: knn_fn(text, fit_tickets, vocab, train_vectors, k=k)

if __name__ == "__main__":
    train_tickets = load_tickets("train")
    fit, tuning = split_training(train_tickets)

    # Pre-build the vocabulary on the 180 fit tickets ONLY (no tuning leakage)
    fit_vocab = build_vocab(fit)

    candidates = [
        ("k-NN (k=1)", make_knn_predictor(fit, k=1)),
        ("k-NN (k=3)", make_knn_predictor(fit, k=3)),
        ("k-NN (k=5)", make_knn_predictor(fit, k=5)),
        ("k-NN (k=9)", make_knn_predictor(fit, k=9)),
        (
            "Naive Bayes",
            lambda text: bayes_classify(text, fit, vocab=fit_vocab),
        ),
    ]

    print(f"{'Candidate':<18} | {'Wrong (out of 60)'}")
    print("-" * 38)
    for name, predict_fn in candidates:
        wrong = count_misses(predict_fn, tuning)
        print(f"{name:<18} | {wrong}")

