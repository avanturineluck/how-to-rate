# Contributing to `how-to-rate`

SPDX-License-Identifier: MIT-0

This repository develops a formal, exact-arithmetic measurement and rating framework for cryptographic, formal-verification, and algorithmic benchmarks. All original code, proofs, images, and documentation are dedicated under MIT-0.

## Verification

Contributions pass the pure-stdlib Python unit and manifest-audit suite, strict `mypy` checks with no missing-import suppressions, the `Init`-only Lean 4 build and axiom audit, offline wheel installation, and offline directory and single-file HTML5+MathML builds.

## Style and hygiene

Use single-line unwrapped Markdown paragraphs, list items, and table rows outside fenced blocks, plain natural prose without multi-part internal labels, explicit UTC timestamps ending in `Z` on empirical snapshots, and constructive engineering arguments grounded in reproducible sources.

## Reproduce the checks

On a provisioned Linux checkout with Python 3.11 or later, the pinned Lean toolchain, strict type checker and wheel prerequisites installed, run `python scripts/gate.py` at the root. Keep the JSON step records alongside diagnostics. The gate uses local dependencies and stops at the first failing step.

Before running the publication checks, install `cwebp` or ImageMagick (`magick` or `convert`). Compare the 28 WebP illustrations with their JPEG masters and check the counts against the [picture ledger](docs/visual-story-ledger.md).

Audit each master against the formula and count each object once. Check seams against planks, cells against vertices and magnified details against their originals. Treat perspective as schematic. Compare the alt text, caption, visible ledger and Scout entry in both editions.

For publication changes run `python -m unittest discover -s tests -p test_pages_build.py`, then build with `python scripts/build_pages.py --output-dir _site` and `python scripts/build_pages.py --standalone-file atlas.html`. Use `--out-dir` as a directory alias. Try `python scripts/build_pages.py --input-md notes.md --out-dir reading` with the compiler and a Markdown fixture alone. Check that the independent index has local contents and no atlas controls.

The five checks cover unit tests and manifest audits, strict type analysis, kernel builds and axiom reports, offline wheel installation, and publication. The last check compares the six documents and twenty-eight 1248x832 WebP plates (including the home delivery-box picture story, the Vision pipeline plate `pipeline-at-sea.webp`, the Calculus feature image `calculus-nautilus-chambers.webp`, the four-stage Calculus pipeline picture story and the seven case-dossier illustrations) with the single-file edition, verifies content security hashes, follows fragments across chapters and checks the Agent Scout Atlas against headings and illustrations.

Compare Cali’s tool in each scene with the 19 canonical 1248 × 832 character and prop [model sheets](models/README.md). In both editions, follow the chapter and section icons in the sidebar and check that the highlight follows the text as you scroll between sections and switch chapters.

Open both editions offline at phone and desktop widths. Check that Cali holds a compass, spyglass, spanner, putter, calipers and gavel in chapter order. With reduced motion off and on, hover over links and focus them with Tab. Check that links animate only when motion is enabled. Tab through the contents, chapter cards and Cali’s controls. Cycle through all four prompts in each chapter and check that the counter advances and wraps to one. Enable reduced motion and check that the prompts still cycle while Cali stays still. Follow the three-stop chapter jump strip on each of the five non-Calculus chapters and the four-stage pipeline rail on Calculus. Use the small close button to hide Cali’s question box and check that Cali stays in the exact same spot on the left. Reopen the box on the left by clicking Cali, then repeat with Enter and Space. Follow deep links twice, use Back and Forward, then try a malformed fragment. Change chapters and return to check that the controls retain their values. Inspect the console for policy errors and the network panel for unexpected requests.

Check the prism, lighthouse, atelier, cliff, calipers and balance chapter icons alongside the network, shield, crystals, cube, nautilus and gear concept icons and their chapter colors in both offline editions. At phone and desktop widths use Tab, Space, Enter and arrow keys throughout each laboratory, repeat with a pointer and check that Reset restores the opening example and that focus stays visible.

Drag the brass budget corner, inspect a candidate, place a custom point and compare all five presets under each lens. Send a sound claim, inject each fault and lower the receiver cap. Drag both scaling cutoffs through the crossover and inspect the three-way tie at 128. Compare both views of all four loupe fixtures, changing the grid and nudging across a midpoint. Step through the waterfall, induce companion drift, switch charts and reverse the count and price order at a fixed stage. Read each of the five Yukon previews, change the scalar objectives and check that marking evidence leaves the manifest findings intact.

Enable reduced motion and repeat the packet and drag checks. Print preview all six chapters with Cali open and tucked. Disable JavaScript, reload both editions offline and check continuous reading, visible initial results, diagrams and manifest text. Compare equations and column headers with the book.

## Writing for the compiler

Use ATX headings, simple pipe tables with a header row, flat lists, emphasis, backtick spans and fenced examples. Use fragments, relative links or HTTPS. Write inline math between single dollars and display math between double dollars. Group multi-token arguments in braces. Use Unicode for additional symbols.

Keep published headings stable because their text determines bookmarks. Link claims to immutable source revisions and date issue snapshots separately. Keep every paragraph, list item and table row on one physical line outside fences.

GitHub removes the em dash and converts each adjacent space into a hyphen, so `Part I — The` begins `part-i--the`. The standalone compiler collapses that separator run to one hyphen, giving `part-i-the`. Use the GitHub spelling in links between repository files.

| Syntax | Meaning |
| --- | --- |
| `> text` | One nonempty quoted line at column zero becomes a callout paragraph with inline markup. Consecutive quoted lines share a blockquote. A blank or unquoted line ends it. |
| Three or more matching backticks on one line around code | An inline code span may start at column zero. A backtick fence opener cannot contain another backtick after its opening run. |

| Commands | Meaning |
| --- | --- |
| `\frac{a}{b}`, `\sqrt{x}`, `\text{two words}` | Fraction, square root and literal text with nonbreaking spaces |
| `_`, `^`, `\sum`, `\max`, `\log` | Scripts in either order, summation and named operators |
| `\le`, `\leq`, `\ge`, `\geq`, `\ne`, `\neq`, `\iff`, `\preceq` | Comparisons and equivalence |
| `\times`, `\cdot`, `\pm`, `\in`, `\subseteq`, `\to`, `\infty`, `\forall`, `\exists` | Arithmetic, sets, limits and quantifiers |
| `\alpha`, `\beta`, `\gamma`, `\delta`, `\epsilon`, `\theta`, `\lambda`, `\mu`, `\pi`, `\rho`, `\sigma`, `\phi`, `\omega` | Lowercase Greek |
| `\Gamma`, `\Delta`, `\Theta`, `\Lambda`, `\Pi`, `\Sigma`, `\Phi`, `\Omega` | Uppercase Greek |

For a new empirical claim include the revision, capture instant, raw fields, expected comparison and limits of the observation. Configure Pages to use GitHub Actions before publishing. Replace version tags with verified immutable action revisions at publication.
