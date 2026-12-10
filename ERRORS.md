# \projects\ai101\ai101-ticket-triage\ERRORS.md

# Training Error Analysis

Baseline router (`router.py`) misses sampled from the `train` split (`140/240` total misses):

- **T005** (`expected=billing`, `predicted=other`): `"student discount code STUDY20 says it is invalid at checkout"` — **missing keyword** (`discount`, `code`, `checkout` are not in `BILLING_KEYWORDS`).
- **T006** (`expected=billing`, `predicted=other`): `"why did u take $10 not $8"` — **abbreviation / shorthand** (uses `$` and informal phrasing instead of words like `charged`).
- **T007** (`expected=billing`, `predicted=other`): `"pymt failed but $ left my acct"` — **abbreviation / shorthand** (`pymt`, `acct`, and `$` do not match `payment` or `account`).
- **T009** (`expected=billing`, `predicted=other`): `"code from ur email didnt work"` — **too generic / ambiguous text** (mentions a `code` without specifying whether it is a promo/billing code or a login verification code).
- **T011** (`expected=billing`, `predicted=other`): `"downgrade from Team to Pro... prorated credit"` — **unexpected wording** (describes plan and credit adjustments without using `refund` or `billing`).
- **T012** (`expected=technical`, `predicted=other`): `"export a note to PDF, the images are missing"` — **unexpected wording** (describes a specific feature malfunction without generic words like `bug` or `error`).
- **T017** (`expected=technical`, `predicted=other`): `"checkboxes keep unchecking"` — **unexpected wording** (describes a UI state defect using behavior words instead of `bug` or `broken`).
- **T018** (`expected=account`, `predicted=other`): `"still pending"` — **too generic / ambiguous text** (lacks any domain nouns to distinguish account review from payment or sync status).
- **T019** (`expected=billing`, `predicted=other`): `"got it thru app store, want $ back"` — **abbreviation / shorthand** (`thru` and `$ back` express a refund request without matching `refund`).
- **T020** (`expected=account`, `predicted=other`): `"not receiving the one-time sign-in code"` — **unexpected wording** (uses `sign-in` and `code` rather than `login` or `password`).

## Summary (10 Sampled Misses)

- **Unexpected wording:** 4 (`T011`, `T012`, `T017`, `T020`)
- **Abbreviation / shorthand:** 3 (`T006`, `T007`, `T019`)
- **Too generic / ambiguous text:** 2 (`T009`, `T018`)
- **Missing keyword:** 1 (`T005`) 

## Test Errors 

=============================== 
TICKET T009
=============================== 

Mae's recommendation: (billing)

"code from ur email didnt work"

+++++++++++++++++++++++++++++++ 
DIAGNOSIS
+++++++++++++++++++++++++++++++ 

Cause: Too generic / ambiguous text (could be billing or login/security).
Fixable? Probably not by a safe rule — if you route everything mentioning code or email to billing, you’ll misroute lots of login/security tickets. 

Agree (Not safely fixable) 

**********************************************
ADJUSTMENT
********************************************** 

Strong catch. "Code" and "email" overlap heavily with 2FA/login (account) and promo codes. 

=============================== 
TICKET T018
=============================== 

Mae's recommendation: (account)

"still pending" 

+++++++++++++++++++++++++++++++ 
DIAGNOSIS
+++++++++++++++++++++++++++++++ 

Cause: Too generic / ambiguous text (no clue if it’s account review, a payment, a sync job…).
Fixable? No, not reasonably — there’s no stable wording to hook onto.

Agree (Not fixable) 

**********************************************
ADJUSTMENT
********************************************** 

Without context, "pending" applies equally to payments (billing), uploads (technical), and verification (account). 

=============================== 
TICKET T022
=============================== 

Mae's recommendation: (billing)

"need proof of purchase for work" 

+++++++++++++++++++++++++++++++ 
DIAGNOSIS
+++++++++++++++++++++++++++++++ 

Cause: Unexpected wording for billing (no invoice, receipt, or billing words).
Fixable? I’d say yes, by adding a narrow billing rule for phrases like proof of purchase / receipt. That’s pretty specific and usually billing-ish.

Agree (Fixable) 

**********************************************
ADJUSTMENT
********************************************** 

"proof of purchase" and "receipt" are high-precision billing phrases with almost zero false-positive risk. 

=============================== 
TICKET T023
=============================== 

Mae's recommendation: (billing)
"my bank blocked u, try again pls" 

+++++++++++++++++++++++++++++++ 
DIAGNOSIS
+++++++++++++++++++++++++++++++ 

Cause: Unexpected wording around payment failure (talks about bank blocking instead of “payment failed”).
Fixable? Maybe yes, with a rule that catches “bank blocked” + money context; feels like a reasonably general pattern.

Slightly adjust 

**********************************************
ADJUSTMENT
********************************************** 

"bank" or "bank blocked" alone is already strongly tied to payment authorization — requiring extra "money context" might be too strict for terse mobile messages like this one. 

=============================== 
TICKET T026
=============================== 

Mae's recommendation: (billing)
"auto renew off?? still took it" 

+++++++++++++++++++++++++++++++ 
DIAGNOSIS
+++++++++++++++++++++++++++++++ 

Cause: Unexpected wording about subscription/renewal billing.
Fixable? Yes, something like detecting auto renew + verbs like took/charged is plausibly reusable.

Slightly adjust 

**********************************************
ADJUSTMENT
********************************************** 

Don't require "took" or "charged" alongside it — "auto renew" / "auto-renew" is almost always a billing/subscription topic on its own, and dropping the second condition catches more phrasing variants. 

=============================== 
TICKET T027
=============================== 

Mae's recommendation: (technical) 
"text overlapping on small screen" 

+++++++++++++++++++++++++++++++ 
DIAGNOSIS
+++++++++++++++++++++++++++++++ 

Cause: Unexpected wording for a UI bug (no “bug/error/broken”, but clearly a visual defect).
Fixable? Yes, “overlapping” + “screen” is a strong technical/ui pattern.

Agree (Fixable) 

**********************************************
ADJUSTMENT
********************************************** 

"overlapping" or "small screen" / UI layout terms reliably indicate a client-side rendering bug. 

=============================== 
TICKET T030
=============================== 

Mae's recommendation: (billing)
"Our finance team needs all invoices from January to June as PDFs." 

+++++++++++++++++++++++++++++++ 
DIAGNOSIS
+++++++++++++++++++++++++++++++ 

Cause: Missing keyword coverage (or maybe your invoice-related keywords are too narrow).
Fixable? Yes, very safely — “invoices” is clearly billing. 

Agree (Fixable) 

**********************************************
ADJUSTMENT
********************************************** 

Likely caused by matching singular "invoice" via exact word boundaries rather than substring/plural "invoices" (or "finance team"). 

=============================== 
TICKET T033
=============================== 

Mae's recommendation: (account)
"delete everything about me pls"

+++++++++++++++++++++++++++++++ 
DIAGNOSIS
+++++++++++++++++++++++++++++++ 

Cause: Unexpected wording for data/account deletion.
Fixable? Mostly yes, via a rule that catches “delete everything / delete my data/account” — pretty clearly account/privacy.

Agree (Fixable), with one guardrail  

**********************************************
ADJUSTMENT
********************************************** 

"delete everything" / "delete my account" works well, as long as it doesn't collide with deleting a single note/file (technical or other).

=============================== 
TICKET T035
=============================== 

Mae's recommendation: (billing)
"how do i stop paying"

+++++++++++++++++++++++++++++++ 
DIAGNOSIS
+++++++++++++++++++++++++++++++ 

Cause: Unexpected wording for cancel/stop subscription billing.
Fixable? Yes, “stop paying” is a good signal of wanting to end charges.

Agree (Fixable) 

**********************************************
ADJUSTMENT
********************************************** 

"stop paying" and "cancel subscription" map cleanly to billing.

=============================== 
TICKET T036
=============================== 

Mae's recommendation: (account)
"I want to change the name that appears when I share notes." 

+++++++++++++++++++++++++++++++ 
DIAGNOSIS
+++++++++++++++++++++++++++++++ 

Cause: Unexpected wording, but looks like a profile / display-name setting = account.
Fixable? Probably yes, with a rule for changing “name” / “display name” / “profile” in an account context. 

Adjust (Borderline / Risky) 

**********************************************
ADJUSTMENT
********************************************** 

Be careful here: "change the name" + "notes" could easily match renaming a note file (technical/other). You'd need a narrower phrase like "display name", "profile name", or "name that appears" rather than bare "name". 
