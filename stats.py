# \projects\ai101\ai101-ticket-triage\stats.py 

import numpy as np

def calculate_mean(numbers: list[float]) -> float:
    return sum(numbers) / len(numbers)

def calculate_median(numbers: list[float]) -> float:
    sorted_nums = sorted(numbers)
    n = len(sorted_nums)
    mid = n // 2

    if n % 2 == 1:
        return float(sorted_nums[mid])
    return (sorted_nums[mid - 1] + sorted_nums[mid]) / 2

if __name__ == "__main__":
    baseline = [5, 6, 7, 8, 9]
    with_outlier = [5, 6, 7, 8, 9, 100]

    print(f"Baseline -> Mean: {calculate_mean(baseline)}, Median: {calculate_median(baseline)}")
    print(f"Outlier  -> Mean: {calculate_mean(with_outlier)}, Median: {calculate_median(with_outlier)}")

    print("-" * 55)

    # Compare with NumPy
    print(f"NumPy Baseline -> Mean: {np.mean(baseline)}, Median: {np.median(baseline)}")
    print(f"NumPy Outlier  -> Mean: {np.mean(with_outlier)}, Median: {np.median(with_outlier)}")

