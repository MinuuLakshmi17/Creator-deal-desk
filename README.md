# Creator Deal Desk

<p align="justify">Paste in a brand deal email. Get the terms, a score, and a suggested counter in seconds.</p>

<p align="justify">Creator Deal Desk reads a brand deal the way a creator would, only faster. It pulls the rate, the deliverables, the exclusivity, the usage rights, and the payment terms out of a messy email, scores the deal 0 to 100 against the creator's own rate card, flags every term that costs the creator money, and writes the counter to send back. It is built as a demo for the OVO Talent engineering internship. OVO is a creator marketing company that builds its own software to run it, so a tool that reads a deal and judges it is the work itself.</p>

## Why this exists

<p align="justify">Creators get deal offers as messy emails. Rates, deliverables, exclusivity, usage rights, and payment terms hide in paragraphs. A bad term is easy to miss: a rate below the creator's card, 90 days of exclusivity with no premium, paid ads usage with no uplift, payment in 60 days. Spotting those terms by hand is slow, and missing one costs real money. Creator Deal Desk turns that read into a verdict in seconds, with every point explained, so the creator decides with the numbers in front of them.</p>

## What it does

* Paste a brand deal email or brief.
* Extract the terms: brand, rate, deliverables, timeline, exclusivity, usage rights, payment terms.
* Score the deal 0 to 100 against the creator's rate card.
* Flag every term that hurts the creator, red for deal breakers, amber for watch outs.
* Suggest a counter: a rate, a shorter exclusivity, a usage uplift, faster payment, or a rush fee.
* Save scored deals to a history and compare offers side by side.
* Run the whole flow with one click using three seeded sample deals.

## How it works

Paste → Extract → Score → Flag → Counter

1. Paste the deal text, or load one of the three samples.
2. Deterministic rules pull the terms out of the text. No network calls, no external APIs, no model. Every rule is a plain pattern over the text you pasted.
3. The scoring engine scores the deal 0 to 100 against the rate card, with every point explained.
4. Flags call out the terms that hurt: red for deal breakers, amber for watch outs.
5. The counter is built from the same numbers, so every ask traces back to a line in the breakdown.
6. Save the deal, and compare it with other saved deals.

## The verdict

<p align="justify">Every analysis returns the same shape, so the result is easy to read, easy to copy, and easy to compare.</p>

* Terms: brand, rate, deliverables, timeline, exclusivity, usage, payment, rush fee.
* Score: a number 0 to 100, with a breakdown that explains every point.
* Flags: red and amber, each naming the exact term that triggered it.
* Counter: the ask, written out, or "This deal is strong. Accept as offered."
* Summary: a plain text summary you can copy and send.
* Card value: what the deliverables are worth on the rate card.

## How the score works

<p align="justify">The score is 0 to 100. The weights add to 100: Rate 40, Exclusivity 20, Usage rights 15, Payment 15, Timeline 10. Every point is explained in the breakdown, and every flag and counter follows from the same numbers.</p>

| Category | Points | What earns them |
|---|---|---|
| Rate vs card | 40 | Offer at or above the card value earns 40. Below the card, points fall in proportion to the gap. If no rate or no deliverables are found, the rate earns 20 and the app flags that it could not be verified. |
| Exclusivity | 20 | No exclusivity earns 20. 30 days or less earns 20. 31 to 90 days earns 15 with a premium and 10 without, flagged amber. Over 90 days earns 10 with a premium and 0 without, flagged red. Exclusivity with no stated length earns 10, flagged amber. |
| Usage rights | 15 | Organic use only earns 15. Paid ads usage with an uplift earns 15. Paid ads usage with no uplift earns 0, flagged red. No usage terms found earns 15, assumed organic. |
| Payment | 15 | Net 30 or faster earns 15. Net 31 to 59 earns 10, flagged amber. Net 60 or slower earns 5, flagged amber. No payment terms found earns 10, flagged amber. |
| Timeline | 10 | 7 days or more earns 10. Under 7 days earns 10 with a rush fee and 5 without, flagged amber. No deadline found earns 10. |

## The counter

<p align="justify">The counter is built from the same numbers as the score, so every ask traces back to a line in the breakdown.</p>

* Rate below the card: ask the card value for these deliverables, rounded up to the nearest 50.
* Exclusivity over 30 days with no premium: limit exclusivity to 30 days or add a 25 percent exclusivity premium.
* Paid ads usage with no uplift: add a 30 percent usage uplift for paid ads, or limit use to organic only.
* Payment net 60 or slower: ask for net 30 payment.
* Deadline under 7 days with no rush fee: ask for a 25 percent rush fee or a later deadline.
* Nothing to fix: "This deal is strong. Accept as offered."

## Try it in 30 seconds

<p align="justify">Three seeded sample deals ship with the app, so the demo never depends on typing. Load any one with a single click. Scores below are measured with the default rate card.</p>

| Sample | Score | What the verdict says |
|---|---|---|
| Glow Skincare, a strong deal | 95 out of 100 | Rate 40 out of 40, exclusivity 15 out of 20 with a premium paid, everything else full, no flags, and the counter says accept as offered |
| FitFuel, a below card rate | 72 out of 100 | Everything full except rate, 12 out of 40, with the counter asking $2,000, the card value |
| NovaTech, bad exclusivity and usage terms | 50 out of 100 | Rate 40 out of 40, but exclusivity 0 out of 20 and usage 0 out of 15, two red flags and two amber flags, with a counter that asks for a shorter exclusivity or a premium, a usage uplift, net 30 payment, and a rush fee or a later deadline |

<p align="justify">The three samples show the range: a strong deal, a cheap deal, and a deal with bad terms. A copied summary looks like this, from the FitFuel sample:</p>

```
Deal: FitFuel
Score: 72 out of 100
Offer: $600 vs card value $2,000
Deliverables: 1 reel, 1 video
Exclusivity: none
Usage: organic
Payment: net 30
Flags:
  AMBER: Rate is below the card value.
Suggested counter: Ask $2,000, the card value for these deliverables.
```

## Your rate card

<p align="justify">The score compares each offer against your rates, so the card is yours to set. The defaults below are editable demo placeholders, not claims about any creator.</p>

| Format | Default rate |
|---|---:|
| Reel | $800 |
| Story | $300 |
| Post | $500 |
| Video | $1,200 |
| CPM baseline | $25 |

<p align="justify">Edit the card in the app, in the rate card editor, or with PUT /api/ratecard. The card is stored in SQLite with the saved deals. The CPM baseline is stored on the card and shown in the editor. The current scoring uses the per format rates.</p>

## How extraction works

<p align="justify">Extraction is deterministic rules, not a model. Every rule is a plain pattern over the text you pasted. Nothing leaves the machine, no network calls, no external APIs.</p>

* Brand: a "Brand:" label, a sender introduction such as "I am Sarah from Glow Skincare", or a partner request.
* Rate: dollar amounts in the text, preferring the amount near a word like rate, budget, offer, pay, payment, compensation, fee, flat, total, or price. If no keyword is near any amount, the largest amount wins.
* Deliverables: counts such as "2 reels" or "a reel", and bare mentions such as "reels" count as one. TikTok and Shorts count as video.
* Timeline: "due in N days", "within N days", a turnaround, a "by" date, or a deadline with a number of days.
* Exclusivity: a length in days or months, and whether a premium is paid for it, such as an exclusivity fee.
* Usage: paid if the text mentions paid ads, paid media, whitelisting, spark ads, boosted posts, or paid usage. Organic if it says organic only or organic use. An uplift is spotted from a usage fee, a usage uplift, or a percentage uplift for usage.
* Payment: "net N", upfront, on delivery, or "within N days of" a date.
* Rush fee: spotted from "rush fee", "rush rate", or "expedited fee".

## API reference

<p align="justify">Every endpoint is JSON in and JSON out, except the single page app at the root. Errors are JSON too, with a "detail" message.</p>

| Method | Path | What it does |
|---|---|---|
| GET | /api/health | Liveness check, returns {"status": "ok"} |
| GET | /api/ratecard | The current rate card |
| PUT | /api/ratecard | Set the card. Body: reel, story, post, video, cpm. Returns the saved card. 400 if any value is below 0. |
| POST | /api/analyze | Analyze pasted text. Body: {"text": "..."}. Returns terms, score, breakdown, flags, counter, summary, card value, and rate card. 400 if the text is blank. |
| POST | /api/deals | Analyze and save a deal. Returns the analysis plus the new deal id. 400 if the text is blank. |
| GET | /api/deals | Saved deals, newest first: id, brand, score, summary, and the time each was saved. |
| GET | /api/deals/{deal_id} | One saved deal, with the original text and the extracted terms. 404 if not found. |
| DELETE | /api/deals/{deal_id} | Delete a saved deal. Returns {"deleted": true}. 404 if not found. |
| GET | /api/compare?ids=1,2 | The listed deals in order, for a side by side view. 400 if the ids are not numbers. 404 if any id is missing. |
| GET | /api/samples | The three seeded samples, with id, title, and text. |
| GET | / | The single page app. |
| GET | /static | The frontend files. |

<p align="justify">Example response, POST /api/analyze with the FitFuel sample:</p>

```json
{
  "terms": {
    "brand": "FitFuel",
    "rate": 600.0,
    "deliverables": [{"format": "reel", "count": 1}, {"format": "video", "count": 1}],
    "timeline": {"days": 10, "date": null},
    "exclusivity": {"present": false, "days": 0, "premium": false},
    "usage": {"type": "organic", "uplift": false},
    "payment": {"terms": "net 30", "days": 30},
    "rush_fee": false
  },
  "score": 72,
  "breakdown": [
    {"label": "Rate vs card", "points": 12, "max": 40, "note": "Offer $600 is below the card value $2,000."},
    {"label": "Exclusivity", "points": 20, "max": 20, "note": "No exclusivity asked for."},
    {"label": "Usage rights", "points": 15, "max": 15, "note": "Organic use only."},
    {"label": "Payment", "points": 15, "max": 15, "note": "Payment is net 30."},
    {"label": "Timeline", "points": 10, "max": 10, "note": "Deliverables due in 10 days."}
  ],
  "flags": [{"level": "amber", "text": "Rate is below the card value."}],
  "counter": "Ask $2,000, the card value for these deliverables.",
  "summary": "Deal: FitFuel\nScore: 72 out of 100\nOffer: $600 vs card value $2,000\nDeliverables: 1 reel, 1 video\nExclusivity: none\nUsage: organic\nPayment: net 30\nFlags:\n  AMBER: Rate is below the card value.\nSuggested counter: Ask $2,000, the card value for these deliverables.",
  "card_value": 2000.0,
  "ratecard": {"reel": 800.0, "story": 300.0, "post": 500.0, "video": 1200.0, "cpm": 25.0}
}
```

## Stack

* Backend: Python 3.12, FastAPI, SQLite.
* Frontend: plain HTML and JavaScript, one page, no build step.
* Extraction: deterministic rules first, LLM later.
* Tests: pytest.

## Run it locally

<p align="justify">Prerequisites: Python 3.12.</p>

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --reload
```

<p align="justify">Open http://127.0.0.1:8000 in a browser. The single page app loads at the root. The database file is created on first run at data/deals.db, and it is gitignored. Set CREATOR_DEAL_DESK_DB to point the app at a different SQLite file.</p>

## Tests

<p align="justify">The suite is pytest, in tests/. Run it from the repo root:</p>

```bash
.venv/bin/python -m pytest
```

<p align="justify">15 tests pass: 7 for the API, 4 for extraction, 4 for scoring. Run time is under a second.</p>

## Project structure

```
creator-deal-desk/
  README.md
  requirements.txt
  .gitignore
  app/
    __init__.py
    main.py
    extract.py
    score.py
    ratecard.py
  data/
    samples/
      good_glow.txt
      low_rate_fitfuel.txt
      bad_terms_novatech.txt
    deals.db
  static/
    index.html
  tests/
    __init__.py
    test_api.py
    test_extract.py
    test_score.py
```

<p align="justify">data/deals.db is created on first run and is gitignored, so it never goes to GitHub. The virtual environment and the pytest cache are gitignored too.</p>

## Known limitations

<p align="justify">The extraction is deterministic rules, so it reads patterns, not meaning. The limits below are on record so nobody is surprised by them.</p>

* The CPM baseline is stored on the card but the current scoring uses the per format rates.
* No model yet. Free form emails outside the rule patterns may extract poorly. LLM extraction is a stretch goal.
* One SQLite file holds the rate card and every saved deal. That is fine for a demo, not built for many users at once.
* On the Render free tier the disk is ephemeral, so saved deal history resets when the service restarts. There is no login, which is fine for a demo.
* The default rate card values are demo placeholders, not claims about any creator.
* The app judges the terms in the text. It is a demo aid, not legal or financial advice.

## Roadmap

* LLM extraction for free form emails.
* Brand fit check using past deals and audience overlap.
* Counter email draft.
* Export the summary as PDF.

## Demo

<p align="justify">The 2 minute demo plan: 0 to 20 seconds, what it is, paste a deal and get a verdict. 20 to 60 seconds, paste a sample brand email and watch the terms appear. 60 to 100 seconds, the score and the flags, one red flag explained. 100 to 120 seconds, the suggested counter and the saved deal. Live demo: [creator-deal-desk.onrender.com](https://creator-deal-desk.onrender.com)</p>
