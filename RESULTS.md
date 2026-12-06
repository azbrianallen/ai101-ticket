# \projects\ai101\ai101-ticket-triage\RESULTS.md

# Ticket Triage Evaluation Results

## Baseline Keyword Router (`router.py`)

- **Router train accuracy:** 41.67% (100/240)
- **Router test accuracy:** 38.33% (23/60)
- **Majority train accuracy:** 33.33% (80/240)
- **Majority test accuracy:** 33.33% (20/60)

### Comparison

The keyword router outperforms the majority-category baseline (`technical`) on both the training set (+8.34 percentage points) and the held-out test set (+5.00 percentage points). 

Its close scores between train (41.67%) and test (38.33%) show that the rules generalize steadily to unseen tickets without overfitting. However, 140 of the 240 training tickets still miss—mostly falling back to `other` due to mobile shorthand, symbols, and uncovered synonyms—leaving substantial room to improve keyword coverage. 