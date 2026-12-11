# \projects\ai101\ai101-ticket-triage\stats.py 

import math
import string
import numpy as np

from tickets import load_tickets

def clean_and_tokenize(text: str) -> list[str]:
    """Lowercase, strip punctuation, and return a list of words (preserving duplicates)."""
    cleaned = text.lower().translate(str.maketrans("", "", string.punctuation))
    return cleaned.split()

def get_training_word_counts(split: str = "train") -> list[int]:
    """Load tickets for a split and return a list of word counts for each ticket."""
    training_tickets = load_tickets(split)
    word_counts: list[int] = []

    for ticket in training_tickets:
        words = clean_and_tokenize(ticket["text"])
        word_counts.append(len(words))

    return word_counts

def calculate_mean(numbers: list[float]) -> float:
    return sum(numbers) / len(numbers)

def calculate_median(numbers: list[float]) -> float:
    sorted_nums = sorted(numbers)
    n = len(sorted_nums)
    mid = n // 2

    if n % 2 == 1:
        return float(sorted_nums[mid])
    return (sorted_nums[mid - 1] + sorted_nums[mid]) / 2

def calculate_variance(numbers: list[float]) -> float:
    mean = calculate_mean(numbers)
    squared_diffs = [(x - mean) ** 2 for x in numbers]
    return sum(squared_diffs) / len(numbers)

def calculate_std_dev(numbers: list[float]) -> float:
    return math.sqrt(calculate_variance(numbers))

def build_histogram(values: list[int], bin_width: int = 5) -> dict[int, int]:
    """Group integer values into fixed-width bins mapping bin_start -> count."""
    if not values:
        return {}

    max_bin_start = (max(values) // bin_width) * bin_width
    bins: dict[int, int] = {
        start: 0 for start in range(0, max_bin_start + 1, bin_width)
    }

    for val in values:
        bin_start = (val // bin_width) * bin_width
        bins[bin_start] += 1

    return bins

def print_histogram(values: list[int], bin_width: int = 5) -> None:
    """Print a text histogram with one '#' per item in each bin."""
    bins = build_histogram(values, bin_width=bin_width)

    for bin_start, count in bins.items():
        bin_end = bin_start + bin_width - 1
        label = f"{bin_start}-{bin_end}:"
        bars = "#" * count
        print(f"{label:<7} {bars} ({count})")

if __name__ == "__main__":
    baseline = [5, 6, 7, 8, 9]
    with_outlier = [5, 6, 7, 8, 9, 100]

    print(f"Baseline -> Mean: {calculate_mean(baseline)}, Median: {calculate_median(baseline)}")
    print(f"Outlier  -> Mean: {calculate_mean(with_outlier)}, Median: {calculate_median(with_outlier)}")

    print("-" * 55)

    print(f"NumPy Baseline -> Mean: {np.mean(baseline)}, Median: {np.median(baseline)}")
    print(f"NumPy Outlier  -> Mean: {np.mean(with_outlier)}, Median: {np.median(with_outlier)}")

    print("-" * 55)

    # Variance and Standard Deviation check
    daily_tickets = [8, 10, 12, 14]
    print(f"Manual -> Variance: {calculate_variance(daily_tickets)}, Std Dev: {calculate_std_dev(daily_tickets):.4f}")
    print(f"NumPy  -> Variance: {np.var(daily_tickets)}, Std Dev: {np.std(daily_tickets):.4f}")

    print("-" * 55)

    word_counts = get_training_word_counts()

    print(f"Total training tickets: {len(word_counts)}")
    print(f"First 10 word counts:   {word_counts[:10]}")
    print(f"Min / Max words:        {min(word_counts)} / {max(word_counts)}")
    print("-" * 55)
    print(f"Mean word count:        {calculate_mean(word_counts):.2f}")
    print(f"Median word count:      {calculate_median(word_counts):.2f}")
    print(f"Std Dev word count:     {calculate_std_dev(word_counts):.2f}")
    print("-" * 55)
    print("Training Ticket Word Count Histogram:")
    print_histogram(word_counts, bin_width=5)
