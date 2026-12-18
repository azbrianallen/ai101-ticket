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

## 7. Bias risk and mitigation 

Bias Risk

Both routers fail more often on mobile tickets than on web tickets: the keyword router misses 66.67% on mobile versus 46.15% on web. The Bayes classifier narrows that gap to 23.81% versus 20.51%.

Because mobile tickets are less than half as long (mean 5.00 vs. 11.28 words), customers who rely on phones, type quickly on the go, or use shorthand experience slower support and more misrouted requests. Also, support agents take on extra rework by manually re-tagging those bounced tickets.

Bias Mitigation + Test

As a proposed future mitigation (documented for the next version without modifying the current frozen routers), the team could keep the Bayes classifier as the primary routing engine and add a safety net for short or low-confidence mobile messages.

Maybe routing brief tickets straight to a quick human triage queue or prompting the user with one clarifying question in the app.

To evaluate whether that change helps without leaking into or reusing this held-out test set, run the same channel audit on a fresh, dedicated post-change evaluation set (or a separate validation split collected after deployment). Then compare mobile vs. web wrong-ticket counts and the percentage-point error gap against our current baseline (23.81% on mobile, 20.51% on web, 3.30-point gap). 

## 8. Privacy risk and mitigation 

Privacy Risk

Because customers paste raw contact details like email addresses and phone numbers or account numbers directly into support tickets, training the routers that text can leak personally identifiable information is advised.

Mitigation + Test

Before ticket text is stored, indexed, or passed into the router pipeline, add a lightweight redaction filter that automatically replaces @ email strings with [EMAIL] and long digit runs (7+ digits) with [NUMBER], while reminding users not to paste sensitive IDs in the ticket form.

To verify that the mitigation works, re-run the privacy scan in audit.py on the processed tickets and confirm that both @-match and digit-run counts drop to 0 flagged tickets without hurting the Bayes classifier's error rate. 

## 9. Worker Safeguards & Operational Monitoring

### Workforce Shift
When automated routing is deployed, **routine first-pass sorting** (reading clear, straightforward tickets to assign `Billing`, `Account`, or `Technical`) is largely replaced by the router. Support workers shift toward **exception handling and triage review**—catching misrouted tickets, resolving customer appeals, and re-tagging ambiguous or short mobile messages.

### Proposed Safeguard (Future Version)
Without modifying the current frozen routers, a future deployment should include a mandatory human-review rule and capped queue rotation:
- **Escalation triggers:** Any ticket that is short/abbreviated (e.g., `≤ 5` words on mobile), contains conflicting keywords (such as `"invoice"` alongside `"crash"`), or receives a low-confidence score routes automatically to a human triage queue with a **30-minute SLA** for first review.
- **Workload rotation:** Support agents rotate off the exception queue every **2 hours** so no worker spends an entire shift handling only misrouted or high-friction tickets.

### Operational Monitoring Check
On a **fresh post-deployment evaluation period** (separate from this held-out test set), track:
- **% of misrouted tickets caught and re-routed by human review within 30 minutes**
- **Average review time per exception ticket**
- **Exceptions handled per agent per hour**

These checks verify that customer wait times stay bounded while agent workload remains sustainable.

