# \projects\ai101\ai101-ticket-triage\compare.py

from tickets import load_tickets
from vectors import build_vocabulary, bag_of_words
from classifier import predict_knn
import router

def get_rule_prediction(text: str) -> str:
    """Call router.py's prediction function and return the category label."""
    route_fn = getattr(router, "route", None) or getattr(
        router, "classify", None
    )
    if route_fn is None:
        raise AttributeError("Could not find route() or classify() in router.py")

    result = route_fn(text)
    if isinstance(result, tuple):
        return result[0]
    return result

def get_knn_prediction(
    text: str,
    train_tickets: list[dict],
    vocab: list[str] | set[str],
    train_vectors: list,
    k: int = 9,
) -> str:
    """Call predict_knn and return just the category label."""
    result = predict_knn(text, train_tickets, vocab, train_vectors, k=k)
    if isinstance(result, tuple):
        return result[0]
    return result

if __name__ == "__main__":
    train_tickets = load_tickets("train")
    test_tickets = load_tickets("test")

    # Fit vocabulary and bag-of-words vectors on all 240 training tickets
    train_texts = [ticket["text"] for ticket in train_tickets]
    vocab = build_vocabulary(train_texts)
    train_vectors = [bag_of_words(ticket["text"], vocab) for ticket in train_tickets]

    both_correct = 0
    both_wrong = 0
    only_rules_wrong = 0
    only_knn_wrong = 0

    print(f"{'#':<4} | {'Expected':<10} | {'Rules':<10} | {'k-NN (k=9)':<10} | Text")
    print("-" * 80)

    for idx, ticket in enumerate(test_tickets, start=1):
        text = ticket["text"]
        expected = ticket["category"]
        rule_pred = get_rule_prediction(text)
        knn_pred = get_knn_prediction(
            text, train_tickets, vocab, train_vectors, k=9
        )

        rules_ok = rule_pred == expected
        knn_ok = knn_pred == expected

        if rules_ok and knn_ok:
            both_correct += 1
        elif not rules_ok and not knn_ok:
            both_wrong += 1
        elif not rules_ok and knn_ok:
            only_rules_wrong += 1
        elif rules_ok and not knn_ok:
            only_knn_wrong += 1

        print(
            f"{idx:<4} | {expected:<10} | {rule_pred:<10} | {knn_pred:<10} | {text}"
        )

    print("\n--- Comparison Summary (60 Test Tickets) ---")
    print(f"both correct:     {both_correct}")
    print(f"both wrong:       {both_wrong}")
    print(f"only rules wrong: {only_rules_wrong}")
    print(f"only k-NN wrong:  {only_knn_wrong}")
