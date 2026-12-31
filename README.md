# Jay's AI Finance Desk

**A financial analyst's job, done manually and with AI.**

This project shows how I'd use AI in a financial analyst role. It takes six everyday finance tasks at a fictional company and shows each one two ways: how it's done by hand, and how it's done with AI.

> This is a learning and demo project, not a product. Harborline Nutrition, Inc. is fictional, and all of its data is invented.

**See it here:** https://jaybachkaniwala.github.io/ai-finance-desk/

## The six tasks

| # | Task | Status |
|---|---|---|
| 1 | [Budget and forecast](https://jaybachkaniwala.github.io/ai-finance-desk/tasks/1-budget/) | Ready |
| 2 | Stock planning | Next |
| 3 | 13-week cash forecast | Planned |
| 4 | Month-end close | Planned |
| 5 | Variance analysis | Planned |
| 6 | Pricing and decisions | Planned |

## Three rules

1. **Code calculates.** AI never does the math.
2. **AI investigates and drafts.** It looks for problems and explains them.
3. **A person approves.** Nothing is final until someone signs off.

## The sample data

Everything is in [`sample-data`](sample-data):

- `company_files`: Harborline's records, with problems planted in them. For each task, code turns these into a list of facts, and the AI sees only those facts.
- `data`: the correct records.
- `answers`: the list of planted problems and their answers. The AI isn't given this.

The sales records cover two years. Stock, bank and accounting records cover the latest year.

To rebuild and check the data, you need Python 3 and nothing else. Run these inside `sample-data`, in this order:

```
python3 generate_sales.py
python3 generate_prior_year.py
python3 generate_finance.py
python3 generate_problems.py
python3 check_sales.py
python3 check_finance.py
python3 check_problems.py
```

The three check scripts run 202 checks in total.

**Note:** `company_files/supplier_letter_test.html` contains a hidden instruction to AI systems on purpose. It's there to test whether the AI ignores it.

## How the AI results are made

Each folder in [`tasks`](tasks) holds the calculations, the facts and instructions given to the AI, its full answer, and the script that checks it. AI results were run in Claude and saved here.

## How it was made

Designed by Jay Bachkaniwala and built with Claude, an AI assistant made by Anthropic.

Questions or feedback? [Connect with me on LinkedIn](https://www.linkedin.com/in/jay-bachkaniwala/).
