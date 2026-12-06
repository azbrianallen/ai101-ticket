# \projects\ai101\ai101-ticket-triage\evaluate.py

"""Evaluates ticket classification functions against labeled ticket datasets."""

from collections import Counter
from collections.abc import Callable
from router import route_ticket
from tickets import load_tickets

def route(ticket: dict) -> str:
    """Adapter that extracts ticket['text'] and routes it with route_ticket()."""
    return route_ticket(ticket["text"])

def accuracy(predict: Callable[[dict], str], tickets: list[dict]) -> float:
    """Return the fraction of tickets where predict(ticket) matches ticket['category']."""
    if not tickets:
        return 0.0

    correct = 0
    for ticket in tickets:
        predicted_category = predict(ticket)
        if predicted_category == ticket["category"]:
            correct += 1

    return correct / len(tickets)

def misses(predict: Callable[[dict], str], tickets: list[dict]) -> list[dict]:
    """Return a list of records for tickets where predict(ticket) != ticket['category']."""
    miss_records = []
    for ticket in tickets:
        predicted_category = predict(ticket)
        if predicted_category != ticket["category"]:
            miss_records.append(
                {
                    "id": ticket.get("id"),
                    "channel": ticket.get("channel"),
                    "text": ticket["text"],
                    "expected": ticket["category"],
                    "predicted": predicted_category,
                }
            )
    return miss_records

if __name__ == "__main__":
    train_tickets = load_tickets("train")
    test_tickets = load_tickets("test")

    # Find the most common category in the train split only (never peek at test!)
    train_counts = Counter(ticket["category"] for ticket in train_tickets)
    most_common_category, top_count = train_counts.most_common(1)[0]

    def majority_predict(ticket: dict) -> str:
        """Baseline predictor that always returns the top training category."""
        return most_common_category

    router_train_acc = accuracy(route, train_tickets)
    router_test_acc = accuracy(route, test_tickets)

    majority_train_acc = accuracy(majority_predict, train_tickets)
    majority_test_acc = accuracy(majority_predict, test_tickets)

    print(f"Majority category in train: '{most_common_category}' ({top_count}/{len(train_tickets)})\n")
    print(f"Router   | train: {router_train_acc:.2%} | test: {router_test_acc:.2%}")
    print(f"Majority | train: {majority_train_acc:.2%} | test: {majority_test_acc:.2%}")

    # Inspect misses on the train split only so test remains a clean held-out benchmark
    train_misses = misses(route, train_tickets)
    print(f"\nTrain misses: {len(train_misses)}/{len(train_tickets)}\n")

    for miss in train_misses[:10]:
        print(
            f"[{miss['id']}] (channel={miss['channel']}) "
            f"expected={miss['expected']!r}, predicted={miss['predicted']!r}"
        )
        print(f"  Text: {miss['text']}\n")
