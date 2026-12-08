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

### Comparing BFS and DFS

projects\ai101\ai101-ticket-triage>python search.py
Neighbors of (1, 1): [(2, 1), (1, 2)]
Neighbors of (1, 3): [(1, 2), (1, 4)]

BFS path found (21 steps):
[(1, 1), (1, 2), (1, 3), (1, 4), (2, 4), (3, 4), (3, 3), (4, 3), (5, 3), (5, 4), (5, 5), (5, 6), (5, 7), (5, 8), (6, 8), (7, 8), (8, 8), (9, 8), (9, 9), (9, 10), (10, 10), (11, 10)]

DFS path found (21 steps):
[(1, 1), (1, 2), (1, 3), (1, 4), (2, 4), (3, 4), (3, 3), (4, 3), (5, 3), (5, 4), (5, 5), (5, 6), (5, 7), (5, 8), (6, 8), (7, 8), (8, 8), (9, 8), (9, 9), (9, 10), (10, 10), (11, 10)]

projects\ai101\ai101-ticket-triage>python search.py
BFS | steps: 21 | expanded: 53 | max frontier: 4
DFS | steps: 21 | expanded: 22 | max frontier: 4

