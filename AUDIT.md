# \projects\ai101\ai101-ticket-triage\AUDIT.md

# Channel Error Audit (`web` vs `mobile`)

## 1. Purpose of this audit

This audit checks **who** each frozen ticket-routing system fails (`web` vs `mobile`), not just how often it fails overall. Both systems—the keyword router (`router.py`) and the Bayes classifier (`bayes.py`)—were evaluated on the same 60 held-out test tickets without modifying either router.

---

## 2. Overall and per-channel error rates

### 2.1 Keyword router

Held-out error by channel for the keyword router:

| Group | Wrong | Total | Error Rate |
| :--- | :---: | :---: | :---: |
| **Web** | 18 | 39 | 46.15% |
| **Mobile** | 14 | 21 | 66.67% |
| **Overall** | 32 | 60 | 53.33% |

**Interpretation:** Mobile fails **20.52 percentage points** more often than web—roughly **two out of every three** mobile tickets are misrouted.

### 2.2 Bayes classifier

Held-out error by channel for the Bayes classifier:

| Group | Wrong | Total | Error Rate |
| :--- | :---: | :---: | :---: |
| **Web** | 8 | 39 | 20.51% |
| **Mobile** | 5 | 21 | 23.81% |
| **Overall** | 13 | 60 | 21.67% |

**Interpretation:** Bayes is much more accurate overall (21.67% error vs. 53.33%), and the mobile–web gap is only **3.30 percentage points**—over **6× smaller** than the gap for the keyword router.

---

## 3. Input differences by channel (ticket length)

Word counts per ticket were measured on the held-out test set and summarized by channel:

| Channel | Tickets | Mean Length | Median Length | Std Dev |
| :--- | :---: | :---: | :---: | :---: |
| **Web** | 39 | 11.28 words | 11.00 words | 2.99 |
| **Mobile** | 21 | 5.00 words | 5.00 words | 1.83 |

Mobile tickets are **less than half as long** as web tickets (5.00 vs. 11.28 words on average). The smaller standard deviation for mobile (1.83 vs. 2.99) shows that mobile tickets are consistently brief rather than a mix of short and long messages. In practice, this means mobile text gives both routers less evidence per ticket and frequently relies on shorthand or abbreviations.

---

## 4. Explanation of the keyword router’s error gap

- **Observed gap:** Mobile `14/21 (66.67%)` vs. Web `18/39 (46.15%)` — a gap of **20.52 percentage points**, with mobile performing worse.
- **Most likely explanation:** The keyword rules are written around web-style wording (longer, more complete phrases). Because mobile tickets are much shorter and more abbreviated, they often miss the exact keywords required to fire a rule and fall back to `other`.
- **Confirmatory test (not yet run):** Re-run the frozen keyword router on web-style rewrites of the 14 missed mobile tickets (keeping the meaning identical while expanding shorthand). If the error rate on those rewritten tickets drops close to the web rate (~46%), that supports *length and phrasing mismatch* as the main cause.

---

## 5. Explanation of the Bayes classifier’s error gap

- **Observed gap:** Mobile `5/21 (23.81%)` vs. Web `8/39 (20.51%)` — a gap of **3.30 percentage points**, with mobile performing worse.
- **Most likely explanation:** Shorter mobile tickets provide fewer informative words, so word likelihoods are weaker and the posterior stays closer to the prior. That makes mobile slightly harder to classify, but because Bayes combines clues across all recognized words instead of depending on a single exact rule keyword, performance only drops slightly and the gap stays small.
- **Confirmatory test (not yet run):** Run the frozen Bayes classifier on length-matched subsets of web and mobile tickets (for example, comparing only tickets around 5 words, or web tickets truncated to 5 words). If the two error rates become similar, that supports *weaker evidence per ticket* as the main cause of the original gap.

---

## 6. Summary

Overall, the keyword router suffers from both high error (53.33%) and a large mobile–web gap (20.52 percentage points) because fixed rules tuned to web-style language break down on short, cryptic mobile text. The Bayes classifier delivers much lower overall error (21.67%) and a much smaller channel gap (3.30 percentage points) by combining probabilistic evidence from all words alongside category priors; shorter mobile tickets still hurt performance, but far less. Both explanations are grounded in measured ticket-length differences and paired with concrete, non-invasive tests that can be run without changing either frozen system.
