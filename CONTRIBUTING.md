# Contributing to `how-to-rate`

SPDX-License-Identifier: MIT-0

**Where can I report a fault or suggest a change?** [Public issues](https://github.com/avanturineluck/how-to-rate/issues) are visible to everyone. Formal external intake remains undecided. There is no triage commitment.

**What should I include?** Give the commit hash on `main`, operating system, versions of Python (3.11+), Lean (4.33.1) and the WebP encoder, the shortest reproduction command and its output. For an illustration, give the master `.jpg` path and the expected and observed counts.

**What if posting it could put someone at risk?** Keep the details private if publication could endanger a person or system. This guide names no private disclosure channel. Withhold the details until it specifies one.

**What happens next?** The review cadence and response schedule remain undecided.

**Do you take code, and on what terms?** External contribution intake remains undecided. All code, proofs, studio masters and documents are published under MIT-0. Any accepted change enters under MIT-0.

**What can I count on if I use another system?** Verification covers Linux with Python 3.11+ and its standard library, Lean 4.33.1 with only Init and local modules, `cwebp` or ImageMagick (`magick` or `convert`) and offline HTML5 browsers with MathML. Support commitments elsewhere remain undecided.

Changes go to `main`. Every published commit on `main` is OpenPGP-signed.

## Reproduce the checks

On a provisioned Linux checkout with Python 3.11 or later, the pinned Lean toolchain, strict type checker and wheel prerequisites installed, run `python scripts/gate.py` at the root. Keep the JSON step records alongside diagnostics. The gate uses local dependencies and stops at the first failing step.

Before running the publication checks, install `cwebp` or ImageMagick (`magick` or `convert`). Compare the 28 WebP illustrations with their JPEG masters and check the counts against the [picture ledger](docs/visual-story-ledger.md).

For publication changes run `python -m unittest discover -s tests -p test_pages_build.py`, then build with `python scripts/build_pages.py --output-dir _site` and `python scripts/build_pages.py --standalone-file atlas.html`. Use `--out-dir` as a directory alias. Try `python scripts/build_pages.py --input-md notes.md --out-dir reading` with the compiler and a Markdown fixture alone. Check that the independent index has local contents and no atlas controls.

The five checks cover unit tests and manifest audits, strict type analysis, kernel builds and axiom reports, offline wheel installation, and publication. The last check compares the six documents and twenty-eight 1248x832 WebP plates (including the home delivery-box picture story, the Vision pipeline plate `pipeline-at-sea.webp`, the Calculus feature image `calculus-nautilus-chambers.webp`, the four-stage Calculus pipeline picture story and the seven case-dossier illustrations) with the single-file edition, verifies content security hashes, follows fragments across chapters and checks the Agent Scout Atlas against headings and illustrations.

## Audit the illustrations

Start with the 28 [story plates](docs/visual-story-ledger.md) in `docs/assets/`. Check each formula against the objects and compare the alt text, caption, expandable `<details class="math-ledger">` ledger and Scout entry in each chapter and the portable edition. The 45 reference sheets and 28 plates total 73 JPEG masters at 1248 × 832 pixels.

- Compare Cali’s proportions with [Cali](models/README.md) and the grip with each of the 18 [instruments](instruments/README.md).
- Match the eight [drawings](drawings/README.md) to their physical counterparts. Count the archive shelves independently of the miniature dots.
- Use the 18 [props](props/README.md) to distinguish planks from seams, cells from vertices and magnified pins from extra objects. Count 27 lattice nodes and 54 segments in the case.
- Check [scenes](scenes/README.md) for occlusion and [clutter](clutter/README.md) for details that might look like extra tokens.

In both editions, follow the chapter and section icons in the sidebar and check that the highlight follows the text as you scroll between sections and switch chapters.

Open both editions offline at phone and desktop widths. Check that Cali holds a compass, spyglass, spanner, putter, calipers and gavel in chapter order. With reduced motion off and on, hover over links and focus them with Tab. Check that links animate only when motion is enabled. Tab through the contents, chapter cards and Cali’s controls. Cycle through all four prompts in each chapter and check that the counter advances and wraps to one. Enable reduced motion and check that the prompts still cycle while Cali stays still. Follow the three-stop chapter jump strip on each of the five non-Calculus chapters and the four-stage pipeline rail on Calculus. Use the small close button to hide Cali’s question box and check that Cali stays in the exact same spot on the left. Reopen the box on the left by clicking Cali, then repeat with Enter and Space. Follow deep links twice, use Back and Forward, then try a malformed fragment. Change chapters and return to check that the controls retain their values. Inspect the console for policy errors and the network panel for unexpected requests.

Check the prism, lighthouse, atelier, cliff, calipers and balance chapter icons alongside the network, shield, crystals, cube, nautilus and gear concept icons and their chapter colors in both offline editions. At phone and desktop widths use Tab, Space, Enter and arrow keys throughout each laboratory, repeat with a pointer and check that Reset restores the opening example and that focus stays visible.

Drag the brass budget corner, inspect a candidate, place a custom point and compare all five presets under each lens. Send a sound claim, inject each fault and lower the receiver cap. Drag both scaling cutoffs through the crossover and inspect the three-way tie at 128. Compare both views of all four loupe fixtures, changing the grid and nudging across a midpoint. Step through the waterfall, induce companion drift, switch charts and reverse the count and price order at a fixed stage. Read each of the five Yukon previews, change the scalar objectives and check that marking evidence leaves the manifest findings intact.

Enable reduced motion and repeat the packet and drag checks. Print preview all six chapters with Cali open and tucked. Disable JavaScript, reload both editions offline and check continuous reading, visible initial results and diagrams. Expand the count diagram and raw manifest with their `<details>` controls and check both in print preview. Compare equations and column headers with the book.

## Writing for the compiler

Keep paragraphs, list items and table rows on one physical line outside fences. Use plain prose, reproducible sources and UTC timestamps ending in `Z` for empirical observations.

Use ATX headings, simple pipe tables with a header row, flat lists, emphasis, backtick spans and fenced examples. Use fragments, relative links or HTTPS. Write inline math between single dollars and display math between double dollars. Group multi-token arguments in braces. Use Unicode for additional symbols.

Keep published headings stable because their text determines bookmarks. Link claims to immutable source revisions and date issue snapshots separately.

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
