# \projects\ai101\ai101-ticket-triage\SUMMARY.md 

# AI101 Ticket Triage — Project Summary

- **Consumer:** Started by examining how everyday software and early chatbots behave—distinguishing AI from conventional tools (like washing machines and email autoresponders) and building `chatbot.py` with a simple lowercase substring loop (`pridefc`, `ufc`, `wcw`, `wwe`) to see firsthand how surface keyword matching creates an illusion of understanding without true general intelligence.

- **Rules:** Built a symbolic router (`router.py`) using explicit `if–then` word rules and forward chaining, and quickly saw how brittle exact matching gets when phrasing shifts—missing shorthand or inflected words (like `"billed"`, `"acct"`, and `"profile"`), and struggling with mixed-keyword tickets (such as `"invoice page crashes"`) where rule precedence could lock a technical issue into the wrong queue.

- **Search:** Modeled mazes and 2D warehouse grids as `(row, col)` states, 1-step cardinal moves (`up`, `down`, `left`, `right`), start, and goal (`maze.py` and `search.py`), tracing BFS queues against DFS stacks to verify that **BFS guarantees the shortest path** on equal-cost grids while DFS can take long, winding detours.

- **Learning:** Moved past hand-written rules by letting data do the heavy lifting—building a k-NN classifier (`classifier.py`) that reached **70.00% accuracy (30.00% error, 18/60)** and a Naive Bayes classifier (`bayes.py`) that dropped errors even further to **21.67% (13/60)**, more than cutting the keyword router's **53.33% error rate (32/60)** in half.

- **Audit:** Put both frozen routers under a responsible AI microscope (`audit.py`, `AUDIT.md`, `IMPACT.md`), uncovering a **+20.52 percentage-point mobile–web fairness gap** on the keyword router—failing **66.67% of mobile tickets (14/21)** compared to **46.15% of web tickets (18/39)**, largely because mobile messages averaged just **5.00 words** vs. **11.28 words** on web—while the Bayes classifier shrank that gap to **+3.30 points** (**23.81% mobile** vs. **20.51% web**).

- **Hybrid:** Combined the best of both worlds in `hybrid.py`—high-precision rules first, Naive Bayes for leftovers, and a confidence cutoff for human review—sweeping five cutoffs (`0.30` to `0.90`) on 48 tuning tickets (`total = errors + reviews`) where **`cutoff=0.30`** won with `total=5` (`5` errors, `0` reviews), then achieving a best-ever **15.00% error rate (9/60, 85.00% accuracy)** on the 60 held-out test tickets.

---

## Timeline & Narrow vs. General Classification

| (1) System | (2) Era | (3) Narrow or General (with evidence) | (4) One Key Limitation |
| :--- | :--- | :--- | :--- |
| **(a) `chatbot.py`** | Early symbolic / scripted dialogue (1960s-style ELIZA pattern) | **Narrow AI** (really simple rule-based automation). It only matches lowercase substrings like `pridefc`, `ufc`, `wcw`, or `wwe` and returns canned text—it has zero understanding of conversation or topics outside that list. | Fails instantly on paraphrases, typos, or any topic not hard-coded into its `if/else` loop, falling back to a generic reply. |
| **(b) `router.py`** | Symbolic AI / expert systems (1970s–1980s `if–then` rules) | **Narrow AI**. It applies explicit keyword rules and forward chaining to do one job: assign a support ticket to a fixed category queue. | Brittle on shorthand and mixed keywords—missing words like `"billed"` or `"acct"` and producing a **53.33% overall error rate** (**66.67%** on short mobile messages). |
| **(c) `maze.py` / `search.py`** | Classic symbolic search (1950s–1960s state-space search) | **Narrow AI**. It explores a structured 2D grid of `(row, col)` states using fixed cardinal moves to find a path from start to goal, and cannot solve any task outside that graph representation. | Doesn't learn or adapt from experience; requires someone to manually define every state, wall, and move—and BFS memory grows quickly on huge maps. |
| **(d) `classifier.py` / `bayes.py`** | Statistical machine learning (1990s–2000s classic ML) | **Narrow AI**. Both models learn word patterns from labeled ticket data strictly to predict a category label (`Billing`, `Account`, `Technical`) and cannot reason or perform unrelated tasks. | Treats tickets as a "bag of words" with no true sense of context, sarcasm, or multi-step reasoning—still leaving **21.67%** errors on Bayes (**30.00%** on k-NN). |
| **(e) `hybrid.py`** | Modern applied AI / human-in-the-loop system (2010s–2020s engineering) | **Narrow AI**. Even though it chains rules, Bayes, and a confidence cutoff together to cut held-out error to **15.00%**, the entire pipeline still only sorts support tickets into predefined queues. | Still depends on frozen rules and training data—and with `total = errors + reviews` picking `cutoff=0.30`, it routed `0` uncertain tickets to human reviewers. |
| **(f) A modern LLM (like ChatGPT)** | Large Language Models / generative AI (2020s deep learning) | **General-purpose / broad narrow AI (still not true AGI)**. Unlike your ticket routers, it can write code, summarize reports, and draft emails across domains—yet it remains probabilistic next-token prediction without real-world agency or reliable reasoning. | Can hallucinate plausible-sounding falsehoods or make basic arithmetic slips confidently (like getting `17 + 28` wrong) because it predicts patterns rather than truly verifying facts. |
