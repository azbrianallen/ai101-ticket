# \projects\ai101\ai101-ticket-triage\router.py

"""Routes incoming support tickets using a 2-step forward-chaining rule engine."""

from collections import Counter
import re
from tickets import load_tickets

# --- Step 1 Keyword Sets (Words -> Intermediate Facts) ---

AUTH_KEYWORDS = {
    "password",
    "login",
    "signin",
    "username",
    "account",
    "acct",
    "credentials",
    "reset",
    "locked",
    "2fa",
}

BILLING_KEYWORDS = {
    "billing",
    "charge",
    "charged",
    "invoice",
    "payment",
    "pymt",
    "refund",
    "discount",
    "checkout",
    "downgrade",
    "prorated",
    "credit",
}

TECH_KEYWORDS = {
    "error",
    "crash",
    "bug",
    "slow",
    "broken",
    "export",
    "unchecking",
}

def normalize_tokens(text: str) -> set[str]:
    """Lowercase text, normalize common hyphenated terms, and return word tokens."""
    cleaned = text.lower().replace("sign-in", "signin").replace("one-time", "onetime")
    return set(re.findall(r"\b\w+\b", cleaned))

def route_with_trace(text: str) -> tuple[str, list[str]]:
    """Run 2-step forward chaining and return (category, fired_rules_trace)."""
    tokens = normalize_tokens(text)
    facts: set[str] = set()
    trace: list[str] = []

    # --- STEP 1: Words / Patterns -> Intermediate Facts ---
    if (tokens & AUTH_KEYWORDS) or ({"onetime", "code"} <= tokens):
        facts.add("auth_issue")
        trace.append("Rule A1 (words -> fact: auth_issue)")

    if (tokens & BILLING_KEYWORDS) or ("$" in text):
        facts.add("billing_related")
        trace.append("Rule A2 (words -> fact: billing_related)")

    if tokens & TECH_KEYWORDS:
        facts.add("tech_malfunction")
        trace.append("Rule A3 (words -> fact: tech_malfunction)")

    # --- STEP 2: Intermediate Facts -> Final Category Route ---
    if "tech_malfunction" in facts and (
        "auth_issue" not in facts or "billing_related" not in facts
    ):
        trace.append("Rule B1 (fact: tech_malfunction -> route: technical)")
        return "technical", trace

    if "billing_related" in facts:
        trace.append("Rule B2 (fact: billing_related -> route: billing)")
        return "billing", trace

    if "auth_issue" in facts:
        trace.append("Rule B3 (fact: auth_issue -> route: account)")
        return "account", trace

    trace.append("Rule B4 (no facts matched -> route: other)")
    return "other", trace

def route(text: str) -> str:
    """Return only the predicted category string for ticket text."""
    category, _ = route_with_trace(text)
    return category

# Keep route_ticket as an alias so evaluate.py continues working without edits
route_ticket = route

if __name__ == "__main__":
    train_tickets = load_tickets("train")
    valid_labels = {ticket["category"] for ticket in train_tickets}
    counts = Counter()

    for ticket in train_tickets:
        category = route(ticket["text"])
        assert category in valid_labels, f"Unexpected label: {category!r}"
        counts[category] += 1

    print("Predicted category counts:")
    for category, count in counts.most_common():
        print(f"  {category}: {count}")

    # Demonstrate 2-step traces on two contrasting training tickets
    sample_ids = {"T020", "T011"}
    print("\nSample 2-step forward-chaining traces:")
    for ticket in train_tickets:
        if ticket.get("id") in sample_ids:
            category, fired_rules = route_with_trace(ticket["text"])
            print(f"\n[{ticket['id']}] Text: {ticket['text']}")
            print(f"  Expected: {ticket['category']} | Predicted: {category}")
            for step in fired_rules:
                print(f"    -> {step}")
