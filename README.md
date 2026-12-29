# How to rate algorithmic progress

When someone makes an algorithm faster, what can the next researcher build on? Imagine handing them the idea, the program that runs it and a proof they can check together. They can change the workload, ask which guarantee still holds and see where the saving came from.

SPDX-License-Identifier: MIT-0

**Truth without trust.** Which artifact does the proof cover, and what remains trusted?

**Real-world deployment fitness.** Who pays for transmission, storage and verification?

**Cumulative, reusable science.** Which lemma and experiment survive a change of workload?

**Honest attribution of progress.** What was held fixed when the result improved?

- **Structural and algebraic invention.** Which saving survives a change of implementation?
- **Model fidelity and security-boundary integrity.** Which guarantees and charges travel with the result?
- **Composable proof architecture.** What can a second proof import unchanged?
- **Multi-regime trade-off mastery.** Which consumer would choose each point?
- **Asymptotic-to-finite scaling coherence.** Where does the growth claim become useful?
- **Systems and hardware realization craft.** What changed on the same machine at fixed abstract work?

[Read the monograph](docs/how-to-rate.md). [Part I](docs/how-to-rate.md#part-i--the-shared-vision-and-four-common-goals) sets out four shared goals. [Part II](docs/how-to-rate.md#part-ii--six-core-concepts-the-community-wants-to-shine-in) introduces six concepts for judging progress. [Part III](docs/how-to-rate.md#part-iii--how-narrow-measurement-sticks-drift-into-micro-golf) shows how narrow measurements can distort incentives. [Part IV](docs/how-to-rate.md#part-iv--the-rating-and-attribution-calculus-in-service-of-the-vision) develops a calculus for rating results and assigning credit. [Seven case studies](docs/how-to-rate.md#seven-case-studies) apply these ideas to pinned revisions of Layr-Labs repositories.

Use `frontier` to compare eligible entries under named budgets. The book includes two frontier decompositions, a four-rule benchmark recipe and plain-language statements of all 28 Lean 4 theorems proved using only `Init`.

## Try it offline

With the pure-stdlib CLI installed, read the six questions, inspect the evidence, audit a small manifest from standard input and run the arithmetic check.

```sh
how-to-rate concepts
how-to-rate cases
echo '{"schemaVersion":1,"name":"sample","direction":"-"}' | how-to-rate audit -
how-to-rate self-check
```

`concepts` returns a JSON array of six concepts. `cases` returns a JSON array of seven cases. Each case record includes a `concepts` array of identifiers. The sample declares a single minimizing track with no description to trigger a finding. Empty findings leave the quality of the evidence open. The final command prints `{"ok":true}`.

From a checkout with Python 3.11 or later substitute `python -m how_to_rate` for `how-to-rate`. The [proofs](lean/README.md) check abstract order and savings results. Python execution and benchmark artifacts require their own checks. See [reproduction instructions](CONTRIBUTING.md#reproduce-the-checks).

## Explore the atlas

The Git checkout holds 61 original 1248 × 832 `.jpg` masters covering 28 [story plates](docs/visual-story-ledger.md), 19 [character and instrument sheets](models/README.md) and 14 [prop blueprints](props/README.md). The [scene guide](scenes/README.md) sets the stage and the [ambient dressing guide](clutter/README.md) keeps the counts legible. Install `cwebp` or ImageMagick (`magick` or `convert`) for atlas publication. The build renders the plates as WebP and places a visible `<div class="math-ledger">` beside each illustration to explain its formula and counts.

Run `python scripts/build_pages.py --output-dir _site` and open `_site/index.html`. Keep the six HTML files together with their assets. The alias `--out-dir` works with the same destination. For a single portable copy run `python scripts/build_pages.py --standalone-file atlas.html` and open `atlas.html` offline.

Explore six chapters illustrated with 28 watercolor plates (1248x832 pixels each). Cali holds a different tool in each chapter and guides you through six interactive laboratories. Adjust a budget to see who fits, magnify the difference between exact and reported values, then move through the waterfall to see who earns credit. Read the Agent Scout Atlas in the inline HTML comments for the heading map, cases, evidence and theorem inventory.

Use the illustrated [model sheets](models/README.md) to identify Cali’s tools in each scene. The 19 canonical character and prop sheets measure 1248 × 832 pixels each. The sidebar repeats the chapter and concept icons and highlights the section you’re reading.

To read a separate Markdown file, run `python scripts/build_pages.py --input-md notes.md --output-dir reading`. Open `reading/index.html` for local contents and equations. This mode needs only the compiler and your input.
