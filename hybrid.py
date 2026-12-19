# \projects/ai101\ai101-ticket-triage\hybrid.py

"""
hybrid.py

Three-stage hybrid ticket router:
1. Rules router (high-precision patterns first)
2. Naive Bayes classifier fallback (bayes_classify with confidence score)
3. Human review when confidence < cutoff

Leaves router.py, bayes.py, classifier.py, and all data/reports untouched.
"""

from router import route as rule_route
from bayes import bayes_classify, build_vocab
from tickets import load_tickets

def hybrid_route(
    text: str,
    train_examples: list[dict],
    vocab: set[str],
    cutoff: float = 0.60,
    fallback_labels: tuple[str, ...] = ("other", "unknown", None, ""),
) -> dict:
    """
    Route a single ticket using:
      1. Frozen rules router (router.py)
      2. Frozen Naive Bayes classifier (bayes.py)
      3. Human review if classifier confidence < cutoff
    """
    # Stage 1: Rules first (only accept clear, non-fallback matches)
    rule_label = rule_route(text)
    if rule_label not in fallback_labels:
        return {
            "label": rule_label,
            "stage": "rules",
            "confidence": 1.0,
            "candidate_label": rule_label,
        }

    # Stage 2: Bayes classifier handles the leftovers
    clf_label, confidence = bayes_classify(text, train_examples, vocab=vocab)

    # Stage 3: Human review if below confidence cutoff
    if confidence < cutoff:
        return {
            "label": "human_review",
            "stage": "human",
            "confidence": confidence,
            "candidate_label": clf_label,
        }

    return {
        "label": clf_label,
        "stage": "classifier",
        "confidence": confidence,
        "candidate_label": clf_label,
    }

def evaluate_cutoff(
    tickets: list[dict],
    train_examples: list[dict],
    vocab: set[str],
    cutoff: float,
) -> dict:
    """Run hybrid_route on a ticket split and count errors, reviews, and total."""
    errors = 0
    reviews = 0

    for ticket in tickets:
        result = hybrid_route(ticket["text"], train_examples, vocab, cutoff=cutoff)
        true_label = ticket["category"]

        if result["stage"] == "human":
            reviews += 1
        elif result["label"] != true_label:
            # Stage is "rules" or "classifier" and auto-decision was wrong
            errors += 1

    return {
        "cutoff": cutoff,
        "errors": errors,
        "reviews": reviews,
        "total": errors + reviews,
    }


def sweep_cutoffs(
    tune_tickets: list[dict],
    train_examples: list[dict],
    vocab: set[str],
    cutoffs: list[float],
) -> float:
    """Evaluate candidate cutoffs on tuning data and return the best cutoff."""
    print(f"Tuning cutoff sweep ({len(tune_tickets)} tuning tickets)")
    print("-" * 52)

    best_row = None
    for cutoff in cutoffs:
        row = evaluate_cutoff(tune_tickets, train_examples, vocab, cutoff)
        print(
            f"cutoff={row['cutoff']:.2f}  "
            f"errors={row['errors']:<3}  "
            f"reviews={row['reviews']:<3}  "
            f"total={row['total']}"
        )

        # Pick lowest total; on a tie, prefer fewer errors (safer auto-routing)
        if best_row is None or (row["total"], row["errors"]) < (best_row["total"], best_row["errors"]):
            best_row = row

    print("-" * 52)
    print(
        f"Best on tuning: cutoff={best_row['cutoff']:.2f} "
        f"(errors={best_row['errors']}, reviews={best_row['reviews']}, total={best_row['total']})"
    )
    return best_row["cutoff"]

if __name__ == "__main__":
    full_train = load_tickets("train")
    test_tickets = load_tickets("test")

    # Deterministic 80/20 split of train -> (fit_tickets, tune_tickets)
    # without modifying tickets.py or data/
    split_idx = int(len(full_train) * 0.80)
    fit_tickets = full_train[:split_idx]
    tune_tickets = full_train[split_idx:]
    fit_vocab = build_vocab(fit_tickets)

    # (a) 5 candidate cutoffs spanning aggressive auto-routing to conservative review
    candidate_cutoffs = [0.30, 0.50, 0.60, 0.70, 0.90]

    # (b) & (c) Sweep strictly on the tuning slice (using fit_tickets to avoid leakage)
    best_cutoff = sweep_cutoffs(tune_tickets, fit_tickets, fit_vocab, candidate_cutoffs)

    # Only after picking the single winner, evaluate once on held-out test tickets
    # using the full training set
    print()
    full_vocab = build_vocab(full_train)
    test_result = evaluate_cutoff(test_tickets, full_train, full_vocab, best_cutoff)
    print(f"Held-out test result ({len(test_tickets)} test tickets)")
    print(
        f"cutoff={test_result['cutoff']:.2f}  "
        f"errors={test_result['errors']:<3}  "
        f"reviews={test_result['reviews']:<3}  "
        f"total={test_result['total']}"
    )
