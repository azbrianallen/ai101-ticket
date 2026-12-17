# \projects\ai101\ai101-ticket-triage\audit.py

import statistics
from tickets import load_tickets
import router
import bayes

def print_privacy_scan(tickets: list[dict]) -> None:
    """Count tickets containing potential email (@) strings by channel without printing them."""
    stats = {
        "web": {"flagged_tickets": 0, "total_hits": 0, "total_tickets": 0},
        "mobile": {"flagged_tickets": 0, "total_hits": 0, "total_tickets": 0},
    }

    for ticket in tickets:
        channel = ticket["channel"].strip().lower()
        if channel not in stats:
            stats[channel] = {"flagged_tickets": 0, "total_hits": 0, "total_tickets": 0}

        # Strip common surrounding punctuation, then check for non-empty text on both sides of '@'
        hits = 0
        for token in ticket["text"].split():
            cleaned = token.strip(".,;:!?()[]<>\"'")
            if "@" in cleaned:
                local, _, domain = cleaned.partition("@")
                if local and domain:
                    hits += 1

        stats[channel]["total_tickets"] += 1
        stats[channel]["total_hits"] += hits
        if hits > 0:
            stats[channel]["flagged_tickets"] += 1

    print("Privacy scan: potential email (@) strings (test tickets)")
    all_flagged = 0
    all_hits = 0
    all_total = 0

    for channel in ("web", "mobile"):
        s = stats.get(channel, {"flagged_tickets": 0, "total_hits": 0, "total_tickets": 0})
        flagged = s["flagged_tickets"]
        total = s["total_tickets"]
        rate = (flagged / total * 100) if total > 0 else 0.0

        print(
            f"- {channel.title()}: {flagged} of {total} tickets flagged "
            f"({rate:.2f}%) | {s['total_hits']} total @-matches"
        )
        all_flagged += flagged
        all_hits += s["total_hits"]
        all_total += total

    overall_rate = (all_flagged / all_total * 100) if all_total > 0 else 0.0
    print(
        f"- Overall: {all_flagged} of {all_total} tickets flagged "
        f"({overall_rate:.2f}%) | {all_hits} total @-matches"
    )

def get_rule_prediction(text: str) -> str:
    """Call router.py's prediction function and return just the category label."""
    result = router.route(text)
    if isinstance(result, tuple):
        return result[0]
    return result

def get_bayes_prediction(text: str, train_tickets: list[dict]) -> str:
    """Call bayes.py's prediction function and return just the category label."""
    bayes_fn = getattr(bayes, "bayes_classify", None) or getattr(
        bayes, "classify", None
    )
    if bayes_fn is None:
        raise AttributeError(
            "Could not find bayes_classify() or classify() in bayes.py"
        )

    result = bayes_fn(text, train_tickets)
    if isinstance(result, tuple):
        return result[0]
    return result

def audit_by_channel(tickets: list[dict], predict_fn) -> dict[str, dict[str, int]]:
    """Count total and wrong predictions grouped by channel."""
    counts = {
        "web": {"wrong": 0, "total": 0},
        "mobile": {"wrong": 0, "total": 0},
    }

    for ticket in tickets:
        channel = ticket["channel"].strip().lower()
        expected = ticket["category"]
        predicted = predict_fn(ticket["text"])

        if channel not in counts:
            counts[channel] = {"wrong": 0, "total": 0}

        counts[channel]["total"] += 1
        if predicted != expected:
            counts[channel]["wrong"] += 1

    return counts

def print_audit_report(title: str, counts: dict[str, dict[str, int]]) -> None:
    """Print per-channel and overall error rates."""
    print(title)

    total_wrong = 0
    total_tickets = 0

    for channel in ("web", "mobile"):
        stats = counts.get(channel, {"wrong": 0, "total": 0})
        wrong = stats["wrong"]
        total = stats["total"]
        rate = (wrong / total * 100) if total > 0 else 0.0

        print(f"- {channel.title()}: {wrong} wrong out of {total} ({rate:.2f}%)")
        total_wrong += wrong
        total_tickets += total

    overall_rate = (total_wrong / total_tickets * 100) if total_tickets > 0 else 0.0
    print(f"- Overall: {total_wrong} wrong out of {total_tickets} ({overall_rate:.2f}%)")

def print_word_count_stats(tickets: list[dict]) -> None:
    """Compute and print word-count summary statistics grouped by channel."""
    lengths: dict[str, list[int]] = {
        "web": [],
        "mobile": [],
    }

    for ticket in tickets:
        channel = ticket["channel"].strip().lower()
        word_count = len(ticket["text"].split())

        if channel not in lengths:
            lengths[channel] = []
        lengths[channel].append(word_count)

    print("Word counts by channel (test tickets)")
    for channel in ("web", "mobile"):
        counts = lengths.get(channel, [])
        n = len(counts)
        if n == 0:
            print(f"- {channel.title()}: 0 tickets")
            continue

        mean_val = statistics.mean(counts)
        median_val = statistics.median(counts)
        std_val = statistics.pstdev(counts)

        print(
            f"- {channel.title()}: {n} tickets | "
            f"mean = {mean_val:.2f} | "
            f"median = {median_val:.2f} | "
            f"std dev = {std_val:.2f}"
        )

if __name__ == "__main__":
    train_tickets = load_tickets("train")
    test_tickets = load_tickets("test")

    keyword_counts = audit_by_channel(test_tickets, get_rule_prediction)
    print_audit_report("Keyword router", keyword_counts)

    print()

    bayes_counts = audit_by_channel(
        test_tickets,
        lambda text: get_bayes_prediction(text, train_tickets),
    )
    print_audit_report("Bayes classifier", bayes_counts)

    print()

    print_word_count_stats(test_tickets)

    print()

    print_privacy_scan(test_tickets)
