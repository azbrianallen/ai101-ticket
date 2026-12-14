# \projects\ai101\ai101-ticket-triage\probability.py

from tickets import load_tickets

TRAIN_TICKETS = load_tickets("train")

def prior(category: str) -> float:
    """Return P(category) estimated from the training split."""
    total_count = len(TRAIN_TICKETS)
    if total_count == 0:
        return 0.0

    count_in_category = sum(
        1 for ticket in TRAIN_TICKETS if ticket["category"] == category
    )
    return count_in_category / total_count

def p_word_given_category(word: str, category: str) -> float:
    """Return P(word | category) as the share of category tickets containing word."""
    category_tickets = [
        ticket for ticket in TRAIN_TICKETS if ticket["category"] == category
    ]
    count_in_category = len(category_tickets)
    if count_in_category == 0:
        return 0.0

    target = word.lower()
    count_with_word_and_category = sum(
        1 for ticket in category_tickets if target in ticket["text"].lower()
    )
    return count_with_word_and_category / count_in_category

def p_category_given_word(category: str, word: str) -> float:
    """Return P(category | word) as the share of word-matching tickets in category."""
    target = word.lower()
    tickets_with_word = [
        ticket for ticket in TRAIN_TICKETS if target in ticket["text"].lower()
    ]
    count_with_word = len(tickets_with_word)
    if count_with_word == 0:
        return 0.0

    count_in_category_and_word = sum(
        1 for ticket in tickets_with_word if ticket["category"] == category
    )
    return count_in_category_and_word / count_with_word

if __name__ == "__main__":
    categories = sorted({ticket["category"] for ticket in TRAIN_TICKETS})

    print(f"Total training tickets: {len(TRAIN_TICKETS)}")
    print("-" * 55)

    total_prob = 0.0
    for cat in categories:
        p = prior(cat)
        total_prob += p
        print(f"prior({cat!r:<12}) = {p:.4f}")

    print("-" * 55)
    print(f"Sum of priors        = {total_prob:.4f}")
    print("-" * 55)

    # P(word | category) examples
    print("P(word | category):")
    for word, cat in [
        ("refund", "billing"),
        ("password", "technical"),
        ("password", "account"),
    ]:
        print(
            f"  p_word_given_category({word!r}, {cat!r}) = "
            f"{p_word_given_category(word, cat):.4f}"
        )

    print("-" * 55)

    # P(category | word) examples
    print("P(category | word):")
    for cat, word in [
        ("billing", "refund"),
        ("account", "password"),
        ("technical", "password"),
    ]:
        print(
            f"  p_category_given_word({cat!r}, {word!r}) = "
            f"{p_category_given_word(cat, word):.4f}"
        )

    print("-" * 55)

    # Scratch Bayes' rule verification for billing | refund
    prior_billing = prior("billing")
    p_refund_given_billing = p_word_given_category("refund", "billing")
    p_refund = (
        sum(1 for ticket in TRAIN_TICKETS if "refund" in ticket["text"].lower())
        / len(TRAIN_TICKETS)
    )

    bayes_billing_given_refund = (
        prior_billing * p_refund_given_billing / p_refund
        if p_refund > 0
        else 0.0
    )
    direct_billing_given_refund = p_category_given_word("billing", "refund")

    print("Bayes' rule check:")
    print(f"  p_refund = {p_refund:.4f}")
    print("  Bayes billing|refund: ", bayes_billing_given_refund)
    print("  Direct billing|refund:", direct_billing_given_refund)

