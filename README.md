# How to rate a benchmark result

Two cycles and six bytes have the same product as three cycles and four bytes. Only the second result fits a five-byte packet. Keep both coordinates when you publish a score.

SPDX-License-Identifier: MIT-0

[Read the book](docs/how-to-rate.md) · [Inspect the proofs](lean/README.md) · [Contribute](CONTRIBUTING.md)

## Try it offline

From the checkout with Python 3.11 or later, run the exact arithmetic examples, inspect the five evidence records and build a self-contained reading copy.

```sh
python -m how_to_rate self-check
python -m how_to_rate cases
python scripts/build_pages.py --output-dir _site
```

Open `_site/index.html` in a browser. To inspect a captured Yukon manifest, run `python -m how_to_rate audit manifest.json` or pipe the same JSON into `python -m how_to_rate audit -`. Findings identify checks to perform before interpreting a ranking.

## Read a claim

Start with the workload and eligibility conditions. Keep the exact resource vector alongside the score. Use the book's signed intervention table to separate measured changes from hypotheses about their cause.
