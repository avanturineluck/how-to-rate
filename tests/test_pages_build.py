# SPDX-License-Identifier: MIT-0
"""Publication checks using the standard library only."""

import base64
import hashlib
import io
import importlib
import re
import struct
import subprocess
import sys
from typing import Any
import unittest
from contextlib import redirect_stderr
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

# Discovery runs from the checkout. Load the script without requiring a package marker.
pages = importlib.import_module("scripts.build_pages")
ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "docs/how-to-rate.md"
PARTS = [
    "part-i--the-shared-vision-and-four-common-goals",
    "part-ii--six-core-concepts-the-community-wants-to-shine-in",
    "part-iii--how-narrow-measurement-sticks-drift-into-micro-golf",
    "part-iv--the-rating-and-attribution-calculus-in-service-of-the-vision",
]


def github_ids(source: str) -> set[str]:
    used: set[str] = set()
    for _, tag, title in pages.blocks(source):
        if not tag.startswith("h"):
            continue
        plain = re.sub(r"(`+)(.+?)\1", r"\2", title)
        stem = re.sub(r"[^\w -]", "", plain.lower()).replace(" ", "-")
        slug = stem
        suffix = 1
        while slug in used:
            slug = f"{stem}-{suffix}"
            suffix += 1
        used.add(slug)
    return used


def destinations(source: str) -> list[str]:
    links: list[str] = []
    for line, tag, body in pages.blocks(source):
        if tag == "pre":
            continue
        for match in re.finditer(r"(`+).+?\1|\[[^\[\]]+\]\(([^)]*)\)|\[", body, re.S):
            if match[1] is not None:
                continue
            if match[2] is None:
                raise AssertionError(f"unmatched link opener in block at line {line}")
            links.append(match[2])
    return links


class Surface(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_head = False
        self.policies: list[str] = []
        self.assets: list[str] = []
        self.ids: set[str] = set()
        self.controls: dict[str, list[str]] = {}
        self.text: list[str] = []
        self.raw = False
        self.anchors: list[list[str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "a":
            self.anchors.append([value for name, value in attrs if name == "href"])
        fields = dict(attrs)
        if "id" in fields:
            key = fields["id"] or ""
            if not key or key in self.ids:
                raise AssertionError("invalid identifier")
            self.ids.add(key)
        for name, value in attrs:
            if name.startswith("data-"):
                self.controls.setdefault(name, []).append(value or "")
        if tag in ("style", "script"):
            self.raw = True
        if tag == "head":
            self.in_head = True
        if tag == "meta" and (fields.get("http-equiv") or "").lower() == "content-security-policy":
            if not self.in_head or self.assets:
                raise AssertionError("late policy")
            self.policies.append(fields.get("content") or "")
        if tag in ("style", "script"):
            self.assets.append(tag)
        if tag in ("link", "iframe") or ("src" in fields and tag != "img") or "style" in fields:
            raise AssertionError("unexpected resource or inline style")

    def handle_data(self, data: str) -> None:
        if not self.raw:
            self.text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag in ("style", "script"):
            self.raw = False
        if tag == "head":
            self.in_head = False


class PublicationTests(unittest.TestCase):
    def assert_policy(self, html: str) -> Surface:
        surface = Surface()
        surface.feed(html)
        self.assertEqual(surface.assets, ["style", "script"])
        rules = [f"{rule} 'none'" for rule in ("default-src", "base-uri", "form-action", "object-src")]
        rules.append("img-src 'self' data:")
        for tag in ("style", "script"):
            bodies = re.findall(f"<{tag}>(.*?)</{tag}>", html, re.S)
            self.assertEqual(len(bodies), 1)
            raw = hashlib.sha256(bodies[0].encode("utf-8")).digest()
            encoded = base64.b64encode(raw).decode("ascii")
            rules.append(f"{tag}-src 'sha256-{encoded}'")
        self.assertEqual(surface.policies, ["; ".join(rules)])
        self.assertNotIn("unsafe-inline", html)
        self.assertNotIn("unsafe-eval", html)
        return surface

    def test_plate_dimensions(self) -> None:
        gate = importlib.import_module("scripts.gate")
        for folder in ("docs/assets", "models", "instruments", "drawings", "props", "scenes", "clutter"):
            self.assertEqual(list((ROOT / folder).rglob("*.webp")), [])
        total = 0
        for folder, expected, count in (("docs/assets", gate.PLATE_JPG_NAMES, 28),
                                        ("models", gate.MODEL_NAMES, 1), ("instruments", gate.INSTRUMENT_NAMES, 18),
                                        ("drawings", gate.DRAWING_NAMES, 8), ("props", gate.PROP_NAMES, 18)):
            masters = sorted((ROOT / folder).rglob("*.jpg"))
            total += len(masters)
            self.assertEqual(len(masters), count)
            self.assertEqual([path.name for path in masters], sorted(expected))
            for master in masters:
                with self.subTest(master=master.name):
                    gate.verify_jpeg_header(master)
        self.assertEqual(total, 73)

    def test_picture_ledger(self) -> None:
        atlas = importlib.import_module("scripts.visual_atlas")
        ledger = (ROOT / "docs/visual-story-ledger.md").read_text(encoding="utf-8")
        rows = []
        for line in ledger.splitlines():
            if line.startswith("| ") and "../docs/assets/" in line:
                cells = line.split("|")
                filename = cells[1].split("../docs/assets/")[1].split(")")[0]
                rows.append((Path(filename).with_suffix(".webp").name, cells[2].strip()))
                notes = atlas.PICTURE_LEDGER[rows[-1][0]][1]
                self.assertIn(len(notes), (1, 2, 3))
                self.assertEqual(cells[3].strip(), " ".join(notes))
        self.assertEqual(len(rows), 28)
        self.assertEqual(rows[22][1], "54 → 36 → 27 → 1")
        self.assertEqual(rows[23][1], "3 × 3 × 3 = 27 nodes · 54 segments")
        self.assertEqual(rows[-1][1], "14 + 8 + 6 = 28")
        self.assertEqual(rows, [(name, entry[0]) for name, entry in atlas.PICTURE_LEDGER.items()])

    def test_invalid_masters(self) -> None:
        gate = importlib.import_module("scripts.gate")
        with TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "sample.jpg"
            frame = bytes.fromhex("ffd8 ffc0 000b 08 0340 04e0 01 011100")
            scan = bytes.fromhex("ffda 0008 01 0100 003f00 12ff0034ffd056")
            path.write_bytes(frame + scan + b"\xff\xd9")
            gate.verify_jpeg_header(path)
            for bad in (b"", frame[:6], frame + scan, frame + scan + b"\xff",
                        frame.replace(b"\x04\xe0", b"\x04\xe1") + scan + b"\xff\xd9",
                        bytes.fromhex("ffd8 ffe1 0001 ffd9")):
                path.write_bytes(bad)
                with self.assertRaises(ValueError):
                    gate.verify_jpeg_header(path)
            for name, inventory in (("models", gate.MODEL_NAMES), ("instruments", gate.INSTRUMENT_NAMES),
                                    ("drawings", gate.DRAWING_NAMES), ("props", gate.PROP_NAMES),
                                    ("scenes", ()), ("clutter", ()), ("docs/assets", gate.PLATE_JPG_NAMES)):
                directory = root / name
                directory.mkdir(parents=True)
                if name != "docs/assets":
                    (directory / "README.md").touch()
                for filename in inventory:
                    (directory / filename).touch()
            with patch.object(gate, "ROOT", root), patch.object(gate, "verify_jpeg_header"):
                for suffix in (".WEBP", ".png"):
                    extra = root / "models" / ("extra" + suffix)
                    extra.touch()
                    with self.assertRaisesRegex(ValueError, "wrong inventory in models"):
                        gate.preflight()
                    extra.unlink()

    def test_webp_rejections(self) -> None:
        gate = importlib.import_module("scripts.gate")
        frame = bytes.fromhex("100000 9d012a") + struct.pack("<HH", 1248, 832)
        data = b"RIFF" + struct.pack("<I", 22) + b"WEBPVP8 " + struct.pack("<I", 10) + frame
        extra = b"RIFF" + struct.pack("<I", 30) + data[8:] + b"EXIF" + bytes(4)
        for verify in (pages.verify_webp_header, gate.verify_webp_bytes):
            verify(data, "fixture")
            for bad in (b"\xff\xd8\xff\xd9", data[:19], b"FAIL" + data[4:], data.replace(b"WEBP", b"FAIL"),
                        data.replace(b"VP8 ", b"VP8X"), extra, data[:20] + b"\x11" + data[21:],
                        data[:26] + bytes(4), data[:23] + bytes(3) + data[26:]):
                with self.assertRaises((RuntimeError, ValueError)):
                    verify(bad, "fixture")

    def test_encoder_selection(self) -> None:
        with TemporaryDirectory() as folder:
            source = Path(folder) / "fixture.jpg"
            source.touch()
            with patch.object(pages.shutil, "which", return_value=None), patch.object(pages.subprocess, "run") as run:
                with self.assertRaisesRegex(RuntimeError, "cwebp"):
                    pages.render_plate_webp(source)
                run.assert_not_called()
            for index, encoder in enumerate(("cwebp", "magick", "convert")):
                error = subprocess.CalledProcessError(1, encoder)
                with patch.object(pages.shutil, "which", side_effect=[None] * index + [encoder]) as which, \
                        patch.object(pages.subprocess, "run", side_effect=error) as run:
                    with self.assertRaisesRegex(RuntimeError, encoder):
                        pages.render_plate_webp(source)
                    self.assertEqual([call.args[0] for call in which.call_args_list],
                                     ["cwebp", "magick", "convert"][:index + 1])
                    self.assertEqual(run.call_args.args[0][0], encoder)
                    self.assertEqual(run.call_args.kwargs["timeout"], 60)
            with patch.object(pages.shutil, "which", return_value="cwebp"), \
                    patch.object(pages.subprocess, "run", side_effect=subprocess.TimeoutExpired("cwebp", 60)):
                with self.assertRaisesRegex(RuntimeError, "cwebp"):
                    pages.render_plate_webp(source)

    def test_markdown_without_encoder(self) -> None:
        with TemporaryDirectory() as folder:
            source = Path(folder) / "sample.md"
            source.write_text("# Notes", encoding="utf-8")
            with patch.object(pages, "render_plate_webp") as render, patch.object(pages.shutil, "which") as which:
                self.assertEqual(pages.main(["--input-md", str(source), "--output-dir", folder]), 0)
                render.assert_not_called()
                which.assert_not_called()

    def test_book(self) -> None:
        gate = importlib.import_module("scripts.gate")
        atlas = importlib.import_module("scripts.visual_atlas")
        markdown = BOOK.read_text(encoding="utf-8")
        with TemporaryDirectory() as temp:
            root = Path(temp)
            site = root / "_site"
            single = root / "single"
            single.mkdir()
            path = single / "atlas.html"
            self.assertEqual(pages.main(["--output-dir", str(site)]), 0)
            first = {p.relative_to(site): p.read_bytes() for p in site.rglob("*") if p.is_file()}
            self.assertEqual(pages.main(["--out-dir", str(site)]), 0)
            self.assertEqual(first, {p.relative_to(site): p.read_bytes() for p in site.rglob("*") if p.is_file()})
            self.assertEqual(pages.main(["--standalone-file", str(path)]), 0)
            gate.verify_tree(site, False)
            gate.verify_tree(single, True)
            html = path.read_bytes().decode("utf-8-sig")
            chapters = [first[Path(spec.filename)].decode("utf-8-sig") for spec in atlas.PAGES]
        opening = chapters[0].split('<div class="chapter">', 1)[1]
        markers = ('id="opening-decision"', 'id="box-story"', 'id="play-budget"', 'class="prism"',
                   'id="field-guide"', 'id="webp-three-worlds-observatory"', 'id="svg-three-worlds"')
        positions = [opening.index(marker) for marker in markers]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(opening.count('class="ray"'), 6)
        self.assertEqual(opening.count('class="atlas-grid"'), 2)
        for key in atlas.GOAL_IDS:
            self.assertIn(f'href="{atlas.PAGES[1].filename}#{key}"', opening)
            self.assertIn(f'<p id="{key}">', chapters[1])
        for document, lab_id, heading in ((chapters[3], "loupe", "quantization-and-summary-collapse"),
                                          (chapters[4], "waterfall", "attribution-across-a-panel")):
            section = document.split(f'<h3 id="{heading}"', 1)[1].split("<h3 ", 1)[0]
            self.assertLess(section.index('id="webp-'), section.index(f'id="play-{lab_id}"'))
            self.assertLess(section.index("<p>"), section.index(f'id="play-{lab_id}"'))
        labs = importlib.import_module("scripts.interactive_labs")
        self.assertIn('width="1248" height="832"', html)
        self.assertEqual(atlas.MODEL_SHEETS, gate.MODEL_NAMES)
        self.assertEqual(atlas.INSTRUMENT_SHEETS, gate.INSTRUMENT_NAMES)
        self.assertEqual(atlas.DRAWING_SHEETS, gate.DRAWING_NAMES)
        self.assertEqual(atlas.PROP_SHEETS, gate.PROP_NAMES)
        self.assertEqual(tuple(atlas.PICTURE_LEDGER), gate.PLATE_NAMES)
        for edition, count in zip([*chapters, html], (6, 3, 2, 2, 6, 9, 28), strict=True):
            for field in ("MODELS", "TOOLKIT", "DRAWINGS", "PROPS", "SCENES", "CLUTTER", "PICTURES", "INSTRUMENTS"):
                self.assertEqual(edition.count(f"[SCOUT:{field}]"), 1)
            self.assertEqual(edition.count('<details class="math-ledger">'), count)
            panels = re.findall(r'<figure [^>]*id="webp-[^"]+">(.*?)</figure>', edition, re.S)
            self.assertEqual(len(panels), count)
            for panel in panels:
                self.assertTrue(panel.startswith("<img "))
                self.assertIn('><figcaption><p class="plate-caption">', panel)
                self.assertIn('</p><details class="math-ledger"><summary>Count it yourself</summary>', panel)
                self.assertTrue(panel.endswith("</ul></details></figcaption>"))
            for field, folder, names in (("TOOLKIT", "instruments", gate.INSTRUMENT_NAMES),
                                         ("DRAWINGS", "drawings", gate.DRAWING_NAMES)):
                block = edition.split(f"[SCOUT:{field}]", 1)[1].split("[SCOUT:", 1)[0]
                self.assertEqual(block.strip().splitlines(), [f"{folder}/{name}" for name in names])
            scout_ids = edition.split("[SCOUT:INSTRUMENTS]", 1)[1].split("-->", 1)[0].strip().splitlines()
            expected_ids = [f"play-{kind} {spec.filename}"
                            for kind, spec in zip(labs.PLAYGROUND_KINDS, atlas.PAGES, strict=True)]
            self.assertEqual(scout_ids, expected_ids)
            for prop in gate.PROP_NAMES:
                self.assertIn(f"props/{prop}", edition)
            for sheet in gate.MODEL_NAMES:
                self.assertIn(f"models/{sheet}", edition)
        descriptions = {key: unescape(value) for key, value in
                        re.findall(r'<figure [^>]*id="webp-([^"]+)"><img [^>]*alt="([^"]+)"', html)}
        self.assertEqual(len(descriptions), 28)
        self.assertEqual({key for key, value in descriptions.items() if "calipers" in value.lower()},
                         {"index", "box-story-2-six-by-six-crate", "calculus"})
        instruments = {
            "three-worlds-observatory": "compass",
            "box-story-1-product-drive": "putter",
            "box-story-3-tall-and-wide-jam": "square",
            "box-story-4-balanced-fits": "mallet",
            "vision": "spyglass",
            "pipeline-at-sea": "stamp",
            "four-goals-harbor": "pocket compass",
            "concepts": "spanner",
            "nautilus-scaling-jetty": "dividers",
            "pitfalls": "putter",
            "loupe-rounding-bench": "tweezers",
            "calculus-stage-1-eligibility": "gatehouse key",
            "calculus-stage-2-exact-frontier": "magnifying glass",
            "calculus-stage-3-chebyshev-box": "square",
            "calculus-stage-4-attribution": "spirit level",
            "attribution-sluice-locks": "wrench",
            "cases-and-proofs": "gavel",
            "crystal-archive-vault": "quill",
        }
        for stem, tool in instruments.items():
            self.assertIn(tool, descriptions[stem], stem)
        self.assertIn("pennant", descriptions["pitfalls"])
        self.assertNotIn("magnifying glass", descriptions["cases-and-proofs"])
        self.assertIn("sounding block", descriptions["cases-and-proofs"])
        self.assertEqual(html.count('<figure class="plate"'), 13)
        self.assertEqual(html.count('<figure class="comic-panel"'), 8)
        self.assertEqual(html.count('<figure class="dossier-plate"'), 7)
        self.assertNotIn("svg-dossier-", html)
        self.assertNotIn("guard / rank / attribute", html)
        self.assertEqual(html.count('<ol class="strip"'), 5)
        self.assertIn(".atlas .page-panel .strip a,.atlas .page-panel .strip span,"
                      ".atlas .page-panel .strip strong:before,.atlas .page-panel .calculus-rail a,"
                      ".atlas .page-panel .comic a.stage-jump{color:black;background:white;border-color:black}",
                      pages.SITE_STYLE)
        with self.assertRaises(ValueError):
            atlas.chapter_strip_html("calculus")
        with self.assertRaises(ValueError):
            atlas.chapter_icon_svg("unknown")
        self.assertIn(".atlas .page-panel .strip{background:white;color:black;border-color:black}", pages.SITE_STYLE)
        for spec, chapter in zip(atlas.PAGES, chapters, strict=True):
            self.assertEqual(chapter.count('<figure class="plate"'), 3 if spec.filename == "vision.html" else 2)
            self.assertEqual(chapter.count('<figure class="dossier-plate"'), 7 if spec.slug == "cases-and-proofs" else 0)
            has_story = spec.filename in ("index.html", "calculus.html")
            self.assertEqual(chapter.count('<figure class="comic-panel"'), 4 if has_story else 0)
            panel = html.split(f'id="page-{spec.slug}"', 1)[1].split('<section class="page-panel"', 1)[0]
            if spec.slug == "calculus":
                self.assertEqual(chapter.count('<ol class="strip"'), 0)
                self.assertNotIn('<ol class="strip"', panel)
            else:
                self.assertEqual(chapter.count('<ol class="strip"'), 1)
                self.assertIn(atlas.chapter_strip_html(spec.slug), chapter)
                targets = [target for _, target, _ in atlas._CHAPTER_STOPS[spec.slug]]
                self.assertEqual(len(targets), 3)
                for edition in (chapter, panel):
                    strip_html = edition.split('<ol class="strip" role="list" aria-label="Chapter stops">', 1)[1].split("</ol>", 1)[0]
                    self.assertEqual(re.findall(r'<a href="([^"]+)"', strip_html), targets)
        self.assertIn("position:fixed", html)
        for token in ("infinite", "cali-floating", "cali-tucked", ":where(.atlas) svg", "scroll-margin-bottom:12rem",
                      "left:clamp(.75rem,2.2vw,1.75rem)", ".cali-floating.cali-tucked .cali>div",
                      ".atlas.cali-tucked .cali>div{display:block}", "Show Cali question box", "setTucked"):
            self.assertIn(token, html)
        for token in ("right:clamp(.75rem,2.2vw,1.75rem)", "flex-direction:row-reverse", "Cali ▴"):
            self.assertNotIn(token, html)
        surface = self.assert_policy(html)
        self.assertIn("box-story", surface.ids)
        self.assertIn("webp-three-worlds-observatory", surface.ids)
        expected_icons = {
            "index": "prism", "vision": "lighthouse", "concepts": "atelier",
            "pitfalls": "cliff", "calculus": "calipers", "cases-and-proofs": "balance",
        }
        self.assertEqual(set(surface.controls["data-chapter-icon"]), set(expected_icons.values()))
        for spec, chapter in zip(atlas.PAGES, chapters, strict=True):
            bundled = html.split(f'id="page-{spec.slug}"', 1)[1]
            for edition, standalone in ((chapter, False), (bundled, True)):
                contents = edition.split('<nav aria-label="Contents">', 1)[1].split("</nav>", 1)[0]
                self.assertIn('<div class="nav-head">' + atlas.chapter_icon_svg(spec.slug, 22), contents)
                self.assertEqual(contents.count('class="nav-chapter-link"'), 6)
                for page in atlas.PAGES:
                    entry = contents.split(f'data-nav="{page.slug}"', 1)[1].split("</a>", 1)[0]
                    self.assertIn(f'data-chapter-icon="{expected_icons[page.slug]}"', entry)
                    destination = "#page-" + page.slug if standalone else page.filename
                    self.assertIn(f'href="{destination}"', entry)
                sections = contents.split('<ul class="nav-sections"', 1)[1]
                self.assertEqual(sections.count('<small class="nav-tag">Lab</small>'), 1)
                self.assertIn('href="#play-', sections)
                for item in sections.split('<a href="')[1:]:
                    self.assertIn('class="prism-icon', item.split("</a>", 1)[0])
                if spec.slug == "concepts":
                    for theme in atlas.PAGE_THEMES.values():
                        self.assertIn(atlas.theme_icon_svg(theme, 16), sections)
                if spec.slug == "cases-and-proofs":
                    nested = sections.split('<ul class="nav-subsections"', 1)[1].split("</ul>", 1)[0]
                    self.assertEqual(nested.count("<li>"), 7)
                    self.assertEqual(nested.count('width="14"'), 7)
        self.assertIn('dataset.active = "true"', html)
        self.assertIn('addEventListener("scroll"', html)
        self.assertIn("getComputedStyle(target).scrollMarginTop", html)
        for document in [*chapters, html]:
            nav = document.split('<nav aria-label="Atlas">', 1)[1].split("</nav>", 1)[0]
            self.assertNotIn('<svg class="prism-icon" data-theme=', nav)
            for page in atlas.PAGES:
                self.assertIn(atlas.chapter_icon_svg(page.slug, 20), nav)
                link = nav.split(f'<a data-nav="{page.slug}"', 1)[1].split("</a>", 1)[0]
                self.assertIn(f'data-chapter-icon="{expected_icons[page.slug]}"', link)
        index = first[Path("index.html")].decode("utf-8-sig")
        for page in atlas.PAGES:
            ray = index.split(f'<a class="ray-chapter" href="{page.filename}">', 1)[1].split("</a>", 1)[0]
            self.assertIn(f'data-chapter-icon="{expected_icons[page.slug]}"', ray)
        for spec, chapter in zip(atlas.PAGES, chapters, strict=True):
            self.assertIn(atlas.theme_crest(spec.slug), chapter)
            if spec.slug == "concepts":
                for ray in ("network", "shield", "crystals", "cube", "nautilus", "gear"):
                    self.assertIn(atlas.theme_icon_svg(ray, 44), chapter)
        cards = re.findall(r'<a class="card"[^>]*>(.*?)</a>', html, re.DOTALL)
        self.assertTrue(cards)
        for card in cards:
            self.assertIn("data-chapter-icon=", card)
        self.assertEqual(len(surface.controls["data-cali-dock"]), 6)
        self.assertNotIn("Tuck ▾", html)
        docks = re.findall(r'<button [^>]*class="cali-dock"[^>]*>.*?</button>', html, re.DOTALL)
        self.assertEqual(len(docks), 6)
        for dock in docks:
            self.assertIn('aria-label="Hide Cali question box"', dock)
            self.assertIn('<span aria-hidden="true">×</span>', dock)
            self.assertNotIn("<svg", dock)
        chapter_ids = {spec.filename: self.assert_policy(doc).ids for spec, doc in zip(atlas.PAGES, chapters, strict=True)}
        for doc, name in zip(chapters + [html], [*chapter_ids, ""], strict=True):
            for values in self.assert_policy(doc).anchors:
                self.assertEqual(len(values), 1)
                href = values[0] or ""
                if href.startswith("https://"):
                    self.assertTrue(urlsplit(href).hostname)
                    continue
                target, sep, fragment = href.partition("#")
                if name:
                    self.assertIn(target or name, chapter_ids)
                else:
                    self.assertFalse(target)
                if sep:
                    self.assertIn(unquote(fragment), chapter_ids[target or name] if name else surface.ids)
        titles = re.findall(r'<h([1-6]) id="([^"]+)" tabindex="-1">([^<]+)</h\1>', html)
        source_titles = [(level, key, name) for level, key, name in titles
                         if not key.startswith("title-") and key != "cases-overview"]
        self.assertEqual([(level, key) for level, key, _ in source_titles],
                         [(str(level), key) for level, _, key in pages.headings(markdown)])
        self.assertEqual(source_titles[0][2], "How to rate algorithmic progress")
        self.assertEqual([name for level, _, name in source_titles if level == "2"], [
            "Part I — The Shared Vision and Four Common Goals",
            "Part II — Six Core Concepts the Community Wants to Shine In",
            "Part III — How Narrow Measurement Sticks Drift into Micro-Golf",
            "Part IV — The Rating and Attribution Calculus in Service of the Vision",
        ])
        self.assertEqual([name for level, _, name in source_titles if level == "4"], [
            "shrincs.golf", "commit.golf", "recursion.fast", "hermite-svp",
            "doubly-efficient-pir", "ecdsafail-challenge", "consensus-fast-public",
        ])
        levels = "12" + "3" * 2 + "2" + "3" * 6 + "2" + "3" * 4 + "2" + "3" * 6 + "4" * 7 + "3333"
        self.assertEqual([level for level, _, _ in source_titles], list(levels))
        self.assertEqual([name for level, _, name in source_titles if level == "3"], [
            "Machine-Checked Algorithmic Science",
            "Four common goals",
            "Structural and algebraic invention",
            "Model fidelity and security-boundary integrity",
            "Composable proof architecture",
            "Multi-regime trade-off mastery",
            "Asymptotic-to-finite scaling coherence",
            "Systems and hardware realization craft",
            "Contract and counter collapse",
            "Scalar products, fixed weights and ceiling cliffs",
            "Single-point and asymptotic-only collapse",
            "Quantization and summary collapse",
            "From six questions to six instruments",
            "Eligibility and exact frontiers",
            "Consumer budgets",
            "Attribution across a panel",
            "Reading Yukon manifests",
            "Seven case studies",
            "Two frontier decompositions in practice",
            "Designing benchmarks for humans and automated harnesses",
            "What the kernel checks",
            "Author checklist and reproducibility receipt",
        ])
        self.assertEqual(html.count('<section class="page-panel"'), 6)
        self.assertEqual(html.count("<aside>"), 1)
        self.assertEqual(html.count('<nav aria-label="Contents">'), 6)
        self.assertLess(html.index("</main>"), html.index("<aside>"))
        for token in ("position:sticky", ":focus-visible", "overflow:auto", "target.focus(", "hashchange",
                      "decodeURIComponent", "prefers-reduced-motion", "@media print", "aria-current", "BigInt",
                      "56392931679990097728", "56392931679990100000", "8192n", "262144.00000000006",
                      "off_target_zero", "Service", "Spare", "Narrow", "Slow"):
            self.assertIn(token, html)
        self.assertNotIn("innerHTML", html)
        labs = importlib.import_module("scripts.interactive_labs")
        kinds = ["budget", "claim", "scaling", "loupe", "waterfall", "auditor"]
        self.assertEqual(list(labs.PLAYGROUND_KINDS), kinds)
        self.assertEqual(surface.controls["data-playground"], kinds)
        self.assertEqual(len(surface.controls["data-result"]), 6)
        self.assertNotIn("svg-nautilus-calculus", html)
        for token in ("calculus-pipeline", "calculus-rail", "stage-jump", ".atlas .comic figure{margin:0}",
                      "overflow:auto;align-self:start", ".comic a.stage-jump", "[SCOUT:THEMES]", "[SCOUT:INSTRUMENTS]",
                      ".atlas.cali-tucked .cali output{display:block}", 'id="svg-three-worlds"'):
            self.assertIn(token, html)
        self.assertTrue(set("network shield crystals cube nautilus gear".split()) <= set(surface.controls["data-theme"]))
        expected = {
            "budget": {"preset": "balanced quality width shrincs commit",
                       "receiver": "6x6 3x9 9x3",
                        "lens": "box linear product", "axis": "w s gamma"},
            "loupe": {"issue": "148 3741 tolerance collision",
                        "view": "summary exact"},
            "waterfall": {"step": "0 1 2 3 4",
                        "chart": "levels deltas"},
            "auditor": {"manifest": "ecdsafail shrincs recursion hermite pir",
                        "fix": "pareto panel companion_axis exact_payload"},
            "claim": {"scenario": "sound unverified overbudget unpinned confounded",
                        "claim-toggle": "proof budget interface controls"},
            "scaling": {"family": "pir fan batch"},
        }
        for kind, chapter in zip(kinds, chapters, strict=True):
            fragment = labs.playground_html(kind)
            self.assertIn(fragment, html, kind)
            self.assertIn(fragment, chapter, kind)
            self.assertEqual(self.assert_policy(chapter).controls["data-playground"], [kind])
            lab = Surface()
            lab.feed(fragment)
            for attr, tokens in expected[kind].items():
                self.assertCountEqual(lab.controls["data-" + attr], tokens.split(), kind)
            for field in {"budget": ("box", "gamma-row"), "waterfall": ("stage", "order", "ledger", "control")}.get(kind, ()):
                self.assertEqual(len(lab.controls["data-" + field]), 1)
            self.assertEqual(len(lab.controls["data-result"]), 1)
        visible = " ".join(surface.text)
        self.assertIn(".dossier a:not(.pill)", pages.SITE_STYLE)
        self.assertIn(".dossier a:not(.pill):is(:hover,:focus-visible)", pages.SITE_STYLE)
        for stem, alt, caption in (
            ("case-1-shrincs-golf",
             "A blue path climbs four forks from the eleventh leaf of a sixteen-leaf tree.",
             "Binary Merkle authentication · Trace four edges from leaf eleven to the root."),
            ("case-2-commit-golf",
             "Two blue leaves among eight converge at a single root.",
             "Vector commitment · Two cobalt leaves share a path to one root."),
            ("case-3-recursion-fast",
             "A rail links two shrinking tile arrays, a cube and a tiny jewel.",
             "Recursive proof compression · Follow 54 → 36 → 27 → 1 along the rail."),
            ("case-4-hermite-svp",
             "A royal-blue rod crosses the tilted lattice between two cobalt nodes, spanning more than a basis edge.",
             "A tempting shortcut · The blue diagonal is longer than a basis edge."),
            ("case-5-doubly-efficient-pir",
             "Two probes touch different shelves on separate racks above one basin.",
             "Private retrieval · Probes at different shelf heights feed the same client."),
            ("case-6-ecdsafail-challenge",
             "Five gates straddle four rails beside three points on a curve.",
             "Circuit and curve · Five CCNOT gates accompany a secant through three marked points."),
            ("case-7-consensus-fast-public",
             "Six cords radiate from each of seven medallions around a ring.",
             "Complete consensus graph · Seven peers share twenty-one direct links."),
        ):
            uid = f"webp-{stem}"
            self.assertIn(uid, surface.ids)
            panel = html.split(f'id="{uid}"', 1)[1].split("</figure>", 1)[0]
            self.assertIn(f'alt="{alt}"', panel)
            self.assertIn(f'<figcaption><p class="plate-caption">{caption}</p>', panel)
        self.assertIn(atlas.picture_story_html(), first[Path("index.html")].decode("utf-8-sig"))
        calculus = first[Path("calculus.html")].decode("utf-8-sig")
        self.assertNotIn('<ol class="strip"', calculus)
        self.assertIn(atlas.nautilus_calculus_html(), calculus)
        pipeline = calculus.split('id="calculus-pipeline"', 1)[1].split("</ol>", 1)[0]
        self.assertIn('data-chapter-icon="calipers"', pipeline)
        self.assertNotIn('<svg class="prism-icon" data-theme="nautilus"', pipeline)
        guards = html.split('id="svg-guards"', 1)[1].split("</svg>", 1)[0]
        self.assertIn(">MODEL_SHIFT_CONFOUND</text>", guards)
        self.assertIn('<text x="550" y="54" text-anchor="middle">B</text>', guards)
        self.assertNotIn('<text x="594" y="54"', guards)
        self.assertIn("Quiet evening", guards)
        self.assertIn("C pruned", guards)
        ratio = html.split('id="svg-ratio"', 1)[1].split("</svg>", 1)[0]
        self.assertIn("5/6 · binding", ratio)
        self.assertIn("3/7 · spare", ratio)
        self.assertIn(".atlas .page-panel .calculus-rail a,.atlas .page-panel .comic a.stage-jump"
                      "{color:black;background:white;border-color:black}", pages.SITE_STYLE)
        stages = (
            ("1-eligibility", "Eligibility", "Cali turns a gatehouse key as two triangular pegs pass and a square peg waits.", "Check the program,"),
            ("2-exact-frontier", "Exact Frontier", "A magnifying glass aligns two equal heights among four survivors.", "Keep both twins."),
            ("3-chebyshev-box", "Chebyshev Box", "Cali holds a try square where two rails meet, with one stone beyond the right rail.", "Slide both rails"),
            ("4-attribution", "Four-Stage Attribution", "A spirit level bridges the rear pair while five columns descend in front.", "Read four successive drops"),
        )
        for number, (suffix, title, alt, prose) in enumerate(stages, 1):
            uid = f"webp-calculus-stage-{suffix}"
            self.assertIn(uid, surface.ids)
            panel = calculus.split(f'id="{uid}"', 1)[1].split("</figure>", 1)[0]
            self.assertIn(f'alt="{alt}', panel)
            self.assertIn(f'<figcaption><p class="plate-caption"><strong>{number} · {title}.</strong> {prose}', panel)
        for edition in (calculus, html):
            story = edition.split('id="calculus-pipeline"', 1)[1].split("</ol>", 1)
            targets = ["#eligibility-and-exact-frontiers", "#eligibility-and-exact-frontiers",
                       "#consumer-budgets", "#attribution-across-a-panel"]
            self.assertEqual(re.findall(r'<a href="([^"]+)">', story[0]), targets)
            self.assertEqual(re.findall(r'<a class="stage-jump" href="([^"]+)">', story[1]), targets)
        self.assertIn(atlas.section_plate("pipeline-at-sea", "assets/pipeline-at-sea.webp"),
                      first[Path("vision.html")].decode("utf-8-sig"))
        for stem in (
            "pipeline-at-sea",
            "box-story-1-product-drive",
            "box-story-2-six-by-six-crate",
            "box-story-3-tall-and-wide-jam",
            "box-story-4-balanced-fits",
        ):
            self.assertIn(f'id="webp-{stem}"', html)
        for obsolete in (
            "Fore! Two times nine gives me 18!",
            "My delivery box is six by six.",
            "Fast is too tall. Small is too wide!",
            "Balanced fits! Six times six is 36.",
            "svg-comic-",
            "svg-pipeline",
        ):
            self.assertNotIn(obsolete, html)
        concepts = [title for level, _, title in source_titles if level == "3"][2:8]
        for title in ("Three Worlds", "Truth without trust", "Real-world deployment fitness",
                      "Cumulative, reusable science", "Honest attribution of progress", *concepts):
            self.assertIn(title, visible)
        for word in ("Service", "Spare"):
            self.assertIn(word, html)
        for word in ("Fast", "Balanced", "Small", "262144.00000000006", "10", "20"):
            self.assertIn(word, visible)
        self.assertIn(".atlas .cali button,.atlas .cali .cali-count{display:none}", pages.SITE_STYLE)
        base_css = pages.SITE_STYLE.split("@media(min-width:64rem)", 1)[0]
        self.assertRegex(base_css, r"(?m)^\.page-panel>nav\{[^}]*box-sizing:border-box")
        screen, print_css = pages.SITE_STYLE.split("@media print", 1)
        reduced = screen.split("@media(prefers-reduced-motion: reduce)", 1)[1]
        self.assertIn(".atlas .cali button.cali-dock{display:none}", print_css)
        self.assertIn("transform:none!important", reduced)
        self.assertIn("transform:none!important", print_css)
        self.assertIn(".atlas .cali>div:before{display:none}", pages.SITE_STYLE)
        self.assertIn("Move the cutoff and compare again.", html)
        self.assertEqual(len({tip for page in atlas.PAGES for tip in page.tips}), 24)
        self.assertNotIn("Slide the two cutoffs to watch the crossover move!", html)
        for token in ("cali-cheer", "cali-fin-wave", "cali-shadow-pulse", "cali-sparkle-burst",
                      ".cali-floating .cali.cali-cheer .cali-sparkle {animation:cali-sparkle-burst",
                      "background-size:100%", "translateY(-3px)", "translateX(4px)", "rotate(-5deg)"):
            self.assertIn(token, html)
        self.assertRegex(atlas.VISUAL_STYLE, r"\.cali-floating \.cali \{[^}]*width:auto")
        self.assertRegex(atlas.VISUAL_STYLE, r"(?m)^\.cali svg \{[^}]*margin:0")
        self.assertRegex(atlas.VISUAL_STYLE, r"(?m)^\.cali-floating \.cali svg \{flex:0 0 [^}]*margin:0")
        with self.assertRaises(ValueError):
            atlas.cali_mascot("unknown", ("Tip",))
        tools = ["compass", "spyglass", "spanner", "putter", "calipers", "gavel"]
        phrases = ["a brass navigator's compass", "a brass maritime spyglass", "a brass workshop spanner",
                   "a brass-headed golf putter", "brass Vernier calipers", "a brass-banded judge's gavel"]
        for spec, tool, phrase in zip(atlas.PAGES, tools, phrases, strict=True):
            self.assertEqual(len(spec.tips), 4)
            mascot = atlas.cali_mascot(spec.pose, spec.tips)
            self.assertIn(mascot, html)
            self.assertEqual(re.findall(r'data-cali-tool="([^"]+)"', mascot), [tool])
            self.assertIn(f"<desc>A curious cuttlefish holding {phrase}. {spec.tips[0]}</desc>", unescape(mascot))
            self.assertEqual("Vernier calipers" in mascot, spec.pose == "loupe")
            self.assertEqual(mascot.count('class="cali-sparkle"'), 2)
            self.assertIn('class="cali-count" role="img"', mascot)
            for token in ('viewBox="0 0 420 250"', "cali-fin", "cali-arms", "cali-tool", "cali-eyes",
                          "cali-prop", "cali-shadow", "data-cali-count", "1 / 4"):
                self.assertIn(token, mascot)
            for gradient in ("mantle", "belly", "fin", "eye", "brass", "blush"):
                name = f"cali-{spec.pose}-{gradient}"
                self.assertEqual(mascot.count(f'id="{name}"'), 1)
                self.assertIn(f"url(#{name})", mascot)
            self.assertNotIn("style=", mascot)
            self.assertNotIn("<animate", mascot)
        for caption in (
            "One ray for each question you can ask about a faster program. Which matters to your receiver?",
            "People choose the rules. The card wheel searches for a proof. The telescope checks it.",
            "Trace the claim from the instrument to the receiver.",
            "Pipeline at sea · The boat gets two readings and one shared timestamp. The ring belongs to both beads.",
            "1 · Winning the product game",
            "Fast checks in two units but needs nine for size. Small reverses those costs. Multiply them and both score 18.",
            "2 · Measuring the delivery box",
            "Cali measures the opening. The receiver can spend six units on checking and accept six units of data.",
            "3 · Too tall and too wide",
            "Fast, drawn here as a round pole, is too tall. Small is too wide. Each misses one limit by three.",
            "4 · Balanced clears every limit",
            "Balanced scores 36. It costs twice as much by the product rule and fits the receiver exactly.",
            "Choose a goal first. Do you need to check a proof or decide whether a device can run it?",
            "Take one question into each workshop. Start upstairs on the left.",
            "Try two input sizes. The faster method at the first size can lose at the second.",
            "A tiny change can cross a hard limit.",
            "Zoom past the coarse grid before declaring a tie.",
            "Read the five heights from left to right. Subtract each height from the one before it to find four savings.",
            "At Gate 3 the front level drops. The back level must stay fixed so you can measure the effect.",
            "The kernel checks one claim. Its proof can draw on up to three axioms. Match each weight to a rule.",
            "The colored dots in the book are a key. Count the crystals in the three cabinets to find the proof total.",
        ):
            self.assertIn(caption, visible)
        for draw, keys in (
            (atlas.vision_visuals, ["compass"]),
            (atlas.concept_diagram, ["dag","midstate","prefix","corridor","pir","memory"]),
            (atlas.pitfall_diagram, ["meters","blind-spot","fan","cliff"]),
            (atlas.calculus_diagram, ["bridge","guards","ratio","yukon"]),
            (atlas.cases_proofs_diagram, ["prism","harness","kernel","receipt"]),
        ):
            for key in keys:
                self.assertIn(draw(key), html, key)
        cases = first[Path("cases-and-proofs.html")].decode("utf-8-sig")
        self.assertEqual(cases.count("<h4 "), 7)
        case_titles = [(name, key) for level, name, key in pages.headings(markdown) if level == 4]
        for number, (name, key) in enumerate(case_titles, 1):
            card = atlas.case_dossier_card(name, route=lambda href: "concepts.html" + href)
            heading_pos = cases.index(f'<h4 id="{key}"')
            dossier_pos = cases.index(card)
            stem = name.replace(".", "-")
            plate_pos = cases.index(f'<figure class="dossier-plate" id="webp-case-{number}-{stem}">')
            self.assertLess(heading_pos, dossier_pos)
            self.assertLess(dossier_pos, plate_pos)
            self.assertNotIn("<h4", cases[heading_pos + 1:plate_pos])
            self.assertEqual(cases[cases.index("</h4>", heading_pos) + len("</h4>"):dossier_pos].strip(), "")
        generic = pages.render(markdown)
        article = html.split("<main>", 1)[1].split("</main>", 1)[0]
        generic_main = generic.split("<main>", 1)[1].split("</main>", 1)[0]
        for token in ("<li>", "<blockquote>", "<math ", "<table>", "<pre>", "<tr>", "<th "):
            self.assertGreaterEqual(article.count(token), generic_main.count(token))
        for gid in atlas.GOAL_IDS:
            opening = f'<p id="{gid}">'
            self.assertEqual(article.count(opening), 1, gid)
            article = article.replace(opening, "<p>", 1)
        cursor = 0
        for line in pages.document(markdown)[1].splitlines():
            if line.startswith(("<h", "<ul>", "<ol>", "</ul>", "</ol>")):
                continue
            for piece in re.split(r'<a href="[^"]+">', line):
                if piece.strip():
                    cursor = article.index(piece, cursor) + len(piece)

    def test_isolated_script(self) -> None:
        fixture = "# Café\n\n## CAFE\u0301\n\n### Café\n\nBody"
        with TemporaryDirectory() as temp:
            root = Path(temp)
            script = root / "build_pages.py"
            script.write_bytes((ROOT / "scripts/build_pages.py").read_bytes())
            source = root / "sample.md"
            source.write_text(fixture, encoding="utf-8")
            output = root / "output"
            args = ["--input-md", str(source), "--out-dir", str(output)]
            subprocess.run([sys.executable, "-I", str(script), *args], cwd=root, check=True)
            index = output / "index.html"
            self.assertEqual(list(output.iterdir()), [index])
            self.assertEqual(index.read_bytes(), pages.render(fixture).encode())
            original = Path.open

            def guard(path: Path, *args: Any, **kwargs: Any) -> Any:
                if path.resolve().is_relative_to(ROOT):
                    raise AssertionError(path)
                return original(path, *args, **kwargs)

            with patch.object(Path, "open", guard), patch.object(pages, "repo_metrics", side_effect=AssertionError):
                self.assertEqual(pages.main(args), 0)
            self.assertEqual(index.read_bytes(), pages.render(fixture).encode())
            for token in ("SCOUT:", "data-playground", "page-panel", "data-nav", "<img", "<aside>"):
                self.assertNotIn(token, index.read_text(encoding="utf-8"))
            for invalid in ([], ["--standalone-file", "x", "--output-dir", temp],
                            ["--standalone-file", "x", "--input-md", str(source)]):
                with self.assertRaises(SystemExit) as caught, redirect_stderr(io.StringIO()):
                    pages.main(invalid)
                self.assertEqual(caught.exception.code, 2)

    def test_theorem_tables(self) -> None:
        def theorem_rows(path: Path) -> list[str]:
            tables: list[str] = [body for _, tag, body in pages.blocks(path.read_text(encoding="utf-8"))
                                 if tag == "table" and body.startswith("| Name | Statement in words |")]
            self.assertEqual(len(tables), 1)
            return tables[0].splitlines()[1:]

        rows = theorem_rows(BOOK)
        self.assertEqual(rows, theorem_rows(ROOT / "lean/README.md"))
        names = [row.split("|")[1].strip() for row in rows]
        self.assertEqual(len(names), 28)
        self.assertEqual(len(set(names)), 28)
        lean = (ROOT / "lean/HowToRate.lean").read_text(encoding="utf-8")
        reports = re.findall(r"^#print axioms HowToRate\.(\w+)$", lean, re.M)
        self.assertCountEqual(names, reports)
        gate = (ROOT / "scripts/gate.py").read_text(encoding="utf-8")
        inventory = re.search(r'THEOREMS\s*=\s*set\("""(.*?)"""\.split\(\)\)', gate, re.S)
        if inventory is None:
            self.fail("missing theorem inventory")
        self.assertCountEqual(names, inventory[1].split())

    def test_repository_links(self) -> None:
        readme = ROOT / "README.md"
        sources = {path: path.read_text(encoding="utf-8") for path in
                   (readme, ROOT / "CONTRIBUTING.md", ROOT / "lean/README.md", ROOT / "models/README.md",
                    ROOT / "instruments/README.md", ROOT / "drawings/README.md",
                    ROOT / "props/README.md", ROOT / "scenes/README.md", ROOT / "clutter/README.md",
                    ROOT / "docs/visual-story-ledger.md", BOOK)}
        targets = {path: github_ids(source) for path, source in sources.items()}

        def check_link(origin: Path, href: str) -> None:
            url = urlsplit(pages.safe_url(href))
            if href.startswith("https://"):
                self.assertTrue(url.hostname, href)
                if origin == BOOK:
                    self.assertEqual(url.hostname, "github.com")
                    self.assertRegex(
                        url.path,
                        r"^/[^/]+/[^/]+/(?:issues/[0-9]+|tree/[0-9a-f]{40}|blob/[0-9a-f]{40}/.+)$",
                    )
                return

            self.assertTrue(href)
            self.assertFalse(href.startswith("//"), href)
            self.assertFalse(url.scheme or url.netloc or url.query, href)
            path = unquote(url.path)
            self.assertFalse(Path(path).is_absolute(), href)
            if origin == BOOK:
                self.assertTrue(href.startswith("#"), href)
            target = (origin.parent / path).resolve() if path else origin
            self.assertTrue(target.is_relative_to(ROOT), href)
            self.assertTrue(target.is_file(), href)
            if "#" in href:
                if target not in targets:
                    targets[target] = github_ids(target.read_text(encoding="utf-8"))
                self.assertIn(unquote(url.fragment), targets[target], href)

        self.assertEqual(github_ids("# `One`\n# One\n# One"), {"one", "one-1", "one-2"})
        self.assertEqual(destinations("`[skip](x)` [keep](y)"), ["y"])
        with self.assertRaises(AssertionError):
            destinations("[broken](target")

        for origin, source in sources.items():
            for href in destinations(source):
                with self.subTest(origin=origin, href=href):
                    check_link(origin, href)

        bookmarks = destinations(sources[readme])
        compiler_ids = [key for level, _, key in pages.headings(sources[BOOK]) if level == 2]
        self.assertEqual(compiler_ids, [part.replace("--", "-") for part in PARTS])
        for part in PARTS:
            self.assertIn(f"docs/how-to-rate.md#{part}", bookmarks)
            self.assertIn(part, targets[BOOK])

        for bad in ("missing.md", "docs/how-to-rate.md#missing", "%2e%2e/README.md",
                    "docs/how-to-rate.md#" + PARTS[0].replace("--", "-")):
            with self.subTest(bad=bad), self.assertRaises(AssertionError):
                check_link(readme, bad)

    def test_contents(self) -> None:
        html = pages.render("### A\n## A\n### A\n#### A\n# A\n### A")
        nav = html.split('<nav aria-label="Contents">')[1].split("</nav>")[0]
        self.assertEqual(nav, '<ul><li><a href="#a">A</a></li><li><a href="#a-2">A</a>'
                         '<ul><li><a href="#a-3">A</a></li></ul></li><li><a href="#a-5">A</a></li>'
                         '<li><a href="#a-6">A</a></li></ul>')

    def test_quotes(self) -> None:
        source = "Lead\n> *one* `two`\n> # <tag> $x$\n\n> > three\nEnd\n```span```\n~~~\n> literal\n~~~"
        html = pages.render(source)
        self.assertEqual(pages.headings(source), [])
        self.assertIn("<p>Lead</p>", html)
        self.assertIn("<p> &gt; empty</p>", pages.render(" > empty"))
        self.assertEqual(html.count("<blockquote>"), 2)
        self.assertIn("<blockquote><p><em>one</em> <code>two</code></p><p># &lt;tag&gt; <math ", html)
        self.assertIn("</math></p></blockquote>", html)
        self.assertIn("<blockquote><p>&gt; three</p></blockquote>", html)
        self.assertIn("<p>End\n<code>span</code></p>", html)
        self.assertIn("<pre><code>&gt; literal</code></pre>", html)
        self.assertIn("<p><code>x</code></p>", pages.render("```x```"))

    def test_fences(self) -> None:
        source = "# A\n  ````md\n## hidden\n```\n~~~~~\n$\\bad$\n````x\n`````  \n~~~\n# hidden\n~~~\n###### B"
        self.assertEqual(pages.headings(source), [(1, "A", "a"), (6, "B", "b")])
        html = pages.render(source)
        self.assertEqual(html.count("<pre>"), 2)
        self.assertEqual(re.findall(r' id="([^"]+)"', html), ["a", "b"])
        for read in (pages.headings, pages.render):
            with self.assertRaisesRegex(ValueError, "line 2"):
                read("A\n~~~\n```")

    def test_unicode(self) -> None:
        source = "# **Café**\n## CAFE\u0301\n### café\n# Café 2\n# !!!\n# Straße\n# STRASSE"
        ids = [key for _, _, key in pages.headings(source)]
        self.assertEqual(ids, ["café", "café-2", "café-3", "café-2-2", "section", "strasse", "strasse-2"])
        self.assertIn('href="#caf%C3%A9"', pages.render(source))

    def test_links_and_markup(self) -> None:
        html = pages.render("<img src=x> `$bad$` [local](docs/a) [web](https://example.org)")
        self.assertIn("&lt;img src=x&gt;", html)
        self.assertIn("<code>$bad$</code>", html)
        self.assertIn('href="docs/a"', html)
        self.assertIn('href="https://example.org"', html)
        for url in ("javascript:alert", "data:text/html,x", "//example.org", "http://host", "\\host", "%0a", "x\tz", "https:///"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                pages.render(f"[bad]({url})")

    def test_math(self) -> None:
        html = pages.render(r"$\text{two words}$" + "\n\n" + r"$$\sum_{i=1}^n \frac{\sqrt{x}}{\alpha}\le y$$")
        self.assertIn("<mtext>two\u00a0words</mtext>", html)
        for tag in ("msubsup", "mfrac", "msqrt"):
            self.assertIn(f"<{tag}>", html)
        self.assertIn('aria-label="\\text{two words}"', html)
        for bad in (r"$\bad{x}$", "$x", "$$x$", "$x^$", "$x}$", r"$\frac{x}$", "$x^{2$", "$x^2^3$"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                pages.render(bad)

    def test_external(self) -> None:
        with TemporaryDirectory() as temp, patch.object(pages, "repo_metrics", side_effect=AssertionError):
            source = Path(temp) / "other.md"
            source.write_text("# Other\n\nBody", encoding="utf-8")
            args = ["--input-md", str(source), "--output-dir", temp]
            self.assertEqual(pages.main(args), 0)
            output = (Path(temp) / "index.html").read_text(encoding="utf-8")
            self.assertEqual(output, pages.render("# Other\n\nBody"))
            self.assertNotIn("<aside>", output)
            self.assertNotIn("github.com", output)
            self.assert_policy(output)
            with patch.object(pages, "BOOK", source):
                self.assertEqual(pages.main([*args[:-2], "--out-dir", temp]), 0)
                self.assertEqual((Path(temp) / "index.html").read_text(encoding="utf-8"), output)
            for content in ("~~~", r"$\unknown$"):
                source.write_text(content, encoding="utf-8")
                with redirect_stderr(io.StringIO()) as errors:
                    self.assertEqual(pages.main(args), 2)
                self.assertIn("line 1", errors.getvalue())

    def test_symlinks(self) -> None:
        with TemporaryDirectory() as temp:
            root = Path(temp)
            fixture = root / "fixture"
            fixture.mkdir()
            ordinary = fixture / "test_real.py"
            ordinary.touch()
            (root / "how_to_rate.py").symlink_to(ordinary)
            for folder in ("scripts", "tests"):
                directory = root / folder
                directory.symlink_to(fixture, target_is_directory=True)
                self.assertEqual(pages.repo_metrics(root)["python_files"], 0)
                directory.unlink()
                directory.mkdir()
                (directory / "test_link.py").symlink_to(ordinary)
            self.assertEqual(pages.repo_metrics(root), {"python_files": 0, "lean_files": 0, "test_files": 0})

    def test_counts(self) -> None:
        with TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("how_to_rate.py", "scripts/a.py", "tests/helper.py", "lean/HowToRate.lean",
                         "lean/HowToRate/Sub/A.lean", "build/tests/test_bad.py", "lean/.lake/build/B.lean"):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
            self.assertEqual(pages.repo_metrics(root), {"python_files": 3, "lean_files": 2, "test_files": 0})
            (root / "tests/test_more.py").touch()
            self.assertEqual(pages.repo_metrics(root), {"python_files": 4, "lean_files": 2, "test_files": 1})


if __name__ == "__main__":
    unittest.main()
