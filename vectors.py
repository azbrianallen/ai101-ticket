# \projects\ai101\ai101-ticket-triage\vectors.py

import math
import string
from collections import Counter
from tickets import load_tickets

def tokenize(text: str) -> list[str]:
    """Lowercase, strip punctuation, and return a list of normalized words."""
    cleaned = text.lower().translate(str.maketrans("", "", string.punctuation))
    return cleaned.split()

def build_vocabulary(texts: list[str]) -> list[str]:
    """Build a fixed, sorted list of unique words from training ticket texts."""
    unique_words: set[str] = set()
    for text in texts:
        unique_words.update(tokenize(text))
    return sorted(unique_words)

def bag_of_words(text: str, vocab: list[str]) -> list[int]:
    """Turn a ticket string into a fixed-length count vector aligned to vocab."""
    word_counts = Counter(tokenize(text))
    return [word_counts[word] for word in vocab]

def dot(a: list[float], b: list[float]) -> float:
    """Return the dot product of two same-length numeric lists."""
    total = 0.0
    for i in range(len(a)):
        total += a[i] * b[i]
    return total

def norm(v: list[float]) -> float:
    """Return the Euclidean length (magnitude) of vector v using dot(v, v)."""
    return math.sqrt(dot(v, v))

def distance(a: list[float], b: list[float]) -> float:
    """Return the Euclidean distance between two same-length vectors a and b."""
    diff = [b[i] - a[i] for i in range(len(a))]
    return norm(diff)

def cosine(a: list[float], b: list[float]) -> float:
    """Return the cosine similarity between two same-length vectors a and b."""
    denom = norm(a) * norm(b)
    if denom == 0:
        return 0.0
    return dot(a, b) / denom

if __name__ == "__main__":
    # 1. Tiny bag-of-words sanity check
    sample_texts = [
        "Cannot login to my account",
        "Account password reset failed",
        "Login failed again",
    ]
    sample_vocab = build_vocabulary(sample_texts)
    print(f"Sample vocab ({len(sample_vocab)} words): {sample_vocab}")
    for text in sample_texts:
        print(f"  {bag_of_words(text, sample_vocab)} <- {text!r}")

    print("-" * 60)

    # 2. Vector math sanity checks (dot, norm, distance, cosine)
    a = [2, 5]
    b = [4, 1]
    print(f"dot({a}, {b})        = {dot(a, b)}")
    print(f"norm([6, 8])             = {norm([6, 8])}")
    print(f"distance([1, 2], [4, 6]) = {distance([1, 2], [4, 6])}")
    print(f"cosine([1, 0], [2, 0])   = {cosine([1, 0], [2, 0])}")
    print(f"cosine([0, 0], [2, 0])   = {cosine([0, 0], [2, 0])}")

    print("-" * 60)

    # 3. Build vocabulary and vectors from real training tickets
    train_tickets = load_tickets("train")
    train_texts = [ticket["text"] for ticket in train_tickets]

    vocab = build_vocabulary(train_texts)
    train_vectors = [bag_of_words(text, vocab) for text in train_texts]

    print(f"Training tickets:  {len(train_vectors)}")
    print(f"Vocabulary size:   {len(vocab)}")
    print(f"First 15 vocab:    {vocab[:15]}")
    print(f"First ticket text: {train_tickets[0]['text']!r}")
    print(f"Vector length:     {len(train_vectors[0])}")
    print(f"Non-zero entries:  {sum(1 for count in train_vectors[0] if count > 0)}")

