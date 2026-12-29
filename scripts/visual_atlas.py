# SPDX-License-Identifier: MIT-0
"""Immutable reading map and self-contained illustrations for How to Rate."""

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from html import escape
from math import cos, log2, radians, sin


@dataclass(frozen=True)
class PageSpec:
    slug: str
    title: str
    filename: str
    nav_label: str
    part: int
    h3s: tuple[int, ...]
    pose: str
    plate: str
    section_key: str
    tips: tuple[str, ...]

PAGES: tuple[PageSpec, ...] = (
    PageSpec("index", "How to Rate at a Glance", "index.html", "Atlas", 0, (), "prism",
             "cali-prism-hero.webp", "three-worlds-observatory", ("One question, six rays!", "Which limit bites first?",
             "Why did both 18-score extremes miss the 6 × 6 crate?",
             "Try dragging the brass budget corner!")),
    PageSpec("vision", "Part I: Shared Vision & Four Common Goals", "vision.html", "Vision",
             1, (1, 2), "messenger", "vision-sea-stations.webp", "four-goals-harbor",
             ("Proof mail for the lighthouse!", "Which bytes reached the boat?",
             "Did the driver pad the frame after the theorem ended?",
             "Try injecting an unpinned interface in the lab!")),
    PageSpec("concepts", "Part II: Six Core Concepts", "concepts.html", "Concepts",
             2, (1, 2, 3, 4, 5, 6), "juggler", "six-concept-ateliers.webp", "nautilus-scaling-jetty",
             ("Six ideas in the air!", "Can two branches share that node?",
             "Does a midstate cache belong on this contract card?",
             "Slide a cutoff across the crossover to see the order flip!")),
    PageSpec("pitfalls", "Part III: Narrow Measurement Sticks & Micro-Golf Traps",
             "pitfalls.html", "Pitfalls", 3, (1, 2, 3, 4), "cliff", "micro-golf-cliff.webp", "loupe-rounding-bench",
             ("Mind the last compression!", "Zoom in before calling a tie.",
             "Zero slack fits today, yet one extra block falls off the cliff!",
             "Switch the loupe from summary to exact!")),
    PageSpec("calculus", "Part IV (1): The Rating & Attribution Calculus", "calculus.html",
             "Calculus", 4, (1, 2, 3, 4, 5), "loupe", "calculus-nautilus-chambers.webp", "attribution-sluice-locks",
             ("Check the key before the score!", "Fifteen twice. What changed?",
             "Different contracts stop at MODEL_SHIFT_CONFOUND before ranking.",
             "Reverse the count and price order in the waterfall!")),
    PageSpec("cases-and-proofs", "Part IV (2): Case Dossiers, Decompositions, Harness Guide & 28 Kernel Proofs",
             "cases-and-proofs.html", "Cases & proofs", 4, (6, 7, 8, 9, 10), "judge",
             "kernel-balance-scale.webp", "crystal-archive-vault", ("Show me the premises!", "Which claim did the kernel check?",
             "Keep both factors beside the product to check a width cap.",
             "Run the auditor on all five manifests!")),
)

_EARLY = "2026-12-27T10:14:16Z"
_LATE = "2026-12-27T11:52:46Z"
_PINS = {
    "Layr-Labs/shrincs.golf": ("79e069af35c6cc7b8ed2ebdb166ee297db099754", _EARLY),
    "Layr-Labs/commit.golf": ("f86a4e12660e10b0256fd06587d6244048e03524", _EARLY),
    "Layr-Labs/recursion.fast": ("58c98d9ae4a8b44c6fe79f7a75d7cfe06b75bc13", _EARLY),
    "Layr-Labs/hermite-svp": ("f07becf105b498dd398432d0f7c419c0ffa5da71", _EARLY),
    "Layr-Labs/doubly-efficient-pir": ("f21931ad5a240929bf973f0102e9ad9b93a38e26", _EARLY),
    "Layr-Labs/ecdsafail-challenge": ("a47300a2c2b9618daa705750b71ee862a2ee2961", _LATE),
    "Layr-Labs/consensus-fast-public": ("4324f3d69b5fc155594e0782e3b9340a6e58491a", _LATE),
    "SHRINCS/shrincs-bip": ("f1af5a76edaec3dc7330bad2a237c08b0f78fc1b", _LATE),
    "Layr-Labs/openrsi-problems": ("33b19531888a7360dffb4d46db6af6df943075a7", _EARLY),
}
_ISSUES = {
    "https://github.com/Layr-Labs/shrincs.golf/issues/929": _LATE,
    "https://github.com/Layr-Labs/hermite-svp/issues/546": _LATE,
    "https://github.com/Layr-Labs/hermite-svp/issues/148": _EARLY,
    "https://github.com/Layr-Labs/hermite-svp/issues/3741": _EARLY,
    "https://github.com/Layr-Labs/shrincs.golf/issues/630": _EARLY,
    "https://github.com/Layr-Labs/shrincs.golf/issues/861": _EARLY,
    "https://github.com/Layr-Labs/commit.golf/issues/72": _EARLY,
    "https://github.com/Layr-Labs/recursion.fast/issues/362": _EARLY,
}
_PROOFS = {
    "Dominance": "weak_refl weak_trans same_refl same_symm same_trans strict_irrefl strict_trans guard_refl guard_trans guard_mismatch append_iff box_mono corner_uneliminated panel_extension_splits",
    "Quantization": "rat_refl rat_scale mono_pair collision_tie tradeoff false_strict reflect_lt chebyshev_fit_iff",
    "Attribution": "delta_self delta_reverse delta_chain telescope_four shift_invariant off_target_zero",
}
_CONCEPTS = (
    ("Structural and algebraic invention", "structural-and-algebraic-invention", "ΔA"),
    ("Model fidelity and security-boundary integrity", "model-fidelity-and-security-boundary-integrity", "Contract and compare"),
    ("Composable proof architecture", "composable-proof-architecture", "Guard and order lemmas"),
    ("Multi-regime trade-off mastery", "multi-regime-trade-off-mastery", "Chebyshev boxes"),
    ("Asymptotic-to-finite scaling coherence", "asymptotic-to-finite-scaling-coherence", "Ordered panels and Δθ₀"),
    ("Systems and hardware realization craft", "systems-and-hardware-realization-craft", "ΔI"),
)
_GOALS = (
    "Truth without trust",
    "Real-world deployment fitness",
    "Cumulative, reusable science",
    "Honest attribution of progress",
)
_PLATES = {
    "pipeline-at-sea": (
        "Cali holds a wax stamp just above the finished red wax seal on the dispatch cylinder. The cylinder rests on the press brackets with a gap beneath the screw. Calm blue water in the glass tide-gauge tube stands above the harbor surface. Two teal beads flank a gold ring for three timestamps. Three dials stand beside the press and an empty wooden cradle sits beside the moored sailboat.",
        "Pipeline at sea · Follow the two beads and the ring to read three timestamps.",
    ),
    "index": (
        "Cali holds one prism beside the calipers. One incoming beam splits into six outgoing spectral rays.",
        "Follow one question into six kinds of progress.",
    ),
    "three-worlds-observatory": (
        "Three stations surround one central clear optical rock-quartz prism. An open convergence spread lies between dividers and a magnifying glass, a geared card wheel stands behind, and a brass telescope casts one beam onto the crystal. Cali holds one open brass pocket compass.",
        "Judgment, search, and checking converge on one reproducible claim.",
    ),
    "vision": (
        "Cali holds a spyglass. One lighthouse casts one beam. One sealed cylinder rides one taut dispatch line. One mast-lit receiver boat floats above soft shafts of underwater sunlight.",
        "Trace the claim from the instrument to the receiver.",
    ),
    "four-goals-harbor": (
        "Cali holds a pocket compass. A wax press seals the claim on the quay. A cargo jib balance weighs the load. A stone and crystal arch supports reuse. Four sand flasks represent the fourth goal together.",
        "Four shared goals anchor every measurement around one honest claim.",
    ),
    "concepts": (
        "Cali holds a spanner. Two rows divide the guildhouse. Three workshops occupy each row. Read across each row to match the six prism rays in order.",
        "Visit each workshop with a different measurement question.",
    ),
    "nautilus-scaling-jetty": (
        "Cali holds X-pivot dividers sideways across an inner-to-outer chamber chord of the cutaway nautilus. Five brass tide posts rise strictly in order.",
        "Asymptotic curves meet finite panels across ordered scales.",
    ),
    "pitfalls": (
        "Cali holds a vertical red pennant and a horizontal brass putter across the wireframe budget cube. One dimpled gold ball rests at the cliff lip. A seafoam cube fits inside while a tall terracotta pillar rises between the front and rear top rails.",
        "A tiny change can cross a hard limit.",
    ),
    "loupe-rounding-bench": (
        "A tilted circular loupe enlarges ruby and sapphire pins together in Slot 3. Slots 1, 2, 4 and 5 are empty. Brass tabs at the inner edges of Slots 2 and 4 expose the ends of the fine ruler. Cali guides the tweezers at a shallow downward slope under the lower lens rim to touch the sapphire shaft.",
        "Zoom past the coarse grid before declaring a tie.",
    ),
    "calculus": (
        "A cutaway nautilus rests in a curved brass cradle beside a flat-based seafoam beryl in a three-axis teak box without strings. The star sits at the front corner, away from the inner junction of the three faces. Five calm cylindrical glass columns descend beside four external brass drop rods without spills, siphons or waterfalls. Cali holds the Vernier calipers vertically beside Column 1. The jaws span from its top rim to just below the L₀ meniscus, illustrating the first drop toward L₁.",
        "Read structure, bounds, and four strictly descending stages in order.",
    ),
    "attribution-sluice-locks": (
        "Two parallel channels each have five calm chambers and four timber gates with threaded brass spindles. Water levels descend in front and stay uniform behind. Together they contain eight gates and ten chambers. Cali seats a vertical T-bar sluice wrench coaxially on rear Gate 3.",
        "Hold companion channels flat while measuring the target change.",
    ),
    "cases-and-proofs": (
        "The brass balance pointer reads zero. One clear colorless optical rock-quartz prism on the left balances three cylindrical brass axiom weights marked ↔, △ and ≡ on the right. The certificate scroll lies open beside the only crystal in view. Cali poises a judicial gavel over a turned walnut sounding block.",
        "Match each checked statement to its assumptions.",
    ),
    "crystal-archive-vault": (
        "Three unobstructed oak cabinets hold 14 + 8 + 6 = 28 theorems. Dominance has seafoam-teal hexagonal beryl columns (5 + 5 + 4), Quantization has golden-amber tabular rhombic topaz (4 + 4) and Attribution has violet-cobalt stepped bipyramids (3 + 3). A brass plumb-bob hangs freely beside the slanted lectern. Cali touches the gold nib of a quill to the open ledger. The left page shows ○ △ / ○ and a plumb-bob. The right page uses miniature groups of nine teal, four amber and three violet dots without digits. The lectern has no inkwell.",
        "Every checked theorem rests inside its explicit axiom cabinet.",
    ),
}


def safe_comment(text: str) -> str:
    clean = text.strip()
    if not clean or "\0" in text or "--" in text or clean[0] in "->" or clean[-1] in "->":
        raise ValueError("Invalid comment")
    return "<!-- " + text + " -->"


def _field(value: str) -> str:
    if not value.strip() or len(value.splitlines()) != 1 or value.endswith(("\n", "\r")):
        raise ValueError("Expected one line")
    safe_comment(value)
    return value


def section_beacon(anchor: str, part: int, page_slug: str) -> str:
    if page_slug != "standalone" and page_slug not in {page.slug for page in PAGES}:
        raise ValueError(page_slug)
    return safe_comment(f"[SCOUT:SECTION id={_field(anchor)} part={part} page={_field(page_slug)}]")


def visual_beacon(kind: str, visual_id: str, title: str) -> str:
    if kind not in ("svg", "webp", "interactive", "mascot"):
        raise ValueError(kind)
    return safe_comment(f"[SCOUT:VISUAL kind={_field(kind)} id={_field(visual_id)} title={_field(title)}]")


MODEL_SHEETS: tuple[str, ...] = ("cali.jpg",)
INSTRUMENT_SHEETS: tuple[str, ...] = (
    "calipers.jpg",
    "compass.jpg",
    "dividers.jpg",
    "gate-key.jpg",
    "gavel.jpg",
    "loupe.jpg",
    "mallet.jpg",
    "pennant.jpg",
    "prism.jpg",
    "putter.jpg",
    "quill.jpg",
    "sluice-key.jpg",
    "spanner.jpg",
    "spirit-level.jpg",
    "spyglass.jpg",
    "try-square.jpg",
    "tweezers.jpg",
    "wax-stamp.jpg",
)
DRAWING_SHEETS: tuple[str, ...] = (
    "archive-three-cabinets-ledger.jpg",
    "atelier-composable-proof-sheet.jpg",
    "chebyshev-box-chart.jpg",
    "gatehouse-contract-ledger.jpg",
    "kernel-axiom-certificate.jpg",
    "recursion-cap-schedule.jpg",
    "telescoping-four-drops-chart.jpg",
    "three-worlds-convergence-spread.jpg",
)
PROP_SHEETS: tuple[str, ...] = (
    "balanced-block-6x6.jpg",
    "binary-merkle-tree-16-leaf.jpg",
    "calculus-bench-trio.jpg",
    "chebyshev-frame-origin-board.jpg",
    "coarse-slot-loupe-and-two-pins.jpg",
    "complete-heptagon-k7.jpg",
    "crystal-kinds-taxonomy.jpg",
    "dispatch-cylinder-and-press.jpg",
    "five-column-attribution-rack.jpg",
    "oak-crate-6x6-assembly.jpg",
    "oak-crate-6x6.jpg",
    "oblique-sv-lattice-27-node.jpg",
    "recursive-compression-rail.jpg",
    "six-ray-emblems.jpg",
    "three-axiom-cabinets-28.jpg",
    "toffoli-rack-and-secant-curve.jpg",
    "two-server-pir-racks.jpg",
    "vector-commitment-tree-8-leaf.jpg",
)


STUDIO_GUIDES = {"scenes": "scenes/README.md", "clutter": "clutter/README.md"}

PICTURE_LEDGER: dict[str, tuple[str, tuple[str, ...]]] = {
    "cali-prism-hero.webp": ("1 → 6", (
        "One beam enters the prism.",
        "Cali holds one prism beside the calipers.",
        "Six spectral rays leave it.",
    )),
    "three-worlds-observatory.webp": ("3 stations + 1 reference beam → 1 checked specimen", (
        "Three stations surround one central clear optical rock-quartz prism.",
        "An open convergence spread lies between dividers and a magnifying glass, a geared card wheel stands behind, and a brass telescope casts one beam onto the crystal.",
        "Cali holds one open brass pocket compass.",
    )),
    "box-story-1-product-drive.webp": ("2 × 9 = 9 × 2 = 18", (
        "Cali holds a putter.",
        "One solid terracotta bar with a square cross section scores 2 × 9 = 18.",
        "One solid flat ochre beam scores 9 × 2 = 18.",
        "One star medal rewards equal area.",
        "One ball faces one flag and one hole.",
    )),
    "box-story-2-six-by-six-crate.webp": ("6 × 6 = 36", (
        "One pair of Vernier calipers reaches inside the stepped rim.",
        "Each wall has six vertical planks with five vertical seams, proud outer corner posts, horizontal top and bottom battens, brass corner caps and a stepped two-layer rim.",
        "One five-plank rabbeted lid lies flat on the dock to the right, with four seams.",
        "The inner cavity accepts a 6 × 6 block.",
    )),
    "box-story-3-tall-and-wide-jam.webp": ("2 × 9 ≠ 6 × 6", (
        "Cali checks perpendicular edges with a try square.",
        "Two crates stand side by side.",
        "Each wall has six vertical planks with five vertical seams, proud outer corner posts, horizontal top and bottom battens, brass corner caps and a stepped two-layer rim.",
        "A hollow round terracotta tube projects above the left rim.",
        "Its height exceeds the six-unit opening.",
        "One solid flat ochre beam scores 9 × 2 = 18.",
        "It overhangs the right rim.",
        "One rabbeted lid rests beside the left crate.",
    )),
    "box-story-4-balanced-fits.webp": ("6 × 6 = 36", (
        "Cali holds a mallet above the 6 × 6 array of seafoam-teal tiles with the lid set aside.",
        "One crate holds the block.",
        "Each wall has six vertical planks with five vertical seams, proud outer corner posts, horizontal top and bottom battens, brass corner caps and a stepped two-layer rim.",
        "All 36 seafoam tiles sit flush in a 6 × 6 square inside the cavity.",
        "One five-plank rabbeted lid lies flat on the dock to the right, with four seams.",
    )),
    "vision-sea-stations.webp": ("1 dispatch → 1 boat", (
        "One lighthouse casts one beam.",
        "One sealed cylinder rides one taut dispatch line.",
        "One mast-lit receiver boat floats above soft shafts of underwater sunlight.",
    )),
    "pipeline-at-sea.webp": ("2 + 1 = 3 timestamps", (
        "Cali holds a wax stamp just above the finished red wax seal on the dispatch cylinder. The cylinder rests on the press brackets with a gap beneath the screw.",
        "Calm blue water in the glass tide-gauge tube stands above the harbor surface.",
        "Two teal beads flank a gold ring for three timestamps.",
        "Three dials stand beside the press and an empty wooden cradle sits beside the moored sailboat.",
    )),
    "four-goals-harbor.webp": ("4 goals", (
        "A wax press seals the claim on the quay.",
        "A cargo jib balance weighs the load.",
        "A stone and crystal arch supports reuse.",
        "Four sand flasks represent the fourth goal together.",
    )),
    "six-concept-ateliers.webp": ("2 × 3 = 6", (
        "Two rows divide the guildhouse.",
        "Three workshops occupy each row.",
        "Read across each row to match the six prism rays in order.",
        "The proof workshop displays the composable proof sheet.",
    )),
    "nautilus-scaling-jetty.webp": ("h₁ < h₂ < h₃ < h₄ < h₅", (
        "Cali holds X-pivot dividers sideways across an inner-to-outer chamber chord of the cutaway nautilus.",
        "Five brass tide posts rise strictly in order.",
    )),
    "micro-golf-cliff.webp": ("slack = 0", (
        "Cali holds a vertical red pennant and a horizontal brass putter across the wireframe budget cube.",
        "One dimpled gold ball rests at the cliff lip.",
        "A seafoam cube fits inside while a tall terracotta pillar rises between the front and rear top rails.",
    )),
    "loupe-rounding-bench.webp": ("2 pins → 1 slot", (
        "A tilted circular loupe enlarges ruby and sapphire pins together in Slot 3.",
        "Slots 1, 2, 4 and 5 are empty.",
        "Brass tabs at the inner edges of Slots 2 and 4 expose the ends of the fine ruler.",
        "Cali guides the tweezers at a shallow downward slope under the lower lens rim to touch the sapphire shaft.",
    )),
    "calculus-nautilus-chambers.webp": ("5 − 1 = 4", (
        "A cutaway nautilus rests in a curved brass cradle beside a flat-based seafoam beryl in a three-axis teak box without strings. The star sits at the front corner, away from the inner junction of the three faces.",
        "Five calm cylindrical glass columns descend beside four external brass drop rods without spills, siphons or waterfalls.",
        "Cali holds the Vernier calipers vertically beside Column 1. The jaws span from its top rim to just below the L₀ meniscus, illustrating the first drop toward L₁.",
    )),
    "calculus-stage-1-eligibility.webp": ("3 − 1 = 2", (
        "Cali slides the hollow triangular bit of the gatehouse key point up into the matching slot.",
        "An open contract ledger lies beside an upright hollow triangular gauge.",
        "Two chests with seafoam triangular pegs pass through the arch.",
        "A chest with a terracotta square peg stays on the side bench.",
    )),
    "calculus-stage-2-exact-frontier.webp": ("4 + 2 = 6", (
        "Cali aligns the horizontal hairline of a magnifying glass across the shoulders of the equal-height center pair.",
        "Four flat-based seafoam beryl columns survive on the front ledge, including both twins.",
        "Two rough grey dominated blocks sit on the rear step.",
    )),
    "calculus-stage-3-chebyshev-box.webp": ("d∞ = max(abs Δx, abs Δy)", (
        "A golden star pin marks origin z on an engraved teak grid.",
        "Clamped perpendicular sliding brass rails meet at target t.",
        "One seafoam beryl lies inside and one golden-amber topaz lies beyond the right rail.",
        "Four tacks secure the chart.",
        "Cali seats a 90° try square flush at t with six brass rivets visible on top of the teak stock.",
    )),
    "calculus-stage-4-attribution.webp": ("5 columns → 4 steps", (
        "Five calm foreground glass columns descend above four closed brass T-handle stopcocks.",
        "Four smooth, double-pointed hexagonal violet-cobalt prisms mark the drops beside the Keyhole Shield, Constellation Graph, Chambered Nautilus and 12-tooth Precision Gear in order.",
        "A horizontal brass equilibrium pipe joins two elevated equal-level companions behind columns 3–5 without U-siphons.",
        "Cali rests a spirit level across both rear rims.",
        "The open chart lies flat on the right tabletop.",
    )),
    "attribution-sluice-locks.webp": ("2 × 4 = 8 gates", (
        "Two parallel channels each have five calm chambers and four timber gates with threaded brass spindles.",
        "Water levels descend in front and stay uniform behind.",
        "Together they contain eight gates and ten chambers. Cali seats a vertical T-bar sluice wrench coaxially on rear Gate 3.",
    )),
    "kernel-balance-scale.webp": ("1 claim ↔ 3 axioms", (
        "The brass balance pointer reads zero.",
        "One clear colorless optical rock-quartz prism on the left balances three cylindrical brass axiom weights marked ↔, △ and ≡ on the right.",
        "The certificate scroll lies open beside the only crystal in view.",
        "Cali poises a judicial gavel over a turned walnut sounding block.",
    )),
    "case-1-shrincs-golf.webp": ("1 → 2 → 4 → 8 → 16", (
        "A self-supporting brass Merkle tree rests on its leaves atop a limestone loggia pedestal. It has 31 orbs, 15 Y-junctions and no vertical support poles.",
        "The eleventh leaf glows cobalt between ten brass leaves on the left and five on the right.",
        "Four illuminated edges lead from index 10 (1010₂) to the apex root.",
    )),
    "case-2-commit-golf.webp": ("8 → 4 → 2 → 1", (
        "Two cobalt and six seafoam orbs form eight leaves.",
        "Four first-level joints feed two second-level joints and one royal-blue root orb.",
        "The glowing cobalt path merges without dangling strings.",
    )),
    "case-3-recursion-fast.webp": ("54 → 36 → 27 → 1", (
        "On the rotunda oak bench a brass rail carries 6 × 9 = 54 tiles in nine rows of six, then 6 × 6 = 36 tiles, then 3 × 3 × 3 = 27 cubes and one faceted cobalt jewel in concentric brass rings.",
        "Only the open cap schedule lies beside the rail.",
    )),
    "case-4-hermite-svp.webp": ("3 × 3 × 3 = 27 nodes · 54 segments", (
        "A sheared lattice of 2 × 2 × 2 cells on a terrace plinth has 27 nodes and 54 segments.",
        "Twelve straight unbroken brass edges frame collinear seafoam interior rods.",
        "All 25 brass and two glowing cobalt spheres sit on grid vertices.",
        "The royal-blue rod joining the cobalt endpoints represents the primitive diagonal lattice vector (1, 0, 1). The roughly 95° shear makes it longer than a basis edge. A shortest sum of these two basis vectors would require at least 120° between them.",
    )),
    "case-5-doubly-efficient-pir.webp": ("2 ≠ 5", (
        "Two separate server racks have six shelves each.",
        "The left probe selects shelf 2 and the right selects shelf 5.",
        "Two beaded channels feed one client basin.",
    )),
    "case-6-ecdsafail-challenge.webp": ("4 rails · 5 CCNOT gates", (
        "Five vertical CCNOT rods each engage three of the four horizontal qubit rails.",
        "Every ring sits on a wire.",
        "One secant rod crosses one sculpted curve ribbon at three collinear cobalt spheres.",
    )),
    "case-7-consensus-fast-public.webp": ("K₇ · 7 × 6 / 2 = 21", (
        "Seven medallions form a regular heptagon.",
        "Six cords meet each vertex, giving 21 straight taut cords.",
        "Two glowing blue messenger beads travel along the cords.",
    )),
    "crystal-archive-vault.webp": ("14 + 8 + 6 = 28", (
        "Three unobstructed oak cabinets hold 14 + 8 + 6 = 28 theorems.",
        "Dominance has seafoam-teal hexagonal beryl columns (5 + 5 + 4), Quantization has golden-amber tabular rhombic topaz (4 + 4) and Attribution has violet-cobalt stepped bipyramids (3 + 3).",
        "A brass plumb-bob hangs freely beside the slanted lectern.",
        "Cali touches the gold nib of a quill to the open ledger.",
        "The left page shows ○ △ / ○ and a plumb-bob.",
        "The right page uses miniature groups of nine teal, four amber and three violet dots without digits.",
        "The lectern has no inkwell.",
    )),
}


def math_ledger_html(plate_key: str) -> str:
    formula, notes = PICTURE_LEDGER[plate_key]
    items = "".join(f"<li>{escape(note)}</li>" for note in notes)
    return (f'<div class="math-ledger"><p class="math-formula"><strong>{escape(formula)}</strong></p>'
            f'<ul class="math-list">{items}</ul></div>')


def agent_scout_atlas(page_slug: str, sitemap_anchors: Mapping[str, tuple[tuple[int, str, str], ...]],
                      instrument_ids: tuple[str, ...] = ()) -> str:
    if page_slug != "standalone" and not any(p.slug == page_slug for p in PAGES):
        raise ValueError(page_slug)
    lines = [r"""=== AGENT SCOUT ATLAS ===
          .======.
        ./ ..  .. \.
       /  .==..==.  \
       \  .......   /
        .=..====..=.
        /./ /..\\ \\.\
        ..=""",
             "[SCOUT:THESIS] Check eligibility before ordering. Compare only under a shared key.",
             f"[SCOUT:PAGE] {page_slug}", "[SCOUT:SITEMAP]"]
    for page in PAGES:
        if page.slug not in sitemap_anchors:
            raise ValueError(page.slug)
        lines.append(page.filename + " " + page.title)
        for level, title, fragment in sitemap_anchors[page.slug]:
            lines.append(f"H{level} {page.filename}#{_field(fragment)} {_field(title)}")
    lines.append("[SCOUT:CONCEPTS]")
    lines.extend(f"{name} → {instrument}" for name, _, instrument in _CONCEPTS)
    lines.append("[SCOUT:CASES]")
    for index, (repo, (revision, instant)) in enumerate(_PINS.items()):
        if index == 7:
            lines.append("Companion ledger")
        summary = " · ".join(("", *_DOSSIERS[index])) if index < 7 else ""
        lines.append(f"{repo} {revision} {instant}{summary}")
    lines.extend(f"{url} {stamp}" for url, stamp in _ISSUES.items())
    lines.extend(("[SCOUT:CODEBASE]", "how_to_rate.py",
                  "Direction Relation Contract Axis Entry Attribution Finding Audit",
                  "Concept ConceptGuide concepts Case exact compare frontier linear",
                  "product chebyshev slack attribute audit_yukon_manifest cases self_check main",
                  "CLI audit cases concepts self-check"))
    lines.extend(f"HowToRate.{module} {names}" for module, names in _PROOFS.items())
    lines.append("[SCOUT:THEMES]")
    for page in PAGES:
        lines.append(f"Chapter {page.filename} icon={CHAPTER_ICONS[page.slug]} palette={PAGE_THEMES[page.slug]}")
    for i, theme in enumerate(_RAYS):
        title, key, instrument = _CONCEPTS[i]
        lines.append(f"Ray {i+1} {theme} concepts.html#{key} {title} → {instrument}")
    lines.append("[SCOUT:MODELS]")
    lines.extend("models/" + name for name in MODEL_SHEETS)
    lines.append("[SCOUT:TOOLKIT]")
    lines.extend("instruments/" + name for name in INSTRUMENT_SHEETS)
    lines.append("[SCOUT:DRAWINGS]")
    lines.extend("drawings/" + name for name in DRAWING_SHEETS)
    lines.append("[SCOUT:PROPS]")
    lines.extend("props/" + name for name in PROP_SHEETS)
    lines.extend(("[SCOUT:SCENES]", STUDIO_GUIDES["scenes"], "Stage the subject against a clear horizon.",
                  "[SCOUT:CLUTTER]", STUDIO_GUIDES["clutter"], "Keep ambient texture distinct from tokens.",
                  "[SCOUT:PICTURES]"))
    for name, (formula, notes) in PICTURE_LEDGER.items():
        lines.append(f"docs/assets/{name.removesuffix('.webp')}.jpg → assets/{name} | {formula} | {' '.join(notes)}")
    lines.append("[SCOUT:INSTRUMENTS]")
    if instrument_ids:
        for page, uid in zip(PAGES, instrument_ids, strict=True):
            lines.append(f"{uid} {page.filename}")
    return safe_comment("\n".join(lines))


def hero_plate(page_slug: str, src: str) -> str:
    return section_plate(page_slug, src)


_SECTION_FILES = {
    "pipeline-at-sea": "pipeline-at-sea.webp",
    "index": "cali-prism-hero.webp",
    "three-worlds-observatory": "three-worlds-observatory.webp",
    "vision": "vision-sea-stations.webp",
    "four-goals-harbor": "four-goals-harbor.webp",
    "concepts": "six-concept-ateliers.webp",
    "nautilus-scaling-jetty": "nautilus-scaling-jetty.webp",
    "pitfalls": "micro-golf-cliff.webp",
    "loupe-rounding-bench": "loupe-rounding-bench.webp",
    "calculus": "calculus-nautilus-chambers.webp",
    "attribution-sluice-locks": "attribution-sluice-locks.webp",
    "cases-and-proofs": "kernel-balance-scale.webp",
    "crystal-archive-vault": "crystal-archive-vault.webp",
}


def section_plate(plate_key: str, src: str) -> str:
    if plate_key not in _PLATES:
        raise ValueError(plate_key)
    alt, caption = _PLATES[plate_key]
    uid = "webp-" + plate_key
    return (visual_beacon("webp", uid, caption) +
            f'<figure class="plate" id="{uid}"><img width="1248" height="832" src="{escape(src)}" '
            f'alt="{escape(alt)}">{math_ledger_html(_SECTION_FILES[plate_key])}<figcaption>{escape(caption)}</figcaption></figure>')


def _svg(key: str, title: str, desc: str, art: str, width: int = 720, height: int = 220) -> str:
    uid = "svg-" + key
    return (visual_beacon("svg", uid, title) +
            f'<svg id="{uid}" class="atlas-art" viewBox="0 0 {width} {height}" role="img" '
            f'xmlns="http://www.w3.org/2000/svg"><title>{escape(title)}</title>'
            f'<desc>{escape(desc)}</desc>{art}</svg>')


def _label(x: int, y: int, words: str) -> str:
    return f'<text x="{x}" y="{y}" text-anchor="middle">{escape(words)}</text>'


def _line(d: str, color: str = "#0f5c6e", weight: int = 3) -> str:
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{weight}" stroke-linecap="round"/>'


def _dot(x: int, y: int, r: int = 7, color: str = "#c85a32") -> str:
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def _box(x: int, y: int, w: int, h: int, fill: str = "#ffedc7") -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" stroke="#0f5c6e" fill="{fill}"/>'


def _figure(key: str, title: str, note: str, art: str, height: int = 220) -> str:
    return ('<figure class="atlas-figure"><div class="art-scroll" tabindex="0">' +
            _svg(key, title, note, art, 720, height) +
            f'</div><figcaption><strong>{escape(title)}</strong> · {escape(note)}</figcaption></figure>')


def _cali_prop(pose: str, brass: str) -> str:
    colors = ("#ac3652", "#c85a32", "#d9822b", "#488444", "#0f5c6e", "#685488")
    star = '<path fill="#ffd984" stroke="#8f5f1a" stroke-width=".8" d="M0 -9L2 -2L8 0L2 2L0 9L-2 2L-8 0L-2 -2Z"/>'
    if pose == "prism":
        rays = "".join(
            f'<path d="M309 89L391 {y}" stroke="{color}" stroke-width="5"/>'
            f'<g transform="translate(397 {y}) scale(.55)">{star}</g>'
            for color, y in zip(colors, range(34, 150, 21), strict=True)
        )
        return f"""<path d="M242 89H300" stroke="#d49c3d" stroke-width="8"/>
        <path d="M242 87H300" stroke="#ffe8a3" stroke-width="3"/>{rays}
        <path fill="#e6fbf8" d="M254 130L293 39L341 119L317 136Z"/>
        <path fill="#b9ebe4" d="M293 39L317 136L341 119Z"/>
        <path fill="#74c4c0" d="M254 130L303 112L341 119L317 136Z"/>
        <path stroke="white" stroke-width="4" d="M267 114L292 54L303 108"/>"""
    if pose == "messenger":
        return """<g transform="rotate(-9 320 100)">
        <rect x="254" y="58" width="133" height="87" rx="8" fill="#eed9b7"/>
        <path fill="#fff7e4" d="M258 142L321 89L383 142ZM255 62L313 108Q321 114 329 108L386 62Z"/>
        <path fill="#c94038" d="M313 106L304 134L315 129L319 138L325 112L337 136L339 127L348 129L329 103Z"/>
        <circle cx="321" cy="104" r="16" fill="#c94038"/>
        <circle cx="321" cy="104" r="12" stroke="#ffae78" stroke-width="1"/>
        <path fill="#ffd984" stroke="none" d="M321 94L324 101L331 104L324 107L321 114L318 107L311 104L318 101Z"/>
        </g><path stroke="#d49c3d" stroke-width="4" d="M245 59l-11 -7M249 50l-5 -12M387 45l8 -8"/>"""
    if pose == "juggler":
        arc = '<path d="M235 104Q320 -35 396 104" stroke="#d49c3d" stroke-dasharray="4 6"/>'
        centers = ((235, 104), (261, 62), (298, 35), (337, 35), (374, 62), (396, 104))
        return arc + "".join(
            f'<g transform="translate({x} {y})"><circle r="13.5" fill="#fff7df" stroke="{color}"/>'
            f'<circle r="10.5" fill="{color}" fill-opacity=".23" stroke="{color}" stroke-width="1"/>'
            f'<text class="cali-juggler-num" y="5" text-anchor="middle" font-size="15" font-weight="bold" '
            f'fill="#2c1d18" stroke="none">{i}</text></g>'
            for i, ((x, y), color) in enumerate(zip(centers, colors, strict=True), 1)
        )
    if pose == "cliff":
        return f"""<g transform="translate(16 0)"><path fill="#dfb681" d="M249 174H361L352 190L357 203L338 216H249Z"/>
        <path stroke="#ab704a" d="M251 190H285L301 197H353M259 206H308L321 201"/>
        <path fill="#75ac63" d="M247 169Q283 162 310 168H364L360 181L330 178L318 184L301 178H247Z"/>
        <path fill="{brass}" d="M274 169V37H281V169Z"/><circle cx="278" cy="34" r="6" fill="{brass}"/>
        <path fill="#c94038" d="M282 41Q311 33 338 51L380 64Q337 59 282 91Z"/>
        <path fill="#ffd984" stroke="none" d="M291 47L301 46L298 78L290 81Z"/>
        <circle cx="346" cy="158" r="10" fill="white"/>
        <path stroke="#a2bcc5" stroke-dasharray="1 4" d="M341 157L351 154M344 163L351 161"/></g>"""
    if pose == "loupe":
        ticks = "".join(f'<path d="M{x} 164v{13 if x % 20 == 0 else 6}"/>' for x in range(255, 372, 5))
        return f"""<g transform="translate(18 0)"><rect x="248" y="164" width="128" height="24" rx="3" fill="#fff1cd"/>
        <g stroke-width="1.3">{ticks}</g>
        <g transform="rotate(43 306 100)">
        <rect x="299" y="132" width="14" height="60" rx="7" fill="#914c2c"/>
        <path fill="{brass}" d="M296 134H316V149H296ZM298 178H314V185H298Z"/></g>
        <circle cx="306" cy="100" r="35" fill="{brass}"/>
        <circle cx="306" cy="100" r="28" fill="#b9ebe4" fill-opacity=".72"/>
        <path d="M282 110H330M290 110v8m5 -8v5m5 -5v8m5 -8v5m5 -5v8m5 -8v5m5 -5v8"/>
        <path d="M300 110V95M315 110V95"/><circle cx="300" cy="93" r="5" fill="#c94038"/>
        <circle cx="315" cy="93" r="5" fill="#0f8082"/>
        <path stroke="white" stroke-width="5" d="M286 98L302 82M290 105L296 99"/></g>"""
    if pose == "judge":
        pans = "".join(
            f'<path fill="none" d="M{x} 76l-29 65h58Z" stroke-width="1.7"/>'
            f'<path fill="{brass}" d="M{x - 31} 141h62q-31 34 -62 0Z"/>'
            for x in (275, 367)
        )
        return f"""<g transform="translate(8 0)"><g fill="{brass}">
        <path d="M316 67H326V171L348 181V188H294V181L316 171Z"/>
        <path d="M264 78Q266 61 282 67L321 63L360 67Q376 61 378 78L367 73H275Z"/>
        <path d="M315 67L321 43L327 67Z"/><circle cx="321" cy="69" r="8"/>
        <path d="M347 131h40v10h-40ZM352 121h30v10h-30ZM358 111h18v10h-18Z"/></g>
        <path fill="#92d9c9" d="M256 127L271 104L287 110L294 132L284 141H266Z"/>
        <path fill="#e6fbf8" d="M271 104L269 126L284 141L287 110Z"/>{pans}</g>"""
    raise ValueError(pose)


def _cali_tool(pose: str, brass: str) -> tuple[str, str, str]:
    if pose == "prism":
        return "compass", "a brass navigator's compass", f"""
        <g fill="{brass}">
        <rect x="-7" y="-6" width="17" height="10" rx="3"/>
        <circle cx="24" cy="-24" r="5" fill="none" stroke-width="3"/>
        <rect x="20" y="-23" width="8" height="6" rx="2"/>
        <circle cx="24" cy="-2" r="18"/><circle cx="24" cy="-2" r="14" fill="#fff8e7"/>
        <path d="M24 -15v3M24 11V8M11 -2h3M37 -2h-3"/>
        <g transform="rotate(32 24 -2)" stroke-width="1">
        <path fill="#c94038" d="M24 -14L28 -2H20Z"/><path fill="#0f8082" d="M24 10L28 -2H20Z"/>
        <circle cx="24" cy="-2" r="2.6"/></g></g>"""
    if pose == "messenger":
        return "spyglass", "a brass maritime spyglass", f"""
        <g fill="{brass}">
        <path d="M-12 -4L39 -11V11L-12 4Z"/>
        <rect x="-10" y="-5" width="18" height="10" rx="2" fill="#8f4c2c"/>
        <rect x="-13" y="-6" width="5" height="12" rx="2"/>
        <path d="M6 -7H11V7H6ZM20 -9H25V9H20ZM33 -11H39V11H33Z"/>
        <ellipse cx="39" cy="0" rx="4" ry="11" fill="#9fe3dc"/>
        <path stroke="white" fill="none" d="M39 -7Q37 -4 38 1"/></g>"""
    if pose == "juggler":
        return "spanner", "a brass workshop spanner", f"""
        <path fill="{brass}" d="M-12 -6H19Q22 -6 25 -10Q33 -17 41 -8L31 -7L27 0L31 7L41 8
        Q33 17 25 10Q22 6 19 6H-12A6 6 0 0 1 -12 -6Z"/>
        <circle cx="-12" cy="0" r="2.4" fill="#fff8e7"/>
        <rect x="-5" y="-2" width="24" height="4" rx="2" fill="#8f5f1a" stroke-width="1"/>"""
    if pose == "cliff":
        return "putter", "a brass-headed golf putter", f"""
        <path d="M-13 -6L17 8V14" fill="none" stroke-width="8"/>
        <path d="M-13 -6L17 8V14" fill="none" stroke="#8f4c2c" stroke-width="6"/>
        <rect x="13" y="6" width="8" height="10" rx="2" fill="{brass}"/>
        <rect x="14" y="11" width="25" height="13" rx="4" fill="{brass}"/>
        <path d="M28 14v6" stroke="white" stroke-width="2.5"/>"""
    if pose == "loupe":
        ticks = "".join(f'<path stroke-width="1" d="M{x} -6v{6 if (x - 29) % 9 == 0 else 3}"/>'
                        for x in range(29, 42, 3))
        return "calipers", "brass Vernier calipers", f"""
        <g fill="{brass}">
        <path d="M-17 6V-26L-8 -17V-6H42V6H-8V23L-17 30Z"/>
        <path d="M13 -6V-17L22 -26V30L13 23V6Z"/>
        <rect x="5" y="-9" width="23" height="19" rx="3"/>
        <path stroke-width="1.2" d="M8 3h16M9 4v3m4 -3v2m4 -2v3m4 -3v2"/>{ticks}</g>"""
    if pose == "judge":
        return "gavel", "a brass-banded judge's gavel", f"""
        <g fill="#8f4c2c">
        <path d="M-14 -5Q-9 -7 0 -4L21 -3V3L0 4Q-9 7 -14 5Z"/>
        <rect x="18" y="-16" width="17" height="32" rx="5"/>
        <path fill="{brass}" d="M17 -12H36V-7H17ZM17 7H36V12H17Z"/>
        <path stroke="#e9a76b" d="M22 -4v8"/></g>"""
    raise ValueError(pose)


# All six poses share Cali’s three-quarter body. Each varies _cali_tool, grip angle, brows, gaze and _cali_prop.
def cali_mascot(pose: str, tips: tuple[str, ...]) -> str:
    if not tips or any(not tip.strip() for tip in tips):
        raise ValueError("Missing tips")
    prefix = f"cali-{pose}"
    brass = f"url(#{prefix}-brass)"
    tool_key, tool_phrase, tool_svg = _cali_tool(pose, brass)
    angle = {"prism": 0, "messenger": -22, "juggler": -18, "cliff": -10, "loupe": -12, "judge": -24}[pose]
    prop = _cali_prop(pose, brass)
    mantle = f"url(#{prefix}-mantle)"
    fin = f"url(#{prefix}-fin)"
    drawing = f"""<defs>
    <linearGradient id="{prefix}-mantle" x2="25%" y2="100%">
      <stop offset="0" stop-color="#ffe9d2"/><stop offset=".58" stop-color="#f6a980"/>
      <stop offset="1" stop-color="#dc7755"/></linearGradient>
    <radialGradient id="{prefix}-belly"><stop offset="0" stop-color="#fff8ef" stop-opacity=".9"/>
      <stop offset="1" stop-color="#f9cdb0" stop-opacity="0"/></radialGradient>
    <linearGradient id="{prefix}-fin" x2="20%" y2="100%">
      <stop offset="0" stop-color="#d8f4ee"/><stop offset="1" stop-color="#ffe4cf"/></linearGradient>
    <radialGradient id="{prefix}-eye"><stop offset="0" stop-color="#4c2e25"/>
      <stop offset="1" stop-color="#16202b"/></radialGradient>
    <linearGradient id="{prefix}-brass" x2="30%" y2="100%">
      <stop offset="0" stop-color="#ffe8a3"/><stop offset=".5" stop-color="#d49c3d"/>
      <stop offset="1" stop-color="#8f5f1a"/></linearGradient>
    <radialGradient id="{prefix}-blush"><stop offset="0" stop-color="#ff7c6e" stop-opacity=".55"/>
      <stop offset="1" stop-color="#ff7c6e" stop-opacity="0"/></radialGradient>
    </defs>
    <g stroke="#2c1d18" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <ellipse class="cali-shadow" cx="132" cy="225" rx="62" ry="7" fill="#182633" fill-opacity=".13" stroke="none"/>
    <g class="cali-sparkles" fill="#ffd984" stroke="#8f5f1a" stroke-width="1">
    <path class="cali-sparkle" d="M216 48l3 10 8 3 -8 3 -3 10 -3 -10 -8 -3 8 -3Z"/>
    <path class="cali-sparkle" d="M396 202l3 9 7 3 -7 3 -3 9 -3 -9 -7 -3 7 -3Z"/></g>
    <g class="cali-float">
    <path fill="{fin}" d="M25 108Q20 78 44 73Q47 47 70 48Q94 23 119 56Z"/>
    <path fill="{mantle}" d="M24 108C42 58 79 31 116 52C148 27 202 45 205 87
    C209 132 176 151 123 143Q47 139 24 108Z"/>
    <ellipse cx="136" cy="119" rx="69" ry="26" fill="url(#{prefix}-belly)" stroke="none"/>
    <g fill="#c25b3d" fill-opacity=".30" stroke="none">
    <path d="M47 73Q57 81 53 94Q53 81 42 80ZM58 63Q73 70 69 91Q67 74 52 69Z
    M73 54Q90 62 86 83Q81 64 66 59ZM89 48Q106 56 101 76Q97 59 81 51ZM106 50Q120 58 114 71Q111 57 98 50Z"/>
    </g><g fill="#fffaf2" fill-opacity=".65" stroke="none">
    <circle cx="69" cy="99" r="4"/><circle cx="80" cy="93" r="2"/><circle cx="91" cy="100" r="3"/>
    <circle cx="123" cy="67" r="3"/><circle cx="132" cy="59" r="2"/></g>
    <g class="cali-fin" stroke-width="2.2">
    <path fill="{fin}" fill-opacity=".92" d="M24 105Q70 120 117 107L126 135Q107 155 89 137
    Q66 153 53 132Q25 137 21 116Z"/>
    <path stroke-width="1.4" stroke="#97705a" d="M45 116Q52 121 53 131M78 117Q88 124 89 136M105 115Q119 123 118 135"/></g>
    <g class="cali-arms">
    <path fill="#dd7956" d="M113 137C80 170 53 141 51 157C48 174 99 191 131 145
    M156 137C190 142 184 207 153 209C135 210 141 192 155 194Q169 187 140 144"/>
    <g fill="{mantle}">
    <path d="M115 131C108 164 83 200 68 180C59 168 47 186 64 196C94 215 128 177 135 137"/>
    <path d="M130 139C115 177 109 211 137 213C158 214 159 190 146 192Q134 201 149 140"/>
    <path d="M174 122C209 159 224 145 230 128C237 112 252 126 245 142C235 169 195 171 162 140"/>
    <path d="M150 140C148 181 191 205 221 184Q231 176 219 166Q184 181 170 136"/>
    </g><path stroke="#fff6ec" d="M116 149Q101 190 78 190M136 151Q119 196 135 204
    M181 139Q213 168 235 140M163 151Q175 183 204 178"/>
    <g fill="#fff6ec" stroke="#b55b3e" stroke-width="1">"""
    for x, y in ((68, 190), (76, 195), (85, 195), (131, 203), (137, 207), (145, 204),
                 (219, 154), (227, 151), (233, 146), (185, 190), (193, 192), (201, 191)):
        drawing += f'<circle cx="{x}" cy="{y}" r="2.3"/>'
    drawing += f"""</g>
    <g class="cali-tool" data-cali-tool="{tool_key}" transform="translate(202 186) rotate({angle})" stroke-width="2">{tool_svg}</g>"""
    raised = pose in ("prism", "juggler", "cliff")
    brow = 57 if raised else 63
    gx = 1 if pose == "judge" else 2
    gy = -2 if raised else 1
    drawing += f"""<path fill="{mantle}" d="M194 183C195 164 219 167 212 185Q208 194 201 188Q201 179 194 183Z"/>
    </g><g class="cali-face">
    <g fill="url(#{prefix}-blush)" stroke="none">
    <ellipse cx="133" cy="111" rx="18" ry="10"/><ellipse cx="191" cy="104" rx="10" ry="7"/></g>
    <path d="M135 66Q145 {brow} 156 65M182 66Q190 {brow} 197 68M167 110Q174 117 181 109"/>
    <g class="cali-eyes" fill="#fffaf4">
    <ellipse cx="148" cy="92" rx="17.5" ry="19.5"/><ellipse cx="191" cy="88" rx="10.8" ry="14.2"/>"""
    for cx, cy, scale in ((148, 92, 1.0), (191, 88, .57)):
        drawing += f"""<g transform="translate({cx + gx * scale} {cy + gy}) scale({scale} {1 if cx == 148 else .72})" stroke="none">
        <ellipse rx="12" ry="15" fill="url(#{prefix}-eye)"/>
        <ellipse rx="9" ry="11" fill="#111923"/>
        <path fill="#d88456" fill-opacity=".42" d="M-9 7Q0 15 9 7Q0 21 -9 7Z"/>
        <circle cx="-4" cy="-6" r="4.3" fill="white"/><circle cx="5" cy="5" r="2" fill="white"/></g>"""
    drawing += f'</g></g></g><g class="cali-prop">{prop}</g></g>'
    uid = "mascot-" + pose
    gestures = {
        "prism": "splits a beam into six colors",
        "messenger": "delivers a sealed letter",
        "juggler": "juggles six numbered tokens",
        "cliff": "guards a cliff-edge flag",
        "loupe": "magnifies a scale",
        "judge": "weighs a crystal",
    }
    title = "Cali " + gestures[pose]
    return (visual_beacon("mascot", uid, title) + f'<aside class="cali" id="{uid}">' +
            _svg(uid, title, f"A curious cuttlefish holding {tool_phrase}. {tips[0]}", drawing, 420, 250) +
            '<div><div class="cali-actions">'
            f'<button type="button" data-cali-tips="{escape(json.dumps(tips, ensure_ascii=False))}">'
            'Ask Cali <span aria-hidden="true">✦</span></button>'
            f'<span class="cali-count" role="img" data-cali-count="" aria-label="Prompt 1 of {len(tips)}">1 / {len(tips)}</span>'
            '<button type="button" class="cali-dock" data-cali-dock="" aria-label="Hide Cali question box" '
            'aria-expanded="true" title="Hide Cali question box"><span aria-hidden="true">×</span></button>'
            f'</div><output aria-live="polite">{escape(tips[0])}</output></div></aside>')


def _trail(words: tuple[str, ...]) -> str:
    step = 700 // len(words)
    art = _line("M60 110H660")
    for i, word in enumerate(words):
        x = 10 + i * step
        art += _box(x, 79, step - 14, 62, "#cceee6" if i % 2 else "#ffedc7")
        art += _label(x + step // 2 - 7, 116, word)
        if i:
            art += _line(f"M{x-10} 104l7 6l-7 6")
    return art


def home_atlas_html(links: Mapping[str, str]) -> str:
    if any(not links.get(p.slug) for p in PAGES[1:]) or any(not links.get(k) for _, k, _ in _CONCEPTS):
        raise ValueError("Incomplete atlas links")
    art = _line("M205 48L360 152L515 48ZM360 48V152")
    for x, name in zip((125, 360, 595), ("Human judgment", "Automated search", "Kernel checking")):
        art += _box(x-100, 19, 200, 53) + _label(x, 52, name)
    art += _dot(360, 152, 30, "#0f5c6e") + _label(360, 203, "One reproducible claim")
    goals = "".join(f'<a href="{escape(links["vision"])}">{goal}</a>' for goal in _GOALS)
    stars = "".join(f'<a href="{escape(links[key])}"><strong>✦ {name}</strong><br>{tool}</a>'
                    for name, key, tool in _CONCEPTS)
    return (_figure("three-worlds", "Three Worlds", "Choose the question, search for a witness and check its proof.", art)
            + f'<div class="atlas-grid">{goals}</div><div class="atlas-grid">{stars}</div>')


def vision_visuals(key: str) -> str:
    if key == "compass":
        art = _line("M360 42V180M145 110H575") + _dot(360, 110, 53, "#ffd89a") + _label(360, 116, "Claim")
        for (x, y), goal in zip(((360, 29), (151, 99), (558, 99), (360, 204)), _GOALS):
            art += _label(x, y, goal)
        return _figure(key, "Goal compass", "Ask who checks, deploys, builds on and earns credit for the claim.", art)
    raise ValueError(key)


def concept_diagram(key: str) -> str:
    if key == "dag":
        art = _line("M55 60H266M55 161H266M456 60L560 110L456 161M664 60L560 110L664 161")
        for x in (55, 266, 456, 664):
            art += _dot(x, 60) + _dot(x, 161)
        for x, y in ((162, 60), (162, 161), (560, 110)):
            art += _dot(x, y, 22, "#fcab82" if x == 162 else "#94dbc7") + _label(x, y+6, "A")
        art += _label(162, 27, "Two evaluations") + _label(560, 27, "One evaluation")
        return _figure(key, "Shared subgraph", "Two uses can share A when their inputs match.", art)
    if key == "midstate":
        art = (_box(35, 44, 160, 48) + _label(115, 74, "16 B · key") + _label(473, 74, "48 B · seed + two roots")
               + _box(35, 128, 160, 45, "#99e0cf") + _box(195, 128, 480, 45)
               + _label(115, 156, "16 B seed") + _label(435, 156, "48 B zeros")
               + _line("M195 107V186", "#bb472a", 4) + _label(355, 205, "T_sl · first block"))
        return _figure(key, "Midstate boundary", "Reuse the first block only under a matching seed and policy.", art)
    if key == "prefix":
        art = _line("M138 171L229 101L303 171M229 101V170")
        for i in range(5):
            art += _box(48+i*115, 77-i*8, 118, 34+16*i, "#bdebe5" if i%2 else "#f9cf81")
        art += _label(360, 24, "Certificate scope") + _label(590, 102, "1..32")
        art += "".join(_dot(370+10*i, 177, 4) for i in range(32))
        return _figure(key, "Prefix telescope", "Check every dimension from 1 through 32 at cutoff 32.", art)
    if key == "corridor":
        art = "".join(_label(275 + 155*i, 38, name) for i, name in enumerate(("Broadcast", "Bridge", "Prover")))
        for i, name in enumerate(("A", "B", "C")):
            y = 81 + 53*i
            art += _label(92, y, name)
            for j in range(3):
                x = 275 + 155*j
                art += _box(x-68, y-28, 136, 41, "#a8e8d1" if i == j else "#fbf8f1")
                art += _label(x, y, "✓ FIT" if i == j else "×")
        return _figure(key, "Office corridor", "The broadcaster admits A, the bridge B and the prover C.", art)
    if key == "pir":
        art = _line("M52 20V180H685M52 180L652 30") + _label(679, 202, "n") + _label(45, 16, "Work")
        curve = " ".join(f"L{52+n/2:.1f} {180-log2(n)**3/8:.2f}" for n in range(1, 1201, 8))
        art += _line("M52 180" + curve, "#bc4622")
        art += _label(335, 65, "log₂³ n") + _label(585, 25, "n") + _dot(543, 57) + _label(496, 131, "Crossover near 982")
        return _figure(key, "Illustrative PIR work", "At n = 512 the cube is 729. At 1024 it is 1000.", art)
    if key == "memory":
        art = _line("M66 110L164 44L261 110L164 176Z")
        for x, y, tag in ((66,110,"A"), (164,44,"B"), (164,176,"C"), (261,110,"D")):
            art += _dot(x, y, 21, "#ffc580") + _label(x, y+6, tag)
        art += _label(486, 38, "Last use determines release")
        for i, tag in enumerate("ABCD"):
            art += _label(342, 78+34*i, tag) + _box(374+i*55, 60+i*34, 155 if i in (0, 3) else 265-55*i, 22, "#9fe1d0")
        return _figure(key, "Memory lanes", "Release A after C reads it. B and C stay live until D.", art)
    raise ValueError(key)


_STORY_PANELS: tuple[tuple[str, str, str, str], ...] = (
    (
        "box-story-1-product-drive",
        "1 · Winning the product game",
        "Cali holds a putter. One solid terracotta bar with a square cross section scores 2 × 9 = 18. One solid flat ochre beam scores 9 × 2 = 18. One star medal rewards equal area. One ball faces one flag and one hole.",
        "A 2 × 9 solid bar and a flat 9 × 2 beam each score an area of 18, winning scalar-product golf before anyone checks the cargo hatch.",
    ),
    (
        "box-story-2-six-by-six-crate",
        "2 · Measuring the delivery box",
        "Cali measures the 6 × 6 cavity. One pair of Vernier calipers reaches inside the stepped rim. Each wall has six vertical planks with five vertical seams, proud outer corner posts, horizontal top and bottom battens, brass corner caps and a stepped two-layer rim. One five-plank rabbeted lid lies flat on the dock to the right, with four seams. The inner cavity accepts a 6 × 6 block.",
        "Down on the harbor quay, Cali checks the sailboat’s square brass-bound delivery crate across both axes: six units wide by six units tall.",
    ),
    (
        "box-story-3-tall-and-wide-jam",
        "3 · Too tall and too wide",
        "Cali holds a try square with six brass rivets on its teak stock. Two crates stand side by side. Each wall has six vertical planks with five vertical seams, proud outer corner posts, horizontal top and bottom battens, brass corner caps and a stepped two-layer rim. A hollow round terracotta tube projects above the left rim. One solid flat ochre beam scores 9 × 2 = 18. It overhangs the right rim. One rabbeted lid rests beside the left crate.",
        "Fast (2 × 9) juts high above the top rim while Small (9 × 2) bridges across the side walls. Both score 18, and neither fits.",
    ),
    (
        "box-story-4-balanced-fits",
        "4 · Balanced clears every limit",
        "Cali holds a mallet above the 6 × 6 array of seafoam-teal tiles with the lid set aside. One crate holds the block. Each wall has six vertical planks with five vertical seams, proud outer corner posts, horizontal top and bottom battens, brass corner caps and a stepped two-layer rim. All 36 seafoam tiles sit flush in a 6 × 6 square inside the cavity. One five-plank rabbeted lid lies flat on the dock to the right, with four seams.",
        "The square 6 × 6 block has product 36, twice the scalar score, yet settles cleanly inside the delivery crate ready to sail.",
    ),
)


_CHAPTER_STOPS: dict[str, tuple[tuple[str, str, str], ...]] = {
    "index": (
        ("Three Worlds Observatory", "#webp-three-worlds-observatory",
         "See how human judgment, automated search, and kernel checking converge on one claim."),
        ("Try the Delivery-Box Lab", "#play-budget",
         "Drag the brass Chebyshev corner across five presets and compare box, sum, and product rules."),
        ("Four-Part Harbor Story", "#box-story",
         "See why two score-18 extremes jam at the quay while the balanced 6 × 6 block sails."),
    ),
    "vision": (
        ("Trace the Sea Pipeline", "#machine-checked-algorithmic-science",
         "Follow sensor bytes, equal-time hypothesis, executable digest, and proof to the boat."),
        ("Anchor Four Shared Goals", "#four-common-goals",
         "Check truth without trust, deployment fitness, reusable science, and honest credit."),
        ("Test the Claim Lab", "#play-claim",
         "Inject missing proofs, budget overruns, or unpinned interfaces before dispatch."),
    ),
    "concepts": (
        ("Structure & Model Scope", "#structural-and-algebraic-invention",
         "Separate shared-subgraph work savings ΔA from interface and cache rules ΔM."),
        ("Proofs & Trade-Off Boxes", "#composable-proof-architecture",
         "Import prefix certificates unchanged and keep full coordinates for every buyer’s box."),
        ("Explore the Scaling Lab", "#play-scaling",
         "Slide two finite cutoffs across the PIR, fan, and batch crossovers."),
    ),
    "pitfalls": (
        ("Counter & Scalar Collapse", "#contract-and-counter-collapse",
         "Spot mixed state rules, equal-product ties, and zero-slack verification cliffs."),
        ("Single-Point & Rounding Traps", "#single-point-and-asymptotic-only-collapse",
         "See how one size hides growth slopes and how rounding can turn a trade-off into a false win."),
        ("Zoom the Quantization Loupe", "#play-loupe",
         "Replay exact rational gaps against rounded summaries on issues #148 and #3741."),
    ),
    "cases-and-proofs": (
        ("Inspect Seven Case Dossiers", "#seven-case-studies",
         "Audit pinned snapshots across shrincs.golf, commit.golf, hermite-svp, PIR, and more."),
        ("Verify 28 Lean 4 Proofs", "#what-the-kernel-checks",
         "Check dominance, quantization, and four-stage attribution theorems using Init only."),
        ("Run the Manifest Auditor", "#play-auditor",
         "Read findings for five Yukon manifests, including scalar collapse, and see which evidence is still pending."),
    ),
}


def chapter_strip_html(slug: str, route: Callable[[str], str] = lambda url: url) -> str:
    if slug not in _CHAPTER_STOPS:
        raise ValueError(slug)
    stops = "".join(
        f'<li><a href="{escape(route(target))}"><strong>{escape(title)}</strong> <span>{escape(detail)}</span></a></li>'
        for title, target, detail in _CHAPTER_STOPS[slug]
    )
    return f'<ol class="strip" role="list" aria-label="Chapter stops">{stops}</ol>'


def picture_story_html(plate_src: Callable[[str], str] = lambda name: "assets/" + name) -> str:
    panels = []
    for stem, beat_title, alt, beat_prose in _STORY_PANELS:
        uid = f"webp-{stem}"
        src = plate_src(stem + ".webp")
        panels.append(
            visual_beacon("webp", uid, f"{beat_title} · {beat_prose}")
            + f'<figure class="comic-panel" id="{uid}"><img width="1248" height="832" '
            f'src="{escape(src)}" alt="{escape(alt)}">{math_ledger_html(stem + ".webp")}<figcaption><strong>{escape(beat_title)}.</strong> '
            f'{escape(beat_prose)}</figcaption></figure>'
        )
    return ('<div class="picture-story" id="box-story"><strong>Four-Part Picture Story · Why a Small Product Can Miss the Box</strong>'
            f'<div class="atlas-grid comic">{"".join(panels)}</div></div>')


def pitfall_diagram(key: str) -> str:
    if key == "meters":
        art = ""
        for i, tag in enumerate(("Cycles", "Bytes", "Bits")):
            y = 42 + i*68
            art += _line(f"M230 {y}L501 109") + _box(22, y-26, 208, 52) + _label(78, y+6, tag)
            art += "".join(_dot(131+j*16, y, 6, "#0f5c6e") for j in range(i+2))
        return _figure(key, "Three meters", "Keep each counter so readers can change the tariff.",
                       art + _dot(535, 109, 61, "#f7b371") + _label(535, 116, "Score"))
    if key == "blind-spot":
        art = _line("M44 28V183H328M397 28V183H688")
        art += _line("M74 3L89 63L104 93L134 123L164 138L224 153L314 163")
        art += _label(215, 30, "xy = 12") + _label(540, 30, "x + y = 10")
        art += _line("M427 48L667 168", "#99621b")
        art += _line("M397 93H577V183", "#bc4622", 2)
        for x, y, name in ((104, 93, "(2,6)"), (134, 123, "(3,4)"),
                           (427, 48, "(1,9)"), (577, 93, "(6,6)"), (667, 168, "(9,1)")):
            art += _dot(x, y) + _label(min(x+25, 683), y-12, name)
        return _figure(key, "Two blind spots", "Equal products mask a trade. A fixed sum can skip a feasible middle.", art)
    if key == "cliff":
        art = (_label(169, 33, "4121S − 5024N") + _line("M32 117H311", "#c85a32", 8)
               + _line("M162 117H311", "#0f5c6e", 9) + _label(162, 157, "0") + _label(282, 157, "5024")
               + _line("M162 96v41M282 96v41") + _label(173, 194, "One compression freed")
               + '<path d="M398 118l104 -42l112 42v46l-104 44l-112 -44Z" fill="#abe1d8"/>'
               + _line("M398 118l112 44l104 -44M510 162v46M432 132V39", "#164553")
               + _dot(432, 39) + _label(552, 45, "Copy (1,1,30)") + _label(512, 127, "6 × 6 × 3"))
        return _figure(key, "Ceiling cliff", "Zero slack passes. Copy exceeds the Gamma limit tenfold.", art)
    if key == "fan":
        art = (_line("M50 20V184H680M66 184L654 24") + _line("M66 104H654", "#bd4628")
               + _line("M66 184Q286.5 184 507 4", "#946016") + _dot(360, 104)
               + _label(370, 62, "(128,256)") + _label(611, 210, "Input size") + _label(63, 16, "Cost"))
        art += _label(600, 94, "Constant") + _label(515, 46, "Quadratic") + _label(652, 22, "Linear")
        return _figure(key, "Scaling fan", "All three models agree at 128. Sample both sides to distinguish their slopes.", art)
    raise ValueError(key)


def calculus_diagram(key: str) -> str:
    if key == "bridge":
        art = ""
        for i, (name, _, tool) in enumerate(_CONCEPTS):
            y = 27 + 33*i
            art += _label(195, y, name) + _line(f"M390 {y-5}h70l-7 -6m7 6l-7 6") + _label(578, y, tool)
        return _figure(key, "Measurement bridge", "Choose an instrument for the change you want to isolate.", art)
    if key == "guards":
        art = (
            _box(24, 6, 316, 32) + _label(182, 28, "1 · Eligibility")
            + _line("M182 38V54m-5 -5l5 5 5 -5")
            + _box(57, 55, 250, 32, "#caefe7") + _label(182, 77, "2 · Matching key")
            + _line("M136 87V117m-5 -5l5 5 5 -5")
            + _box(43, 118, 186, 34, "#caefe7") + _label(136, 141, "3 · Fraction cells")
            + _line("M272 87V99H244V169m-5 -5l5 5 5 -5", "#a84124")
            + _label(293, 125, "Contracts") + _label(293, 145, "differ")
            + _box(24, 170, 316, 40, "#ffdfcd") + _label(182, 196, "MODEL_SHIFT_CONFOUND")
            + _label(534, 23, "Quiet evening · deliveries ↑")
            + '<path d="M430 144H570V48H684V175H430Z" fill="#e2e4e6"/>'
            + _line("M398 38V175H684", "#475768", 2)
            + _line("M430 144H570V48H684", "#087268", 5)
            + _dot(430, 144, 8, "#087268") + _label(454, 134, "D")
            + _dot(570, 48, 8, "#087268") + _label(550, 54, "B")
            + _dot(570, 96, 6, "#697482") + _label(550, 102, "A")
            + _dot(640, 96, 6, "#697482") + _label(633, 127, "C pruned")
            + _label(430, 193, "6") + _label(570, 193, "8") + _label(640, 193, "9")
            + _label(377, 54, "21") + _label(377, 102, "20") + _label(377, 150, "19")
            + _label(540, 214, "Bytes →")
        )
        return _figure(key, "Four guards", "Only eligible entries with matching keys reach cell comparison.", art)
    if key == "ratio":
        art = (
            '<rect x="70" y="35" width="240" height="140" fill="#caefe7"/>'
            + _line("M70 35V175H310")
            + '<g stroke-dasharray="6 5">' + _line("M70 35H310V175")
            + _line("M70 115H270V175", "#a84124", 2) + '</g>'
            + _label(190, 68, "Target 6 × 7") + _dot(270, 115)
            + _label(237, 103, "(5,3)") + _label(44, 121, "3/7")
            + _label(270, 198, "5/6") + _label(90, 198, "z = (0,0)")
            + _label(422, 43, "5/6 · binding") + _label(422, 115, "3/7 · spare")
            + _box(370, 54, 252, 24, "#f5ebd7") + _box(370, 54, 210, 24, "#c85a32")
            + _box(370, 126, 252, 24, "#f5ebd7") + _box(370, 126, 108, 24, "#21867a")
            + _line("M622 34V161", "#182633", 3) + _label(622, 23, "1")
            + _label(657, 72, "6/6") + _label(657, 144, "7/7")
            + _label(526, 197, "Largest share = 5/6 ≤ 1 (fits)")
        )
        return _figure(key, "Target ratio", "For (5,3) against (6,7), work uses the largest share.", art)
    if key == "yukon":
        art = _line("M90 110H183V39H248M183 110H248M183 110V182H248")
        for i, pointer in enumerate(("/description", "/tracks/0/description", "/indexedTracks/trackTemplate")):
            art += _box(248, 13+71*i, 440, 52) + _label(468, 45+71*i, f"v{i+1}   {pointer}")
        return _figure(key, "Yukon pointers", "Follow the version to the description or indexed template.", art + _label(54, 115, "Root"))
    raise ValueError(key)


_DOSSIERS = (
    ("Minimize signature bytes, then program bytes", "Stateless key and universal verifier limits", "A short mean can hide signing tails."),
    ("Minimize prover cycles and opening-proof bytes", "Binding and hiding at 120 bits for 128 openings", "Changing a tariff can reverse the order."),
    ("Minimize prover seconds and proof bytes", "Check recursive outputs under the track caps", "The final proof can hide a larger intermediate."),
    ("Minimize cycles, bits and length multiplier", "Cover every dimension through the cutoff", "Summary rounding can hide a trade."),
    ("Minimize U, online bit-work across both servers", "Meet all six bounds and privacy together", "Probes and bit-work count different operations."),
    ("Minimize average Toffoli count × peak qubits", "Implement reversible point addition", "Equal products can demand different widths."),
    ("Minimize synthetic agreement latency in ns", "Prove the fixed certificate and pass evaluation", "The scenario weights can differ in production."),
)


_CASE_PLATES: tuple[tuple[str, str, str], ...] = (
    (
        "case-1-shrincs-golf",
        "A self-supporting brass Merkle tree rests on its leaves atop a limestone loggia pedestal. It has 31 orbs, 15 Y-junctions and no vertical support poles. The eleventh leaf glows cobalt between ten brass leaves on the left and five on the right. Four illuminated edges lead from index 10 (1010₂) to the apex root.",
        "Binary Merkle authentication · Trace four edges from leaf eleven to the root.",
    ),
    (
        "case-2-commit-golf",
        "Two cobalt and six seafoam orbs form eight leaves. Four first-level joints feed two second-level joints and one royal-blue root orb. The glowing cobalt path merges without dangling strings.",
        "Vector commitment · Two cobalt leaves share a path to one root.",
    ),
    (
        "case-3-recursion-fast",
        "On the rotunda oak bench a brass rail carries 6 × 9 = 54 tiles in nine rows of six, then 6 × 6 = 36 tiles, then 3 × 3 × 3 = 27 cubes and one faceted cobalt jewel in concentric brass rings. Only the open cap schedule lies beside the rail.",
        "Recursive proof compression · Follow 54 → 36 → 27 → 1 along the rail.",
    ),
    (
        "case-4-hermite-svp",
        "A sheared lattice of 2 × 2 × 2 cells on a terrace plinth has 27 nodes and 54 segments. Twelve straight unbroken brass edges frame collinear seafoam interior rods. All 25 brass and two glowing cobalt spheres sit on grid vertices. The royal-blue rod joining the cobalt endpoints represents the primitive diagonal lattice vector (1, 0, 1). The roughly 95° shear makes it longer than a basis edge. A shortest sum of these two basis vectors would require at least 120° between them.",
        "Primitive diagonal · Trace (1, 0, 1) across the 27 nodes and 54 segments.",
    ),
    (
        "case-5-doubly-efficient-pir",
        "Two separate server racks have six shelves each. The left probe selects shelf 2 and the right selects shelf 5. Two beaded channels feed one client basin.",
        "Private retrieval · Probes at different shelf heights feed the same client.",
    ),
    (
        "case-6-ecdsafail-challenge",
        "Five vertical CCNOT rods each engage three of the four horizontal qubit rails. Every ring sits on a wire. One secant rod crosses one sculpted curve ribbon at three collinear cobalt spheres.",
        "Circuit and curve · Five CCNOT gates accompany a secant through three marked points.",
    ),
    (
        "case-7-consensus-fast-public",
        "Seven medallions form a regular heptagon. Six cords meet each vertex, giving 21 straight taut cords. Two glowing blue messenger beads travel along the cords.",
        "Complete consensus graph · Seven peers share twenty-one direct links.",
    ),
)


def case_dossier_card(
    case_name: str,
    route: Callable[[str], str] | None = None,
    plate_src: Callable[[str], str] = lambda name: "assets/" + name,
) -> str:
    import how_to_rate

    repo = "Layr-Labs/" + case_name
    if repo not in tuple(_PINS)[:7]:
        raise ValueError(case_name)
    index = tuple(_PINS).index(repo)
    revision, instant = _PINS[repo]
    axes, guard, risk = _DOSSIERS[index]
    stem, alt, caption = _CASE_PLATES[index]
    src = escape(plate_src(stem + ".webp"))
    case = next(item for item in how_to_rate.cases() if item.name == case_name)
    pills = []
    guides = {guide.concept: i for i, guide in enumerate(how_to_rate.concepts())}
    for concept in case.concepts:
        i = guides[concept]
        theme = _RAYS[i]
        name, key, _ = _CONCEPTS[i]
        href = route("#" + key) if route else "#" + key
        pills.append(f'<a class="pill" data-theme="{theme}" href="{escape(href)}">'
                     f'{theme_icon_svg(theme)}{escape(name)}</a>')
    title = f"{index+1:02} · {case_name}"
    return ('<article class="dossier">' +
            visual_beacon("webp", f"webp-{stem}", f"{title} · {caption}") +
            f'<figure class="dossier-plate" id="webp-{stem}">'
            f'<img width="1248" height="832" src="{src}" alt="{escape(alt)}">'
            f'{math_ledger_html(stem + ".webp")}<figcaption>{escape(caption)}</figcaption></figure>'
            f'<div class="dossier-body"><strong>{title}</strong>'
            f'<p>{axes}.</p><p><strong>Entry</strong> · {guard}.</p><p><strong>Risk</strong> · {risk}</p>'
            f'<a href="https://github.com/{repo}/tree/{revision}">{repo} · {revision}</a> '
            f'<time datetime="{instant}">{instant}</time><div>{"".join(pills)}</div></div></article>')


def cases_proofs_diagram(key: str) -> str:
    if key == "prism":
        art = _line("M15 111H204", "#996019", 6) + '<path d="M136 160L204 30L274 160Z" fill="#abe7df"/>'
        for i, label in enumerate(("ΔM · scope", "ΔA · structure", "Δθ₀ · tuning", "ΔI · realization")):
            y = 31+i*43
            art += _line(f"M241 110L457 {y}", "#c85a32" if i%2 else "#0f5c6e") + _label(565, y+5, label)
        return _figure(key, "Savings prism", "Keep proof reuse separate from the four measured changes.",
                       art + _label(315, 202, "✦ Proof credit"))
    if key == "harness":
        art = _line("M185 59H535V160H185Z")
        for i, name in enumerate(("Contract · premises", "Panel · inputs", "Cost · counters", "Consumer · limits")):
            x, y = 185+350*(i%2), 59+101*(i//2)
            art += _box(x-119, y-31, 238, 62, "#c2eee1") + _label(x, y+5, name) + _dot(x-104, y-18, 5)
        return _figure(key, "Harness blueprint", "Freeze the contract and workload before charging the consumer.", art)
    if key == "kernel":
        art = _label(360, 28, "Lean 4.33.1 · Init only · 28 results")
        for i, (module, names) in enumerate(_PROOFS.items()):
            x = 119 + 240*i
            art += _box(x-113, 44, 226, 379, "#d5eee9" if i%2 else "#ffedc7") + _label(x, 71, module)
            art += "".join(_label(x, 101+24*j, name) for j, name in enumerate(names.split()))
        art += _label(360, 456, "Allowed · propext, Classical.choice, Quot.sound")
        return _figure(key, "Kernel shelves", "Read each axiom report for actual dependencies. The allowed set is an upper bound.", art, 482)
    if key == "receipt":
        art = _trail(("Identity", "Meaning", "Observation", "Decision", "Explanation", "Replay"))
        art += _line("M651 147V181H63V149l-7 9m7 -9l7 9", "#c85a32") + _label(360, 208, "Recheck the original inputs")
        return _figure(key, "Replay receipt", "Carry the observation and its meaning into the final decision.", art)
    raise ValueError(key)


# Ray order also follows the concept guides, independently of chapter order.
PAGE_THEMES = {
    "index": "network", "vision": "shield", "cases-and-proofs": "crystals",
    "pitfalls": "cube", "calculus": "nautilus", "concepts": "gear",
}
_RAYS = tuple(PAGE_THEMES.values())
_NAMES = ("Constellation Graph", "Keyhole Shield", "Three Quartz Crystals",
          "Isometric Wireframe Box", "Chambered Nautilus Spiral", "Twelve-Tooth Precision Gear")
_PALETTES = (
    "#7a3e08 #c46d19 #fdf3e1 #ffe3b3 #2a1d10 #ffd28a",
    "#17495c #b88318 #eef5f6 #fae8b4 #142b38 #ffd782",
    "#0d5856 #18847e #e8f6f3 #bfece4 #102b2b #99efe3",
    "#164970 #2474a6 #eaf3fa #c8e3f8 #132638 #9fd4ff",
    "#6e470b #b87c18 #fbf3e2 #fae1ab #261e10 #ffd984",
    "#843118 #c85a32 #fceee7 #ffd5c2 #2c1914 #ffb997",
)


def _nautilus() -> str:
    # Each quarter turn expands the radius by the golden ratio.
    def point(angle: float) -> str:
        radius = 23 * 1.618034 ** ((angle - 720) / 90)
        return f"{27 + radius*cos(radians(angle)):.2f} {30 + radius*sin(radians(angle)):.2f}"

    coil = "M" + " ".join(point(a) for a in range(-180, 721, 5))
    chambers = "".join(f"M{point(a-360)}Q{point(a-125)} {point(a)}" for a in range(400, 721, 40))
    return (f'<path d="{coil}L{point(360)}Z" fill="var(--theme-glow)" fill-opacity=".26"/>'
            f'<path d="{chambers}" stroke-width="1.7"/>')


def theme_icon_svg(theme: str, size: int = 24) -> str:
    if theme == "network":
        nodes = ((7, 18), (18, 7), (29, 21), (48, 10), (51, 35), (32, 49), (16, 35), (6, 48))
        art = '<path d="M7 18L18 7L29 21L48 10L51 35L29 21L16 35L6 48M7 18L16 35L32 49L51 35M29 21L32 49"/>'
        for x, y in nodes:
            art += _dot(x, y, 6, "var(--theme-glow)") + _dot(x, y, 4, "currentColor")
    elif theme == "shield":
        art = ('<path d="M28 3Q39 10 49 10Q50 42 28 53Q6 42 7 10Q17 10 28 3Z"/>'
               '<path d="M28 9L43 15Q43 37 28 46Q13 37 13 15Z" stroke-width="2"/>'
               '<path d="M25 28A6 6 0 1 1 31 28L34 37H22Z" fill="currentColor" stroke="none"/>')
    elif theme == "crystals":
        art = "".join(
            f'<g transform="rotate({angle} 28 49)"><path d="M19 48V{tip+10}L28 {tip}L37 {tip+10}V48L28 52Z" '
            f'fill="var(--theme-wash)"/><path d="M19 {tip+10}l9 5 9 -5M28 {tip+15}V52" stroke-width="2"/></g>'
            for angle, tip in ((-32, 17), (32, 14), (0, 3)))
    elif theme == "cube":
        art = ('<path d="M28 4V28L7 40M28 28L49 40" opacity=".4" stroke-dasharray="3 4"/>'
               '<path d="M28 4L49 16V40L28 52L7 40V16ZM7 16L28 28L49 16M28 28V52"/>')
    elif theme == "nautilus":
        art = _nautilus()
    elif theme == "gear":
        teeth = "".join(f'<path transform="rotate({i*30} 28 28)" d="M23 10L24 3H32L33 10" '
                        'fill="currentColor" stroke-width="1"/>' for i in range(12))
        art = (teeth + '<circle cx="28" cy="28" r="19"/><circle cx="28" cy="28" r="14" stroke-width="2"/>'
               '<circle cx="28" cy="28" r="6"/>')
    else:
        raise ValueError(theme)
    return (f'<svg class="prism-icon" data-theme="{theme}" width="{size}" height="{size}" viewBox="0 0 56 56" '
            'aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="3.5" '
            f'stroke-linejoin="round" stroke-linecap="round">{art}</svg>')


_CHAPTER_CRESTS: dict[str, tuple[str, str, str]] = {
    "index": ("prism", "Atlas Emblem · Optical Prism",
              "Split one benchmark question into six dimensions of progress"),
    "vision": ("lighthouse", "Part I Emblem · Coastal Lighthouse",
               "Trace a verified claim from the instrument all the way to the receiver"),
    "concepts": ("atelier", "Part II Emblem · Workshop Guildhouse",
                 "Ask six independent questions without averaging away their distinctions"),
    "pitfalls": ("cliff", "Part III Emblem · Cliffside Warning Pennant",
                 "Spot counter mixes, scalar blind spots, ceiling cliffs, and rounding collisions"),
    "calculus": ("calipers", "Part IV (1) Emblem · Brass Vernier Calipers",
                 "Check eligibility, keep the exact frontier, fit budgets, and attribute savings"),
    "cases-and-proofs": ("balance", "Part IV (2) Emblem · Two-Pan Kernel Balance",
                         "Read seven pinned case dossiers beside 28 machine-checked Lean 4 results"),
}
CHAPTER_ICONS: dict[str, str] = {slug: crest[0] for slug, crest in _CHAPTER_CRESTS.items()}


def chapter_icon_svg(slug: str, size: int = 24) -> str:
    if slug not in CHAPTER_ICONS:
        raise ValueError(slug)
    icon = CHAPTER_ICONS[slug]
    if icon == "prism":
        art = ('<path d="M13 45L28 9L43 45Z" fill="var(--theme-wash)"/>'
               '<path d="M19 30L33 21M19 30L36 28M19 30L39 35" stroke-width="2"/>'
               '<path d="M4 30H19M33 21L52 12M36 28H53M39 35L52 44"/>')
    elif icon == "lighthouse":
        art = ('<path d="M21 16L5 11M21 19L6 23M35 16L51 11M35 19L50 23" stroke-width="2.6"/>'
               '<path d="M19 48L23 22H33L37 48Z" fill="var(--theme-wash)"/>'
               '<rect x="24" y="14" width="8" height="8" fill="var(--theme-glow)"/>'
               '<path d="M21 14L28 7L35 14ZM20 22H36M21 35H35M11 48H45"/>')
    elif icon == "atelier":
        art = ('<rect x="10" y="24" width="36" height="24" fill="var(--theme-wash)"/>'
               '<path d="M6 24L28 8L50 24Z" fill="var(--theme-glow)"/>'
               '<circle cx="28" cy="18" r="3" fill="currentColor" stroke="none"/>'
               '<path d="M17 48V35a4 4 0 0 1 8 0V48M31 48V35a4 4 0 0 1 8 0V48M6 48H50" stroke-width="2.6"/>')
    elif icon == "cliff":
        art = ('<path d="M5 34H33L29 43L31 50H5Z" fill="var(--theme-wash)"/>'
               '<path d="M14 9L34 15L14 21Z" fill="var(--theme-glow)"/><path d="M14 34V8"/>'
               '<circle cx="29" cy="28" r="4.5" fill="var(--theme-glow)"/>'
               '<path d="M39 34Q47 36 49 48" stroke-width="2.5" stroke-dasharray="3 4" stroke-linecap="butt"/>')
    elif icon == "calipers":
        art = ('<path d="M7 15H50V23H15V47L7 40Z" fill="var(--theme-wash)"/>'
               '<path d="M31 25V47L39 40V25Z" fill="var(--theme-wash)"/>'
               '<rect x="29" y="13" width="12" height="12" rx="2" fill="var(--theme-glow)"/>'
               '<path d="M22 15v3M44 15v3" stroke-width="2.2"/>')
    else:
        art = ('<path d="M28 12V48M18 48H38M11 16H45"/>'
               '<circle cx="28" cy="9" r="3.5" fill="var(--theme-glow)"/>'
               '<path d="M11 16L5 32M11 16L17 32M45 16L39 32M45 16L51 32" stroke-width="2.2"/>'
               '<path d="M4 32H18Q11 40 4 32ZM38 32H52Q45 40 38 32Z" fill="var(--theme-wash)"/>')
    return (f'<svg class="prism-icon chapter-icon" data-chapter-icon="{icon}" width="{size}" height="{size}" '
            'viewBox="0 0 56 56" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" '
            f'stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round">{art}</svg>')


def theme_crest(slug: str) -> str:
    _, label, motto = _CHAPTER_CRESTS[slug]
    return (f'<div class="crest">{chapter_icon_svg(slug, 44)}<div><small>{escape(label)}</small>'
            f'<br><strong>{escape(motto)}</strong></div></div>')


def sidebar_nav_html(slug: str, sitemap_anchors: Mapping[str, tuple[tuple[int, str, str], ...]],
                     route: Callable[[str], str], bundle: bool = False) -> str:
    spec = next(page for page in PAGES if page.slug == slug)
    rows = sitemap_anchors[slug]

    def link(key: str, label: str, icon: str, *, lab: bool = False, size: int = 16) -> str:
        theme = f' data-theme="{icon}"' if icon in _RAYS else ""
        badge = theme_icon_svg(icon, size) if theme else chapter_icon_svg(icon, size)
        tag = '<small class="nav-tag">Lab</small>' if lab else ""
        return (f'<a href="{escape(route("#" + key))}"{theme}>{badge}'
                f'<span>{escape(label)}</span>{tag}</a>')

    def case_list() -> str:
        import how_to_rate

        themes = {guide.concept: theme for guide, theme in zip(how_to_rate.concepts(), _RAYS, strict=True)}
        leads = {case.name: themes[case.concepts[0]] for case in how_to_rate.cases()}
        items = []
        headings = [(title, anchor) for level, title, anchor in rows if level == 4]
        for number, (name, key) in enumerate(headings, 1):
            item = link(key, f"{number:02} · {name}", leads[name], size=14)
            items.append(f"<li>{item}</li>")
        return '<ul class="nav-subsections" role="list">' + "".join(items) + "</ul>"

    sections: list[str] = []
    if slug == "index":
        sections.extend((link(next(key for level, _, key in rows if level == 1), "Overview", slug),
                         link("webp-three-worlds-observatory", "Three Worlds Observatory", "network"),
                         link("play-budget", "Delivery-Box Lab", "cube", lab=True),
                         link("box-story", "Four-Part Harbor Story", "calculus")))
    else:
        icons = {
            "vision": ("vision", "shield"),
            "concepts": _RAYS,
            "pitfalls": ("shield", "pitfalls", "nautilus", "cube"),
            "calculus": ("index", "shield", "cube", "nautilus", "crystals"),
            "cases-and-proofs": ("cases-and-proofs", "cube", "gear", "crystals", "shield"),
        }
        labs = {
            "vision": ("play-claim", "Claim Delivery Lab", "shield"),
            "concepts": ("play-scaling", "Scaling Crossover Lab", "nautilus"),
            "pitfalls": ("play-loupe", "Quantization Loupe Lab", "calculus"),
            "calculus": ("play-waterfall", "Attribution Waterfall Lab", "gear"),
            "cases-and-proofs": ("play-auditor", "Manifest Auditor Lab", "cases-and-proofs"),
        }
        if slug == "calculus":
            sections.append(link("calculus-pipeline", "Four-Stage Pipeline", slug))
        headings = [(name, key) for level, name, key in rows if level == 3]
        for (name, key), icon in zip(headings, icons[slug], strict=True):
            item = link(key, name, icon)
            if key == "seven-case-studies":
                item += case_list()
            sections.append(item)
            if key == "attribution-across-a-panel":
                sections.append(link(*labs[slug], lab=True))
        if slug != "calculus":
            sections.append(link(*labs[slug], lab=True))

    parts = [f'<div class="nav-head">{chapter_icon_svg(slug, 22)}<div><small>Atlas Guide</small>'
             f'<strong>{escape(spec.nav_label)}</strong></div></div>', '<ul class="nav-chapters" role="list">']
    for page in PAGES:
        active = page.slug == slug
        current = ' aria-current="page"' if active and not bundle else ""
        theme = PAGE_THEMES[page.slug]
        parts.append(f'<li class="nav-chapter" data-theme="{theme}">'
                     f'<a class="nav-chapter-link" data-nav="{page.slug}" href="{escape(route(page.slug))}"'
                     f'{current} data-theme="{theme}">{chapter_icon_svg(page.slug, 18)}'
                     f'<span>{escape(page.nav_label)}</span></a>')
        if active:
            parts.append(f'<ul class="nav-sections" role="list" aria-label="{escape(page.nav_label)} sections">')
            parts.extend(f"<li>{section}</li>" for section in sections)
            parts.append("</ul>")
        parts.append("</li>")
    return "".join(parts) + "</ul>"


def prism_rays_html(links: Mapping[str, str]) -> str:
    labels = {p.slug: escape(p.nav_label) for p in PAGES}
    rays = []
    for i, (slug, theme) in enumerate(PAGE_THEMES.items()):
        title, key, tool = _CONCEPTS[i]
        rays.append(f'<div class="ray" data-theme="{theme}">'
                    f'<a href="{escape(links[key])}">{theme_icon_svg(theme, 40)} {escape(title)}</a>'
                    f'<small>{escape(tool)}</small>'
                    f'<a class="ray-chapter" href="{escape(links[slug])}">'
                    f'{chapter_icon_svg(slug, 18)} {labels[slug]}</a></div>')
    return ('<div class="prism"><strong>Six Rays from Cali\'s Prism</strong>'
            '<div class="atlas-grid">' + "".join(rays) + "</div></div>")


def concept_crest(ordinal: int) -> str:
    import how_to_rate

    i = ordinal - 1
    theme = _RAYS[i]
    question = how_to_rate.concepts()[i].question
    return (f'<div class="crest" data-theme="{theme}">{theme_icon_svg(theme, 44)}'
            f'<div><small>Ray {i+1} · {_NAMES[i]}</small><br>'
            f'<strong>{escape(question)}</strong><br>{_CONCEPTS[i][2]}</div></div>')


_CALCULUS_STAGES = (
    (
        "calculus-stage-1-eligibility", "1 · Eligibility", "#eligibility-and-exact-frontiers",
        "Check the contract · Contract & compare",
        "In a sunlit stone observatory gatehouse, Cali slides the hollow triangular bit of the gatehouse key point up into the matching slot. An open contract ledger lies beside an upright hollow triangular gauge. Two chests with seafoam triangular pegs pass through the arch. A chest with a terracotta square peg stays on the side bench.",
        "Check the executable, witness, and contract card before any ranking begins; mismatched cards stay outside the gate.",
    ),
    (
        "calculus-stage-2-exact-frontier", "2 · Exact Frontier", "#eligibility-and-exact-frontiers",
        "Prune dominated rows · frontier(entries)",
        "In a sunlit coastal stone observatory loggia, Cali aligns the horizontal hairline of a magnifying glass across the shoulders of the equal-height center pair. Four flat-based seafoam beryl columns survive on the front ledge, including both twins. Two rough grey dominated blocks sit on the rear step.",
        "Keep every eligible entry with no strict dominator along the aligned panel, including equivalent ties; "
        "shaded dominated rows fall behind the step edge.",
    ),
    (
        "calculus-stage-3-chebyshev-box", "3 · Chebyshev Box", "#consumer-budgets",
        "Set consumer limits · chebyshev(x, t, z) ≤ 1",
        "In a sunlit observatory drafting gallery, a golden star pin marks origin z on an engraved teak grid. Clamped perpendicular sliding brass rails meet at target t. One seafoam beryl lies inside and one golden-amber topaz lies beyond the right rail. Four tacks secure the chart. Cali seats a 90° try square flush at t with six brass rivets visible on top of the teak stock.",
        "Anchor an ideal origin below the data and bound every axis at once; only candidates with largest normalized "
        "ratio at most one fit inside the frame.",
    ),
    (
        "calculus-stage-4-attribution", "4 · Four-Stage Attribution", "#attribution-across-a-panel",
        "Allocate savings · ΔM + ΔA + Δθ₀ + ΔI",
        "In a sunlit Chambered Nautilus gallery, five calm foreground glass columns descend above four closed brass T-handle stopcocks. Four smooth, double-pointed hexagonal violet-cobalt prisms mark the drops beside the Keyhole Shield, Constellation Graph, Chambered Nautilus and 12-tooth Precision Gear in order. A horizontal brass equilibrium pipe joins two elevated equal-level companions behind columns 3–5 without U-siphons. Cali rests a spirit level across both rear rims. The open chart lies flat on the right tabletop.",
        "Step through four telescoping differences ΔM, ΔA, Δθ₀, and ΔI while holding companion workloads flat across "
        "target-only tuning.",
    ),
)


def nautilus_calculus_html(
    plate_src: Callable[[str], str] = lambda name: "assets/" + name,
    route: Callable[[str], str] = lambda url: url,
) -> str:
    rail = []
    panels = []
    for stem, title, target, detail, alt, prose in _CALCULUS_STAGES:
        href = escape(route(target))
        uid = f"webp-{stem}"
        src = escape(plate_src(stem + ".webp"))
        rail.append(
            f'<li><a href="{href}"><strong>{chapter_icon_svg("calculus")} {escape(title)}</strong>'
            f'<span>{escape(detail)}</span></a></li>'
        )
        panels.append(
            visual_beacon("webp", uid, f"{title} · {prose}")
            + f'<figure class="comic-panel" id="{uid}"><img width="1248" height="832" src="{src}" '
            f'alt="{escape(alt)}">{math_ledger_html(stem + ".webp")}<figcaption><strong>{escape(title)}.</strong> {escape(prose)} '
            f'<a class="stage-jump" href="{href}">Read stage →</a></figcaption></figure>'
        )
    return ('<div class="picture-story calculus-story" id="calculus-pipeline">'
            f'<div class="calculus-head">{chapter_icon_svg("calculus", 44)}'
            '<div><small>Four-Stage Rating Pipeline</small><br>'
            '<strong>Eligibility → Exact Frontier → Chebyshev Box → Four-Stage Attribution</strong></div></div>'
            f'<ol class="calculus-rail" aria-label="Four-stage rating pipeline">{"".join(rail)}</ol>'
            f'<div class="atlas-grid comic">{"".join(panels)}</div></div>')


def _theme_style() -> str:
    names = ("ink", "accent", "wash", "glow", "strip", "num")
    rules = []
    for theme, palette in zip(_RAYS, _PALETTES, strict=True):
        props = ";".join(f"--theme-{key}:{color}" for key, color in zip(names, palette.split(), strict=True))
        rules.append(f'[data-theme="{theme}"]{{{props}}}')
    return "\n".join(rules)


VISUAL_STYLE: str = _theme_style() + """
figure:has(>.math-ledger){display:flex;flex-direction:column}
figure>.math-ledger{order:2}
figure:has(>.math-ledger)>figcaption{order:1}
figure:has(>.math-ledger)>img{order:0}
.math-ledger{margin-block:1rem;padding:clamp(.65rem,2vw,1.1rem);background:#fff6e2;color:#39352e;border:1px solid #d5be96;border-radius:.6rem;overflow-wrap:anywhere}
.math-ledger .math-formula{margin:0 0 .4rem;color:#70401d;font:1.1rem/1.35 Georgia,serif}
.math-ledger .math-list{display:grid;gap:.35rem;margin:0;padding-left:1.25rem;font: .94rem/1.5 system-ui,sans-serif}
.math-ledger .math-list li{margin:0;min-width:0}
@media print{.math-ledger{break-inside:avoid;background:white;color:black}}
.prism-icon{vertical-align:middle;flex:none;color:var(--theme-ink);filter:drop-shadow(0 1px 3px var(--theme-glow))}
.crest,.ray,.dossier .pill{display:flex;align-items:center;gap:.85rem;padding:1rem;margin:1rem 0;
  background:var(--theme-wash);color:var(--theme-ink);border:1px solid var(--theme-accent);
  border-radius:1rem;font:1rem/1.5 system-ui,sans-serif}
.crest .prism-icon,.ray a:first-child .prism-icon{background:var(--theme-glow);border-radius:50%;padding:.4rem}
.crest{border-left-width:5px}
.prism>strong{font-size:1.55rem;color:var(--theme-ink)}
.prism .atlas-grid{grid-template-columns:repeat(auto-fit,minmax(min(100%,19rem),1fr))}
.prism .ray{display:grid;align-content:start;margin:0;gap:.5rem}
.prism .ray a{background:transparent;color:var(--theme-ink);padding:0;border:0}
.prism .ray a:first-child{display:flex;align-items:center;gap:.65rem;font-weight:bold;font-size:1.12rem;line-height:1.3}
.prism .ray a.ray-chapter{display:inline-flex;align-items:center;gap:.4rem;font-weight:650;font-size:.92rem}
.prism .ray:hover,.dossier .pill:hover{background:var(--theme-glow)}
.dossier .pill{display:inline-flex;max-width:100%;box-sizing:border-box;margin:.4rem .3rem .4rem 0;padding:.35rem .7rem;border-radius:2rem;gap:.4rem}
.dossier .pill svg{width:24px;margin:0}
@media(min-width:64rem){.prism .atlas-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}

.plate,.atlas-figure,.dossier,.cali,[data-playground],.comic figure {
  box-sizing:border-box; margin:1.3rem auto; padding:clamp(.65rem,2vw,1.3rem);
  background:#fbf8f1; color:#182633; border:1px solid #c79d58; border-radius:1rem;
  font-family:system-ui,sans-serif; overflow-wrap:anywhere; min-width:0;
}
.plate {max-width:78rem;width:100%;margin:1.6rem 0}
.atlas-figure {width:100%;max-width:78rem}
.picture-story{max-width:78rem;margin:1.6rem auto}
.picture-story>strong{display:block;font:700 1.4rem/1.35 system-ui,sans-serif;color:var(--theme-ink);margin-bottom:.75rem}
.plate img,.comic img,.atlas-art {display:block;width:100%;height:auto;margin:auto}
.plate img,.comic img {border-radius:.7rem}
.atlas-art {fill:#182633;font:16px system-ui,sans-serif}
.atlas-art text {font:16px system-ui,sans-serif;fill:#182633}
[data-playground] {width:100%;max-width:78rem}
.art-scroll,[data-playground] {overflow-x:auto}
.art-scroll svg {min-width:48rem;width:100%}
[data-playground] svg {min-width:34rem;max-width:72rem}
[hidden].atlas-art,[data-playground] [hidden] {display:none!important}
.atlas-grid {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,13rem),1fr));gap:.8rem;margin-block:1rem}
.atlas-grid a,.dossier {display:block;padding:1rem;border-radius:.75rem;border:1px solid #0f5c6e;
  color:#0f5c6e;background:#fbf8f1;border-top:5px solid #d9822b}
.dossier{display:flex;flex-wrap:wrap;align-items:center;gap:1.35rem;max-width:78rem;width:100%;padding:1.25rem}
.dossier-plate{flex:1.25 1 24rem;min-width:0}
.dossier-body{flex:1 1 19rem;min-width:0}
.dossier .dossier-plate img{display:block;width:100%;height:auto;border-radius:.75rem}
.atlas .dossier-plate figcaption{padding-top:.55rem;font-size:.93rem;line-height:1.45;color:#334655}
@media print{.dossier{break-inside:avoid}}
.atlas-grid a:hover {background:#d3f0e9}
.comic a.stage-jump{display:inline-flex;align-items:center;padding:.15rem .65rem;margin-left:.35rem;
  border-radius:2rem;border:1px solid var(--theme-accent);border-top-width:1px;background:var(--theme-wash);
  color:var(--theme-ink);font-weight:650;font-size:.88rem;text-decoration:none;white-space:nowrap}
.comic a.stage-jump:hover{background:var(--theme-glow)}
.calculus-story{color:var(--theme-ink);font:1rem/1.5 system-ui,sans-serif}
.calculus-head,.calculus-rail strong{display:flex;align-items:center;gap:.6rem}
.calculus-head{font-size:1.2rem}
.calculus-rail{display:grid;list-style:none;padding:0;gap:1rem}
.calculus-rail li{position:relative;margin:0}
.calculus-rail a{display:grid;align-content:start;height:100%;box-sizing:border-box;gap:.4rem;padding:.75rem;
  color:var(--theme-ink);background:var(--theme-wash);border:1px solid var(--theme-accent);
  border-radius:.8rem;text-decoration:none}
.calculus-rail a:hover{background:var(--theme-glow)}
.calculus-rail span{font-size:.92rem}
.calculus-story .prism-icon{flex:none;color:var(--theme-accent)}
@media(min-width:42rem){.calculus-rail{grid-template-columns:repeat(2,minmax(0,1fr))}
  .calculus-rail li:not(:last-child):after{content:"";position:absolute;top:50%;left:100%;width:1rem;
    border-top:3px solid var(--theme-accent)}
  .calculus-rail li:nth-child(2):after{display:none}}
@media(min-width:64rem){.calculus-rail{grid-template-columns:repeat(4,minmax(0,1fr))}
  .calculus-rail li:nth-child(2):after{display:block}}
@media print{.calculus-rail li,.calculus-story figure{break-inside:avoid}}
.atlas-grid.comic {grid-template-columns:repeat(auto-fit,minmax(min(100%,28rem),1fr));gap:1.25rem}
.dossier a {overflow-wrap:anywhere}
.atlas-figure figcaption,.plate figcaption,.comic figcaption {padding-top:.75rem;line-height:1.55}
@media(min-width:42rem){.atlas-grid.comic{grid-template-columns:repeat(2,minmax(0,1fr))}}
.cali {position:static;pointer-events:auto;display:flex;align-items:center;flex-direction:row;flex-wrap:wrap;
  gap:1rem;max-width:none;margin:1.3rem auto;padding:clamp(.65rem,2vw,1.3rem);background:#fbf8f1;
  border:1px solid #c79d58;border-radius:1rem}
.cali svg {flex:0 1 22rem;max-width:26rem;margin:0}
.cali>div {flex:1 1 12rem;min-width:0}
.atlas .cali-juggler-num{font-size:15px;font-weight:bold}
.cali button {display:none}
.cali-floating .cali button {display:inline-block}
.cali-floating .cali-count {display:inline-block}
.cali-floating .cali {position:fixed;width:auto;left:clamp(.75rem,2.2vw,1.75rem);bottom:clamp(.75rem,2.2vw,1.5rem);z-index:30;
  align-items:flex-end;flex-wrap:nowrap;flex-direction:row;gap:.75rem;max-width:min(33rem,calc(100vw - 1.5rem));
  margin:0;padding:0;background:transparent;border:0;box-shadow:none;pointer-events:none}
.cali-floating .cali svg {flex:0 0 clamp(10rem,15.5vw,15rem);width:clamp(10rem,15.5vw,15rem);max-width:15rem;margin:0;
  filter:drop-shadow(0 12px 18px #18263338);pointer-events:none}
.cali-floating .cali>div {pointer-events:auto;flex:0 1 17rem;position:relative;isolation:isolate;border:2px solid var(--theme-accent);
  border-radius:1.15rem;padding:.75rem .9rem;background:#fffdf9f7;box-shadow:0 10px 26px #18263329;overflow-wrap:anywhere}
.cali-floating .cali>div:before {content:"";position:absolute;z-index:-1;left:-.53rem;bottom:1.7rem;width:.85rem;height:.85rem;
  transform:rotate(45deg);background:#fffdf9f7;border:solid var(--theme-accent);border-width:0 0 2px 2px;pointer-events:none}
.cali-actions{display:flex;align-items:center;flex-wrap:wrap;gap:.35rem;margin-bottom:.35rem}
.cali-count{display:none;font:650 .8rem/1 system-ui,sans-serif;padding:.28rem .55rem;border-radius:999px;background:var(--theme-wash);
  color:var(--theme-ink);border:1px solid var(--theme-accent);font-variant-numeric:tabular-nums}
.cali .cali-actions button{margin:0;padding:.4rem .6rem;font-size:.875rem}
.cali-floating.cali-tucked .cali svg:hover{transform:scale(1.04);filter:drop-shadow(0 14px 22px #18263348)}
.cali-floating.cali-tucked .cali svg:focus-visible{outline:3px solid var(--theme-accent);outline-offset:3px;
  filter:drop-shadow(0 14px 22px #18263348)}
.cali-floating.cali-tucked .cali>div {display:none}
.cali-floating.cali-tucked .cali svg {pointer-events:auto;cursor:pointer;
  transition:transform .2s cubic-bezier(.22,1,.36,1),filter .2s ease}
@media(max-width:42rem) {
  .cali-floating .cali svg {flex-basis:7.2rem;width:7.2rem;margin:0}
  .cali-floating .cali>div {padding:.4rem;font-size:.875rem}
  .cali-floating .cali>div button[data-cali-tips] {padding:.35rem .45rem;margin:.125rem}
  .cali-floating .cali>div output {padding:.4rem}
}
.cali output {display:block;padding:.8rem;border-left:4px solid #c85a32;background:#fff0d6}
.cali button {font:inherit;
  border-radius:2rem;padding:.5rem .85rem;margin:.25rem;cursor:pointer}
.atlas .cali button{background:var(--theme-ink);color:white;border-color:var(--theme-ink)}
.atlas .cali button:hover{background:var(--theme-glow);color:var(--theme-ink)}
.cali-floating .cali .cali-dock{display:inline-flex;align-items:center;justify-content:center;width:1.55rem;height:1.55rem;
  min-width:1.55rem;margin:0 0 0 auto;padding:0;border-radius:50%;font:700 1.05rem/1 system-ui,sans-serif;
  background:var(--theme-wash);color:var(--theme-ink);border:1px solid var(--theme-accent)}
.atlas .cali button.cali-dock{transition:transform .2s cubic-bezier(.22,1,.36,1),background-color .16s ease,color .16s ease,border-color .16s ease}
.atlas .cali button.cali-dock:is(:hover,:focus-visible){background:var(--theme-ink);color:#fffdf9;border-color:var(--theme-ink);transform:scale(1.08)}
.atlas .cali>div,.atlas .cali output{border-color:var(--theme-accent);color:var(--theme-ink)}
.atlas .cali output{background:var(--theme-wash)}
.atlas .page-panel [data-playground]{border-top:4px solid var(--theme-accent)}
:is(.cali,.atlas-grid,.dossier,[data-playground],.atlas-figure) :focus-visible {
  outline:3px solid #913817;outline-offset:3px}
@keyframes cali-hover {50%{translate:0 -4px}}
@keyframes cali-shadow-pulse {50%{transform:scale(.88,.8);opacity:.65}}
@keyframes cali-bob {50%{transform:translateY(-5px)}}
@keyframes cali-fin-wave {50%{transform:rotate(-4deg) scaleY(1.09)}}
@keyframes cali-blink {0%,90%,96%,100%{transform:scaleY(1)}93%{transform:scaleY(.08)}}
@keyframes cali-lift {50%{transform:translateY(-3px) rotate(-1deg)}}
@keyframes cali-twinkle {0%,100%{opacity:.55}50%{opacity:1;filter:brightness(1.24)}}
@keyframes cali-sparkle-burst {0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.28);opacity:1;filter:brightness(1.35)}}
@keyframes cali-cheer {42%{transform:translateY(-7px) scale(1.045)}75%{transform:scale(.985)}}
.cali-floating .cali svg {animation:cali-hover 3.8s ease-in-out infinite}
.cali-floating .cali-float {animation:cali-bob 2.9s ease-in-out infinite}
.cali-eyes,.cali-prop,.cali-fin,.cali-shadow,.cali-sparkle {transform-box:fill-box;transform-origin:center}
.cali-floating .cali-shadow {animation:cali-shadow-pulse 2.9s ease-in-out infinite}
.cali-floating .cali-fin {animation:cali-fin-wave 2.2s ease-in-out infinite}
.cali-floating .cali-eyes {animation:cali-blink 5.4s ease-in-out infinite}
.cali-floating .cali-prop {animation:cali-lift 3.2s ease-in-out infinite}
.cali-floating .cali-sparkles {animation:cali-twinkle 2.6s ease-in-out infinite}
.cali-floating .cali.cali-cheer .cali-sparkles{animation:none}
.cali-floating .cali.cali-cheer svg {animation:cali-hover 3.8s ease-in-out infinite,cali-cheer 480ms ease-out}
.cali-floating .cali.cali-cheer .cali-sparkle {animation:cali-sparkle-burst 480ms ease-out}
.prism-icon{transition:transform .26s cubic-bezier(.22,1,.36,1)}
:is(a,.ray):is(:hover,:focus-visible) .prism-icon{transform:scale(1.1) rotate(-5deg)}
.prism .ray a{transition:transform .2s cubic-bezier(.22,1,.36,1),color .16s ease}
.prism .ray a:is(:hover,:focus-visible){transform:translateX(3px);box-shadow:none}
@media (prefers-reduced-motion: reduce) {
  html,body,*,*::before,*::after {animation:none!important;transition:none!important;scroll-behavior:auto!important}
}
"""

VISUAL_SCRIPT: str = """
(() => {
  function markSection() {
    const panel = document.querySelector(".page-panel:not([hidden])");
    if (!panel) return;
    const links = panel.querySelectorAll('.nav-sections a[href^="#"]');
    const line = document.querySelector(".atlas > nav").getBoundingClientRect().bottom + 32;
    let active = links[0], nearest = -Infinity;
    for (const link of links) {
      const target = document.getElementById(decodeURIComponent(link.hash.slice(1)));
      if (!target || !panel.contains(target)) continue;
      const top = target.getBoundingClientRect().top;
      const threshold = Math.max(line, (parseFloat(getComputedStyle(target).scrollMarginTop) || 0) + 2);
      if (top <= threshold && top > nearest) {
        nearest = top;
        active = link;
      }
    }
    const previous = panel.querySelector('a[data-active="true"]');
    if (previous === active) return;
    if (previous) previous.removeAttribute("data-active");
    if (active) active.dataset.active = "true";
  }
  window.addEventListener("scroll", markSection, {passive: true});
  window.addEventListener("hashchange", markSection);
  window.addEventListener("load", markSection);
  markSection();
  document.body.classList.add("cali-floating");
  const positions = new WeakMap();
  const mascots = document.querySelectorAll(".cali svg");
  function cheer(cali) {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    cali.classList.remove("cali-cheer");
    void cali.getBoundingClientRect();
    cali.classList.add("cali-cheer");
  }
  function setTucked(tucked, activeCali) {
    document.body.classList.toggle("cali-tucked", tucked);
    document.querySelectorAll("[data-cali-dock]").forEach(dock => {
      dock.setAttribute("aria-expanded", String(!tucked));
    });
    mascots.forEach(svg => {
      if (tucked) {
        svg.setAttribute("tabindex", "0");
        svg.setAttribute("role", "button");
        svg.setAttribute("aria-label", "Show Cali question box");
        svg.setAttribute("aria-expanded", "false");
      } else {
        svg.setAttribute("role", "img");
        svg.removeAttribute("tabindex");
        svg.removeAttribute("aria-label");
        svg.removeAttribute("aria-expanded");
      }
    });
    activeCali.querySelector(tucked ? "svg" : "[data-cali-tips]").focus({preventScroll:true});
  }
  mascots.forEach(svg => {
    const cali = svg.closest(".cali");
    svg.addEventListener("animationend", event => {
      if (event.animationName === "cali-cheer") cali.classList.remove("cali-cheer");
    });
    function reopen(event) {
      if (!document.body.classList.contains("cali-tucked")) return;
      if (event.type === "keydown") {
        if (event.key !== "Enter" && event.key !== " ") return;
        event.preventDefault();
      }
      setTucked(false, cali);
      cheer(cali);
    }
    svg.addEventListener("click", reopen);
    svg.addEventListener("keydown", reopen);
  });
  document.addEventListener("click", event => {
    if (!(event.target instanceof Element)) return;
    const button = event.target.closest("button");
    if (!button) return;
    const cali = button.closest(".cali");
    if (!cali) return;
    if (button.hasAttribute("data-cali-dock")) {
      setTucked(true, cali);
      return;
    }
    if (!button.hasAttribute("data-cali-tips")) return;
    const speech = cali.querySelector("output");
    if (!(speech instanceof HTMLOutputElement)) return;
    const tips = JSON.parse(button.dataset.caliTips);
    const next = ((positions.get(button) || 0) + 1) % tips.length;
    positions.set(button, next);
    speech.textContent = tips[next];
    const count = cali.querySelector("[data-cali-count]");
    count.textContent = `${next + 1} / ${tips.length}`;
    count.setAttribute("aria-label", `Prompt ${next + 1} of ${tips.length}`);
    cheer(cali);
  });
})();
"""
