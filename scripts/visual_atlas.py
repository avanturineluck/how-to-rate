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
             "cali-prism-hero.webp", "three-worlds-observatory", ("One question, six rays!", "Which limit bites first?")),
    PageSpec("vision", "Part I: Shared Vision & Four Common Goals", "vision.html", "Vision",
             1, (1, 2), "messenger", "vision-sea-stations.webp", "four-goals-harbor",
             ("Proof mail for the lighthouse!", "Which bytes reached the boat?")),
    PageSpec("concepts", "Part II: Six Core Concepts", "concepts.html", "Concepts",
             2, (1, 2, 3, 4, 5, 6), "juggler", "six-concept-ateliers.webp", "nautilus-scaling-jetty",
             ("Six ideas in the air!", "Can two branches share that node?")),
    PageSpec("pitfalls", "Part III: Narrow Measurement Sticks & Micro-Golf Traps",
             "pitfalls.html", "Pitfalls", 3, (1, 2, 3, 4), "cliff", "micro-golf-cliff.webp", "loupe-rounding-bench",
             ("Mind the last compression!", "Zoom in before calling a tie.")),
    PageSpec("calculus", "Part IV (1): The Rating & Attribution Calculus", "calculus.html",
             "Calculus", 4, (1, 2, 3, 4, 5), "loupe", "calculus-nautilus-chambers.webp", "attribution-sluice-locks",
             ("Check the key before the score!", "Fifteen twice. What changed?")),
    PageSpec("cases-and-proofs", "Part IV (2): Case Dossiers, Decompositions, Harness Guide & 28 Kernel Proofs",
             "cases-and-proofs.html", "Cases & proofs", 4, (6, 7, 8, 9, 10), "judge",
             "kernel-balance-scale.webp", "crystal-archive-vault", ("Show me the premises!", "Which claim did the kernel check?")),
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
        "Along a stone-and-timber harbor pier, a coastal weather sensor feeds a brass peg-token bench "
        "and a crystal verification seal press inspected by Cali before a sealed brass cylinder reaches a moored sailboat.",
        "Pipeline at sea · Trace the sensor bytes through the proof to the boat.",
    ),
    "index": (
        "Cali holds a prism that splits sunlight into six rays beside brass calipers.",
        "Follow one question into six kinds of progress.",
    ),
    "three-worlds-observatory": (
        "Three observatory instruments converge around one crystal specimen beside Cali.",
        "Judgment, search, and checking converge on one reproducible claim.",
    ),
    "vision": (
        "A lighthouse sends a straight light beam to a boat while a brass dispatch cylinder hangs on a taut line above Cali.",
        "Trace the claim from the instrument to the receiver.",
    ),
    "four-goals-harbor": (
        "A stone harbor quay with a brass compass rose chest, wax-seal press, cargo balance, interlocking crystal arch, and four sand flasks beside Cali.",
        "Four shared goals anchor every measurement around one honest claim.",
    ),
    "concepts": (
        "A dry clifftop guildhouse houses six workshops including a loom, vault, crystal desk, crates, sea-facing telescope, and meshing gears.",
        "Visit each workshop with a different measurement question.",
    ),
    "nautilus-scaling-jetty": (
        "Five ascending brass tide-gauge posts line a stone jetty while Cali measures a golden cutaway nautilus shell.",
        "Asymptotic curves meet finite panels across ordered scales.",
    ),
    "pitfalls": (
        "A golf ball rests on a cliff edge beside Cali and a table holding a brass wireframe cube with a teal block and tall terracotta rod.",
        "A tiny change can cross a hard limit.",
    ),
    "loupe-rounding-bench": (
        "A brass magnifying loupe enlarges fine ruler ticks to separate ruby and sapphire pins above coarse wooden slots.",
        "Zoom past the coarse grid before declaring a tie.",
    ),
    "calculus": (
        "A golden nautilus shell, glass crystal cube, and four descending glass water tanks rest on an observatory table beside Cali.",
        "Read structure, bounds, and four strictly descending stages in order.",
    ),
    "attribution-sluice-locks": (
        "Two parallel glass water lock channels compare an adjusted foreground basin beside a locked flat rear channel.",
        "Hold companion channels flat while measuring the target change.",
    ),
    "cases-and-proofs": (
        "A single brass two-pan balance holds a quartz crystal level against three calibrated brass weights beside Cali and a crystal cluster.",
        "Match each checked statement to its assumptions.",
    ),
    "crystal-archive-vault": (
        "Three sunlit oak mineral cabinets store rows of faceted quartz crystals beside a lectern and vertical plumb-bob.",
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
    lines.append("[SCOUT:INSTRUMENTS]")
    if instrument_ids:
        for page, uid in zip(PAGES, instrument_ids, strict=True):
            lines.append(f"{uid} {page.filename}")
    return safe_comment("\n".join(lines))


def hero_plate(page_slug: str, src: str) -> str:
    return section_plate(page_slug, src)


def section_plate(plate_key: str, src: str) -> str:
    if plate_key not in _PLATES:
        raise ValueError(plate_key)
    alt, caption = _PLATES[plate_key]
    uid = "webp-" + plate_key
    return (visual_beacon("webp", uid, caption) +
            f'<figure class="plate" id="{uid}"><img width="1248" height="832" src="{escape(src)}" '
            f'alt="{escape(alt)}"><figcaption>{escape(caption)}</figcaption></figure>')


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


def _rays() -> str:
    return "".join(_line(f"M283 92L396 {y}", hue, 5) for y, hue in
                   zip(range(32, 153, 24), ("#ac3652", "#c85a32", "#d9822b", "#488444", "#0f5c6e", "#685488")))


def cali_mascot(pose: str, tips: tuple[str, ...]) -> str:
    if not tips or any(not tip.strip() for tip in tips):
        raise ValueError("Missing tips")
    if pose == "prism":
        prop = (_rays() + _line("M205 92H260", "#bf8b2a", 7) +
                '<path d="M244 122L274 54L309 122Z" fill="#b9ece3" stroke="#182633"/>')
    elif pose == "messenger":
        prop = (_box(224, 68, 109, 72) + _line("M225 70L278 110L332 70") + _dot(278, 109, 10)
                + _line("M344 86h35m-35 16h21", "#b98124"))
    elif pose == "juggler":
        prop = _line("M192 116Q279 -66 374 116", "#c89337", 1)
        for i, y in enumerate((98, 58, 34, 34, 58, 98)):
            x = 206 + i * 32
            prop += _dot(x, y, 15, "#9fe3d2" if i % 2 else "#ffc180") + _label(x, y + 6, str(i + 1))
    elif pose == "cliff":
        prop = (_line("M251 147L269 24", "#795816", 5) +
                '<path fill="#c33830" d="M269 24Q303 8 351 42L261 76Z"/>'
                '<path fill="#0f5c6e" d="M221 171H343L324 211H197Z"/>' + _dot(310, 161, 10))
    elif pose == "loupe":
        prop = (_line("M179 135L227 191", "#916019", 13) + _dot(155, 106, 44, "#bdeee9")
                + _dot(155, 106, 39, "white") + _dot(169, 102, 24, "#182633") + _dot(161, 94, 8, "white")
                + _line("M228 184H329m-85 -15v15m24 -25v25m24 -38v38"))
    elif pose == "judge":
        prop = (_line("M285 68V173M221 69H349M221 69l-24 57h48l-24 -57M349 69l-24 57h48l-24 -57",
                      "#996819", 4) + '<path d="M333 104L349 86L365 104L349 125Z" fill="#0f8b91"/>'
                + _dot(285, 68, 8))
    else:
        raise ValueError(pose)
    body = """<g class="cali-float" stroke="#182633" stroke-width="3">
    <path d="M85 65Q7 64 54 123Q33 157 93 141L171 138Q228 116 178 61Z" fill="#49b3ad"/>
    <path d="M58 103Q58 8 125 15Q197 20 180 129Q183 153 212 144Q225 181 163 172
    Q174 210 132 189Q108 218 96 173Q40 208 51 171Q24 181 23 146Q69 158 58 103Z" fill="#ff906c"/>
    <path d="M75 143Q52 191 33 155M112 160Q97 201 81 186M144 153Q160 196 175 178" fill="none"/>
    <path d="M162 150Q216 188 249 134" stroke="#c85a32" stroke-width="14" fill="none"/>
    <path d="M69 62q12 -15 27 -10M143 52q16 -12 29 5" fill="none"/>"""
    body += ('<g class="cali-eyes"><circle cx="97" cy="99" r="30" fill="white"/>'
             '<circle cx="155" cy="99" r="29" fill="white"/>')
    gaze = 7 if pose in ("judge", "juggler", "prism") else 0
    for x in (106, 164):
        body += _dot(x, 101 - gaze, 16, "#182633") + _dot(x - 5, 95 - gaze, 5, "white")
    body += "</g></g>"
    brass = (_line("M15 169H119M29 145V186L39 175M65 145V186L55 175", "#976013", 7)
             + _box(54, 160, 28, 16) + "".join(_line(f"M{x} 166v6", "#69420e", 1) for x in range(58, 116, 5)))
    uid = "mascot-" + pose
    gestures = {
        "prism": "splits a beam into six colors",
        "messenger": "delivers a sealed letter",
        "juggler": "juggles six numbered tokens",
        "cliff": "waves a warning flag",
        "loupe": "magnifies a scale",
        "judge": "weighs a crystal",
    }
    title = "Cali " + gestures[pose]
    drawing = body + brass + '<g class="cali-prop">' + prop + "</g>"
    return (visual_beacon("mascot", uid, title) + f'<aside class="cali" id="{uid}">' +
            _svg(uid, title, "A curious cuttlefish with brass Vernier calipers. " + tips[0], drawing, 410, 220) +
            f'<div><button type="button" data-cali-tips="{escape(json.dumps(tips, ensure_ascii=False))}">'
            'Ask Cali</button>'
            '<button type="button" class="cali-dock" data-cali-dock="" aria-expanded="true">Tuck ▾</button>'
            f'<output aria-live="polite">{escape(tips[0])}</output></div></aside>')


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
        "On a coastal clifftop putting green, a tall slender terracotta pillar and a flat wide ochre beam stand on a stone prize plinth with a brass star medallion beside a golf ball, pin flag, and Cali holding brass calipers.",
        "A narrow 2 × 9 pillar and a flat 9 × 2 beam each score an area of 18, winning scalar-product golf before anyone checks the cargo hatch.",
    ),
    (
        "box-story-2-six-by-six-crate",
        "2 · Measuring the delivery box",
        "On a sunny stone harbor quay beside a moored sailboat, Cali measures the width and height of an open-top square brass-bound oak delivery crate with brass Vernier calipers.",
        "Down on the harbor quay, Cali checks the sailboat’s square brass-bound delivery crate across both axes: six units wide by six units tall.",
    ),
    (
        "box-story-3-tall-and-wide-jam",
        "3 · Too tall and too wide",
        "Two open-top square brass-bound oak delivery crates sit side by side on the harbor dock table: the tall terracotta pillar juts high out the top of the left crate while the wide ochre beam bridges across the top rims of the right crate beside Cali.",
        "Fast (2 × 9) juts high above the top rim while Small (9 × 2) bridges across the side walls. Both score 18, and neither fits.",
    ),
    (
        "box-story-4-balanced-fits",
        "4 · Balanced clears every limit",
        "A square seafoam-teal block sits flush inside the open-top square brass-bound oak delivery crate on the harbor quay beside Cali and the moored sailboat.",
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
            f'src="{escape(src)}" alt="{escape(alt)}"><figcaption><strong>{escape(beat_title)}.</strong> '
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


def case_dossier_card(case_name: str, route: Callable[[str], str] | None = None) -> str:
    import how_to_rate

    repo = "Layr-Labs/" + case_name
    if repo not in tuple(_PINS)[:7]:
        raise ValueError(case_name)
    index = tuple(_PINS).index(repo)
    revision, instant = _PINS[repo]
    axes, guard, risk = _DOSSIERS[index]
    illustrations = (
        _box(22, 17, 122, 91) + _line("M32 89Q105 -5 72 69T134 57") + _dot(132, 89, 15),
        _line("M84 23L45 62L20 100M45 62L64 100M84 23L123 62L102 100M123 62L146 100") + _dot(84, 23, 16),
        "".join(_box(8+i*16, 5+i*13, 152-32*i, 116-26*i, "#9edaca" if i%2 else "#ffc37f") for i in range(5)),
        "".join(_line(f"M{x} 112l33 -96M20 {x-16}h126", "#0f5c6e", 2) for x in range(24, 136, 22)) + _dot(74, 74),
        _box(9, 14, 54, 51) + _box(102, 14, 54, 51) + _line("M36 65L82 104L129 65") + _dot(82, 104, 13),
        _line("M16 28H152M16 62H152M16 96H152M83 28V96") + _dot(83, 28) + _dot(83, 62)
        + _dot(83, 96, 14, "white") + _line("M83 84v24"),
        _line("M84 13L145 44L131 101L40 101L18 44ZM84 13V101M18 44L131 101M145 44L40 101")
        + "".join(_dot(x, y, 10) for x, y in ((84,13),(145,44),(131,101),(40,101),(18,44),(58,57),(110,57))),
    )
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
    return (f'<article class="dossier"><strong>{title}</strong>' +
            _svg(f"dossier-{index+1}", title, axes, illustrations[index], 168, 130) +
            f'<p>{axes}.</p><p><strong>Entry</strong> · {guard}.</p><p><strong>Risk</strong> · {risk}</p>'
            f'<a href="https://github.com/{repo}/tree/{revision}">{repo} · {revision}</a> '
            f'<time datetime="{instant}">{instant}</time><div>{"".join(pills)}</div></article>')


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
        "In a sunlit stone observatory gatehouse overlooking a calm level sea, Cali measures with straight brass "
        "Vernier calipers beside a mounted brass triangular-keyhole gauge. Two brass-bound oak chests with seafoam-teal "
        "triangular crystal key-pegs align on the runner through the arch while one mismatched chest with a square "
        "terracotta peg sits aside on a side bench.",
        "Check the executable, witness, and contract card before any ranking begins; mismatched cards stay outside the gate.",
    ),
    (
        "calculus-stage-2-exact-frontier", "2 · Exact Frontier", "#eligibility-and-exact-frontiers",
        "Prune dominated rows · frontier(entries)",
        "In a sunlit coastal stone observatory loggia overlooking a calm level sea with sailboats, Cali measures with "
        "straight brass Vernier calipers beside a stone pedestal. Four gleaming seafoam-teal quartz crystals sit along "
        "the sunny front pedestal ledge in front of a solid three-tier teak-and-limestone stepped platform, including "
        "twin crystals standing side-by-side in the center, while two dull grey stone blocks sit higher up on the top "
        "rear tier.",
        "Keep every eligible entry with no strict dominator along the aligned panel, including equivalent ties; "
        "shaded dominated rows fall behind the step edge.",
    ),
    (
        "calculus-stage-3-chebyshev-box", "3 · Chebyshev Box", "#consumer-budgets",
        "Set consumer limits · chebyshev(x, t, z) ≤ 1",
        "In a sunlit observatory drafting gallery beside arched sea windows with a level horizon, Cali touches the back "
        "corner post of an open-top rectangular four-sided brass boundary frame anchored at its lower-left corner by a "
        "golden four-point star pin on a teak trade-off board, holding straight brass Vernier calipers. One seafoam-teal "
        "crystal sits inside all four brass rails while an amber-ochre crystal sits cleanly outside the right rail.",
        "Anchor an ideal origin below the data and bound every axis at once; only candidates with largest normalized "
        "ratio at most one fit inside the frame.",
    ),
    (
        "calculus-stage-4-attribution", "4 · Four-Stage Attribution", "#attribution-across-a-panel",
        "Allocate savings · ΔM + ΔA + Δθ₀ + ΔI",
        "In a sunlit Chambered Nautilus gallery with a golden cutaway shell and level sea windows, Cali holds straight "
        "brass Vernier calipers beside five clear glass water columns stepping strictly downward across four U-shaped "
        "brass overflow pipes. A parallel rear glass water channel stays level behind the third-to-fourth step, while "
        "a brass keyhole shield, a three-crystal cluster, a straight brass slide gauge, and a twelve-tooth brass gear "
        "rest in order along the front ledge.",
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
            f'alt="{escape(alt)}"><figcaption><strong>{escape(title)}.</strong> {escape(prose)} '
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
.dossier {padding:1.25rem}
.dossier>.atlas-art {width:100%;max-width:24rem;margin:.75rem auto}
.dossier a {overflow-wrap:anywhere}
.atlas-figure figcaption,.plate figcaption,.comic figcaption {padding-top:.75rem;line-height:1.55}
@media(min-width:42rem){.atlas-grid.comic{grid-template-columns:repeat(2,minmax(0,1fr))}}
.cali {position:static;pointer-events:auto;display:flex;align-items:center;flex-direction:row;flex-wrap:wrap;
  gap:1rem;max-width:none;margin:1.3rem auto;padding:clamp(.65rem,2vw,1.3rem);background:#fbf8f1;
  border:1px solid #c79d58;border-radius:1rem}
.cali svg {flex:0 1 22rem;max-width:26rem}
.cali>div {flex:1 1 12rem;min-width:0}
.cali button {display:none}
.cali-floating .cali button {display:inline-block}
.cali-floating .cali {position:fixed;left:clamp(.75rem,2.2vw,1.75rem);bottom:clamp(.75rem,2.2vw,1.5rem);z-index:30;
  align-items:flex-end;flex-wrap:nowrap;flex-direction:row;gap:.75rem;max-width:min(31rem,calc(100vw - 1.5rem));
  margin:0;padding:0;background:transparent;border:0;box-shadow:none;pointer-events:none}
.cali-floating .cali svg {flex:0 0 clamp(9rem,14vw,13.5rem);width:clamp(9rem,14vw,13.5rem);max-width:13.5rem;
  filter:drop-shadow(0 12px 18px #18263338);pointer-events:none}
.cali-floating .cali>div {pointer-events:auto;flex:0 1 16rem;background:#fffdf9f5;border:2px solid #0f5c6e;
  border-radius:1.1rem;padding:.75rem .9rem;box-shadow:0 10px 26px #18263329}
.cali-floating.cali-tucked .cali>div {display:none}
.cali-floating.cali-tucked .cali svg {pointer-events:auto;cursor:pointer}
@media(max-width:42rem) {
  .cali-floating .cali svg {flex-basis:6.5rem;width:6.5rem}
  .cali-floating .cali>div {padding:.4rem;font-size:.875rem}
  .cali-floating .cali>div button {padding:.35rem .45rem;margin:.125rem}
  .cali-floating .cali>div output {padding:.4rem}
}
.cali output {display:block;padding:.8rem;border-left:4px solid #c85a32;background:#fff0d6}
.cali button {font:inherit;
  border-radius:2rem;padding:.5rem .85rem;margin:.25rem;cursor:pointer}
.atlas .cali button{background:var(--theme-ink);color:white;border-color:var(--theme-ink)}
.atlas .cali button:hover{background:var(--theme-glow);color:var(--theme-ink)}
.atlas .cali>div,.atlas .cali output{border-color:var(--theme-accent);color:var(--theme-ink)}
.atlas .cali output{background:var(--theme-wash)}
.atlas .page-panel [data-playground]{border-top:4px solid var(--theme-accent)}
:is(.cali,.atlas-grid,.dossier,[data-playground],.atlas-figure) :focus-visible {
  outline:3px solid #913817;outline-offset:3px}
@keyframes cali-hover {0%,100%{transform:translateY(0) rotate(0deg)}50%{transform:translateY(-10px) rotate(1.2deg)}}
@keyframes cali-bob {0%,100%{transform:translateY(0)}50%{transform:translateY(4px)}}
@keyframes cali-blink {0%,90%,96%,100%{transform:scaleY(1)}93%{transform:scaleY(.08)}}
@keyframes cali-lift {0%,100%{transform:rotate(0deg)}50%{transform:rotate(-4deg)}}
.cali-floating .cali svg {animation:cali-hover 3.8s ease-in-out infinite}
.cali-floating .cali-float {animation:cali-bob 2.9s ease-in-out infinite}
.cali-eyes,.cali-prop {transform-box:fill-box;transform-origin:center}
.cali-floating .cali-eyes {animation:cali-blink 5.4s ease-in-out infinite}
.cali-floating .cali-prop {animation:cali-lift 3.2s ease-in-out infinite}
@media (prefers-reduced-motion: reduce) {
  html,body,*,*::before,*::after {animation:none!important;transition:none!important;scroll-behavior:auto!important}
}
"""

VISUAL_SCRIPT: str = """
(() => {
  document.body.classList.add("cali-floating");
  const positions = new WeakMap();
  const mascots = document.querySelectorAll(".cali svg");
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
    function reopen(event) {
      if (!document.body.classList.contains("cali-tucked")) return;
      if (event.type === "keydown") {
        if (event.key !== "Enter" && event.key !== " ") return;
        event.preventDefault();
      }
      setTucked(false, cali);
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
  });
})();
"""
