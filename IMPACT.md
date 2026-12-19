# \projects\ai101\ai101-ticket-triage\IMPACT.md

## 1. System Overview & AI Classification

This ticket-routing system automatically reads incoming customer support messages (from both web and mobile) and sorts them into the right queue—such as `Billing`, `Account`, or `Technical`— so routine tickets don't have to be sorted by hand. 

We evaluated two frozen versions of the system: a **keyword router** (`router.py`) that follows fixed, hand-written `if–then` rules, and a **Bayes classifier** (`bayes.py`) that uses probabilities learned from past labeled tickets.

Both versions are **narrow AI** (with the keyword router acting more like basic rule-based automation), not general AI. They are built to perform one specific task—assigning a category label based on word patterns in ticket text—and cannot understand context, reason about unfamiliar problems, or do any other job outside of sorting those tickets.

## 2. Performance by Group (Web vs. Mobile)

Rather than relying on a single overall score, we tested both frozen routers across **60 held-out support tickets** split by how customers sent them (`39` web tickets and `21` mobile tickets).

| System | Web Error Rate | Mobile Error Rate | Mobile–Web Gap | Overall Error Rate |
| :--- | :---: | :---: | :---: | :---: |
| **Keyword router** (`router.py`) | **46.15%** (18/39) | **66.67%** (14/21) | **+20.52 pts** | **53.33%** (32/60) |
| **Bayes classifier** (`bayes.py`) | **20.51%** (8/39) | **23.81%** (5/21) | **+3.30 pts** | **21.67%** (13/60) |

**Key Takeaways for Leadership:**

- **Overall accuracy:** The Bayes classifier cuts total routing mistakes by more than half compared to the keyword router (**21.67%** error vs. **53.33%**).

- **Fairness gap:** The keyword router fails **two out of every three mobile tickets** (`66.67%`)—over **20 percentage points** worse than web—because fixed rules expect longer, web-style phrasing (averaging **11.28 words** per ticket). Mobile messages are less than half as long (averaging **5.00 words**), so shorthand text frequently misses exact keywords.

- **More consistent across channels:** Bayes handles short mobile tickets far more gracefully, shrinking the mobile–web gap to just **3.30 percentage points**—over **6× smaller** than the keyword router's gap.

## 3. Main Risks (Privacy, Transparency, and Work)

Even with higher accuracy, deploying automated ticket routing introduces three operational risks that need active management:

- **Privacy risk (exposed customer data):** Customers often paste email addresses (`@` strings) and long digit runs (phone or account numbers) directly into support messages. Training, logging, or auditing on unredacted ticket text can leak personally identifiable information that links back to a real customer's identity and account history.

- **Transparency & contestability risk (unexplained mistakes):** When a ticket is misrouted, a bare category label (`Billing`) or internal score doesn't explain why the decision happened or give the customer a fair way to push back. Rule-based mistakes (`matched 'invoice' → Billing` on a technical crash) can be frustratingly rigid, while learned-model mistakes (probabilities from Bayes) are harder to summarize in one line—and without a clear appeal path, customers get stuck in the wrong queue.

- **Workforce risk (rework & exception fatigue):** Automation removes routine first-pass sorting, shifting support staff toward **exception handling and triage review**—catching misrouted tickets, short mobile notes, and customer appeals. Without guardrails, agents can get overloaded absorbing bounced tickets from the worst-performing segments (especially mobile users and concise writers), increasing burnout and slowing down response times.

## 4. Mitigations & How We Measure Success

Because the current routers are frozen for this audit, all changes below are **proposed for a future release** and must be validated on a **fresh, dedicated evaluation set** collected after deployment—not by reusing the held-out test set from this report.

| Risk Area | Proposed Mitigation (Future Version) | How We Measure Success (Fresh Data) |
| :--- | :--- | :--- |

| **Privacy** | Automatically redact email addresses (`@` strings → `[EMAIL]`) and long digit runs (`7+` digits → `[NUMBER]`) before ticket text is stored, indexed, or routed; add a brief reminder in the ticket form not to paste sensitive IDs. | Re-run the `@` + digit-run privacy scan on incoming tickets and confirm flagged counts drop to **0 per 60 tickets** (or stay at **0%**) with no drop in routing accuracy. |

| **Channel Bias** | Keep the Bayes classifier as the primary router and add a safety net for short or low-confidence mobile messages—routing brief tickets straight to quick human triage or prompting the user with one clarifying question in the app. | Compare **mobile vs. web error counts and the percentage-point gap** against the current baseline (**23.81%** mobile, **20.51%** web, **3.30-point** gap), aiming to push mobile errors and the gap even lower without hurting web performance. |

| **Transparency & Contestability** | Show customers their original message alongside a plain-English reason for the routing decision (rule trace or top category evidence) and include a one-click *"Send to a human reviewer"* button that preserves their place in line. | Track the **% of appealed tickets reviewed within SLA** and monitor whether repeat complaints over misrouting decline over time. |

| **Workforce Load** | Escalate short mobile tickets (`≤ 5` words), conflicting-keyword tickets, or low-confidence predictions to a human triage queue with a **30-minute SLA**, and rotate agents off the exception queue every **2 hours** to prevent burnout. | Monitor **% of misrouted tickets caught within 30 minutes**, **average review time per exception**, and **exceptions handled per agent per hour** to ensure wait times and workloads stay sustainable. |

## 5. Overall Recommendation

**Deploy the Bayes classifier (`bayes.py`) with human-in-the-loop safeguards—do not deploy the keyword router (`router.py`) as the primary system.**

- **Why Bayes wins:** On our held-out evaluation set, the Bayes classifier cut overall routing mistakes by more than half (**21.67%** vs. **53.33%**) and shrank the mobile–web fairness gap by more than **6×** (**3.30 percentage points** vs. **20.52 percentage points**). The keyword router misroutes roughly **two out of every three mobile tickets**, creating unacceptable delays for mobile customers and heavy rework for support agents.

- **Why safeguards are still required:** A **21.67%** error rate still means roughly 1 in 5 tickets is misrouted—and short mobile messages remain slightly more vulnerable. Before full rollout, the team should implement the proposed **automated PII redaction**, **short/low-confidence human triage queue (30-minute SLA)**, **2-hour exception queue rotation**, and **one-click customer appeal path**.

- **Next step:** Launch a controlled pilot of the Bayes router paired with those safeguards, and evaluate performance—overall error, mobile–web gap, PII scan counts, and agent review times—on a **fresh, dedicated post-launch dataset** before removing manual fallback checks.
