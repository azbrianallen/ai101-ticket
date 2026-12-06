# \projects\ai101\ai101-ticket-triage\router.py

"""Routes incoming support tickets into categories based on keyword matching."""

from collections import Counter
import re
from tickets import load_tickets

ACCOUNT_KEYWORDS = {
    "password",
    "login",
    "username",
    "account",
    "credentials",
    "reset",
    "locked",
}

BILLING_KEYWORDS = {
    "billing",
    "charge",
    "charged",
    "invoice",
    "payment",
    "refund",
}

TECH_KEYWORDS = {
    "error",
    "crash",
    "bug",
    "slow",
    "broken",
}

def words(text: str) -> set[str]:
    """Lowercase text, strip punctuation by matching word tokens, and return a set."""
    return set(re.findall(r"\b\w+\b", text.lower()))

def route_ticket(ticket_text: str) -> str:
    """Route ticket_text by priority: technical -> billing -> account -> other."""
    ticket_words = words(ticket_text)

    has_tech_word = bool(ticket_words & TECH_KEYWORDS)
    has_billing_word = bool(ticket_words & BILLING_KEYWORDS)
    has_account_word = bool(ticket_words & ACCOUNT_KEYWORDS)

    if has_tech_word and (not has_account_word or not has_billing_word):
        return "technical"

    if has_billing_word:
        return "billing"

    if has_account_word:
        return "account"

    return "other"

if __name__ == "__main__":
    train_tickets = load_tickets("train")
    valid_labels = {ticket["category"] for ticket in train_tickets}
    counts = Counter()

    for ticket in train_tickets:
        category = route_ticket(ticket["text"])
        assert category in valid_labels, f"Unexpected label: {category!r}"
        counts[category] += 1

    print("Valid dataset labels:", sorted(valid_labels))
    print("Predicted category counts:")
    for category, count in counts.most_common():
        print(f"  {category}: {count}")

