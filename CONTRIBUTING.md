# Contributing to `how-to-rate`

SPDX-License-Identifier: MIT-0

This repository develops a formal, exact-arithmetic measurement and rating framework for cryptographic, formal-verification, and algorithmic benchmarks. All original code, proofs, and documentation are dedicated under MIT-0.

## Verification

Contributions pass the pure-stdlib Python unit and manifest-audit suite, strict `mypy` checks with no missing-import suppressions, the `Init`-only Lean 4 build and axiom audit, offline wheel installation, and the standalone HTML5+MathML monograph build.

## Style and hygiene

Use single-line unwrapped Markdown paragraphs, list items, and table rows outside fenced blocks, plain natural prose without multi-part internal labels, explicit UTC timestamps ending in `Z` on empirical snapshots, and constructive engineering arguments grounded in reproducible sources.

## Reproduce the checks

On a provisioned Linux checkout with Python 3.11 or later, the pinned Lean toolchain, strict type checker and wheel prerequisites installed, run `python scripts/gate.py` at the root. Keep the JSON step records alongside diagnostics. The gate uses local dependencies and stops at the first failing step.

For a publication change run `python -m unittest discover -s tests -p test_pages_build.py` and `python scripts/build_pages.py --output-dir _site`. Open `_site/index.html` offline, navigate by keyboard and compare the equations and table headers with the source. Use `--input-md PATH` to build an independent document and `--out-dir` as an output alias.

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
