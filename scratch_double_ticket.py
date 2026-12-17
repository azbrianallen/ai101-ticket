# \projects\ai101\ai101-ticket-triage\scratch_double_ticket.py

from tickets import load_tickets
from vectors import build_vocabulary, bag_of_words, distance, cosine


def main() -> None:
    # 1. Load training tickets and build the training vocabulary
    train_tickets = load_tickets("train")
    train_texts = [ticket["text"] for ticket in train_tickets]
    vocab = build_vocabulary(train_texts)

    # 2. Pick the original ticket, build its doubled string, and pick a different ticket
    orig_text = train_tickets[0]["text"]
    doubled_text = f"{orig_text} {orig_text}"

    # Find the first training ticket with a different text
    other_text = next(text for text in train_texts[1:] if text != orig_text)

    # 3. Build bag-of-words vectors using the exact same vocabulary
    v_orig = bag_of_words(orig_text, vocab)
    v_doubled = bag_of_words(doubled_text, vocab)
    v_other = bag_of_words(other_text, vocab)

    # 4. Print texts and side-by-side distance vs. cosine comparisons
    print(f"orig_text:    {orig_text!r}")
    print(f"doubled_text: {doubled_text!r}")
    print(f"other_text:   {other_text!r}")
    print("-" * 60)
    print(f"distance(v_orig, v_doubled) = {distance(v_orig, v_doubled):.4f}")
    print(f"distance(v_orig, v_other)   = {distance(v_orig, v_other):.4f}")
    print("-" * 60)
    print(f"cosine(v_orig, v_doubled)   = {cosine(v_orig, v_doubled):.4f}")
    print(f"cosine(v_orig, v_other)     = {cosine(v_orig, v_other):.4f}")


if __name__ == "__main__":
    main()
