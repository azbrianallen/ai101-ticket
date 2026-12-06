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