# SPDX-License-Identifier: MIT-0
"""Offline Markdown subset. Math commands are SYMBOLS plus frac, sqrt and text."""

import argparse
import base64
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from collections.abc import Callable, Iterator, Sequence
from functools import lru_cache
from html import escape
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import quote, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "docs/how-to-rate.md"
SYMBOLS = dict(zip(
    "iff preceq sum le leq ge geq ne neq times cdot pm in subseteq to infty forall exists "
    "alpha beta gamma delta epsilon theta lambda mu pi rho sigma phi omega "
    "Gamma Delta Theta Lambda Pi Sigma Phi Omega".split(),
    "⇔≼∑≤≤≥≥≠≠×·±∈⊆→∞∀∃αβγδεθλμπρσφωΓΔΘΛΠΣΦΩ",
    strict=True,
))


def python_files(folder: Path) -> list[Path]:
    if folder.is_symlink():
        return []
    return [path for path in folder.glob("*.py") if not path.is_symlink()]


def repo_metrics(repo_root: Path) -> dict[str, int]:
    tests = python_files(repo_root / "tests")
    sources = [repo_root / "how_to_rate.py", *python_files(repo_root / "scripts"), *tests]
    lean = repo_root / "lean"
    library = lean / "HowToRate"
    proofs = [lean / "HowToRate.lean"]
    if library.is_dir() and not library.is_symlink():
        proofs.extend(nested_lean(library))
    return {
        "python_files": sum(not p.is_symlink() and p.is_file() for p in sources),
        "test_files": sum(p.is_file() and p.match("test_*.py") for p in tests),
        "lean_files": sum(p.is_file() for p in proofs),
    }


def nested_lean(folder: Path) -> Iterator[Path]:
    for path in folder.iterdir():
        if path.is_symlink():
            continue
        if path.is_dir():
            if path.name not in {"build", "dist", "target"} and not path.name.startswith("."):
                yield from nested_lean(path)
        elif path.suffix == ".lean":
            yield path


class Formula:
    def __init__(self, source: str) -> None:
        self.tokens = re.findall(r"\\text\{[^{}]*\}|\\[A-Za-z]+|\d+(?:\.\d+)?|\S", source)
        self.pos = 0

    def peek(self) -> str:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else ""

    def atom(self) -> str:
        token = self.peek()
        if token in {"", "}", "^", "_", "\\"}:
            raise ValueError("missing math operand")
        self.pos += 1
        if token == "{":
            group = self.row()
            if self.peek() != "}":
                raise ValueError("unclosed group")
            self.pos += 1
            return group
        if token == r"\frac":
            return f"<mfrac>{self.atom()}{self.atom()}</mfrac>"
        if token == r"\sqrt":
            return f"<msqrt>{self.atom()}</msqrt>"
        if token.startswith(r"\text{"):
            content = escape(token[6:-1]).replace(" ", "\u00a0")
            return f"<mtext>{content}</mtext>"
        if token in {r"\max", r"\log"}:
            return f"<mi>{token[1:]}</mi>"
        if token.startswith("\\"):
            if token[1:] not in SYMBOLS:
                raise ValueError(f"unknown command {token}")
            token = SYMBOLS[token[1:]]
        tag = "mi" if token.isalpha() else "mn" if token[0].isdigit() else "mo"
        return f"<{tag}>{escape(token)}</{tag}>"

    def row(self) -> str:
        items: list[str] = []
        while self.peek() not in {"", "}"}:
            base = self.atom()
            scripts: dict[str, str] = {}
            while self.peek() in {"_", "^"}:
                key = self.peek()
                if key in scripts:
                    raise ValueError("duplicate script")
                self.pos += 1
                scripts[key] = self.atom()
            if scripts:
                tag = "msubsup" if len(scripts) == 2 else "msub" if "_" in scripts else "msup"
                base = f'<{tag}>{base}{scripts.get("_", "")}{scripts.get("^", "")}</{tag}>'
            items.append(base)
        if not items:
            raise ValueError("empty math")
        return "<mrow>" + "".join(items) + "</mrow>"

    def emit(self, source: str, display: bool) -> str:
        body = self.row()
        if self.peek():
            raise ValueError("unexpected closing brace")
        mode = "block" if display else "inline"
        return f'<math xmlns="http://www.w3.org/1998/Math/MathML" display="{mode}" aria-label="{escape(source)}">{body}</math>'


def safe_url(url: str) -> str:
    decoded = unquote(url)
    if any(ord(c) < 32 or ord(c) == 127 or c == "\\" for c in url + decoded):
        raise ValueError("unsafe link")
    for value in (url, decoded):
        parsed = urlsplit(value)
        if value != value.strip() or value.startswith("//") or (parsed.scheme and (parsed.scheme != "https" or not parsed.hostname)):
            raise ValueError("unsafe link")
    if url.startswith("#"):
        return "#" + quote(decoded[1:], safe="")
    return url


INLINE = re.compile(r"(`+)(.+?)\1|\[([^\]]+)\]\(([^)]*)\)|(\$\$?)(.*?)\5|(\*\*|\*)(.+?)\7|\$", re.S)


Route = Callable[[str], str]


def inline(value: str, plain: bool = False, route: Route = safe_url) -> str:
    parts: list[str] = []
    end = 0
    for match in INLINE.finditer(value):
        prefix = value[end:match.start()]
        parts.append(prefix if plain else escape(prefix))
        end = match.end()
        if match[1]:
            parts.append(match[2] if plain else f"<code>{escape(match[2])}</code>")
        elif match[3]:
            url = route(match[4])
            label = inline(match[3], plain, route)
            parts.append(label if plain else f'<a href="{escape(url)}">{label}</a>')
        elif match[5]:
            source = match[6].strip()
            math = Formula(source).emit(source, match[5] == "$$")
            parts.append(source if plain else math)
        elif match[7]:
            tag = "strong" if match[7] == "**" else "em"
            inner = inline(match[8], plain, route)
            parts.append(inner if plain else f"<{tag}>{inner}</{tag}>")
        else:
            raise ValueError("unclosed math")
    tail = value[end:]
    return "".join(parts) + (tail if plain else escape(tail))


FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")
TITLE = re.compile(r" {0,3}(#{1,6})(?:\s+|$)(.*)")
ITEM = re.compile(r" {0,3}([-+*]|\d+\.)\s+(.*)")


def opener(line: str) -> str:
    match = FENCE.match(line)
    if not match or (match[1].startswith("`") and "`" in line[match.end():]):
        return ""
    return match.group(1)


def quoted(line: str) -> bool:
    return line.startswith("> ") and bool(line[2:].strip())


def blocks(markdown: str) -> Iterator[tuple[int, str, str]]:
    lines = markdown.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        start = i + 1
        i += 1
        if not line.strip():
            continue
        if marker := opener(line):
            close = re.compile(r" {0,3}" + marker[0] + "{%d,}" % len(marker) + r"\s*")
            while i < len(lines) and not close.fullmatch(lines[i]):
                i += 1
            if i == len(lines):
                raise ValueError(f"line {start}: unclosed fence")
            yield start, "pre", "\n".join(lines[start:i])
            i += 1
        elif quoted(line):
            while i < len(lines) and quoted(lines[i]):
                i += 1
            yield start, "quote", "\n".join(row[2:] for row in lines[start - 1:i])
        elif title := TITLE.fullmatch(line):
            yield start, f"h{len(title[1])}", re.sub(r"\s+#+\s*$", "", title[2]).strip()
        elif item := ITEM.fullmatch(line):
            yield start, "ol" if item[1].endswith(".") else "ul", item[2]
        elif line.strip().startswith("|") and i < len(lines) and re.fullmatch(r"\s*\|(?:\s*:?-{3,}:?\s*\|)+\s*", lines[i]):
            i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                i += 1
            yield start, "table", "\n".join([line, *lines[start + 1:i]])
        else:
            while i < len(lines) and lines[i].strip() and not TITLE.match(lines[i]) and not ITEM.match(lines[i]):
                if lines[i].strip().startswith("|") or opener(lines[i]) or quoted(lines[i]):
                    break
                i += 1
            yield start, "p", "\n".join(lines[start - 1:i])


def table(value: str, route: Route = safe_url) -> str:
    rows: list[str] = []
    width = 0
    for line in value.splitlines():
        cells = line.strip().strip("|").split("|")
        if rows and len(cells) != width:
            raise ValueError("uneven table")
        width = len(cells)
        tag = "td" if rows else 'th scope="col"'
        content = "".join(f"<{tag}>{inline(cell.strip(), route=route)}</{tag.split()[0]}>" for cell in cells)
        rows.append(f"<tr>{content}</tr>")
    return "<table><thead>" + rows[0] + "</thead><tbody>" + "".join(rows[1:]) + "</tbody></table>"


Heading = tuple[int, str, str]


Block = tuple[int, str, str]


def plan(source: list[Block]) -> dict[int, Heading]:
    titles: dict[int, Heading] = {}
    used: set[str] = set()
    for number, tag, value in source:
        if tag.startswith("h"):
            try:
                title = inline(value, True)
                folded = unicodedata.normalize("NFC", title).casefold()
                stem = re.sub(r"[\W_]+", "-", folded).strip("-") or "section"
                anchor = stem
                suffix = 2
                while anchor in used:
                    anchor = f"{stem}-{suffix}"
                    suffix += 1
                used.add(anchor)
                titles[number] = int(tag[1]), title, anchor
            except ValueError as error:
                raise ValueError(f"line {number}: {error}") from error
    return titles


def document(markdown: str) -> tuple[list[Heading], str]:
    source = list(blocks(markdown))
    titles = plan(source)
    return list(titles.values()), emit(source, titles)


def emit(source: list[Block], titles: dict[int, Heading], route: Route = safe_url,
         before: dict[int, str] | None = None, after: dict[int, str] | None = None,
         targets: dict[int, str] | None = None) -> str:
    body: list[str] = []
    active = ""
    for number, tag, value in source:
        if active and (active != tag or before and number in before):
            body.append(f"</{active}>")
            active = ""
        if before and number in before:
            body.append(before[number])
        try:
            if number in titles:
                anchor = titles[number][2]
                body.append(f'<{tag} id="{anchor}" tabindex="-1">{inline(value, route=route)}</{tag}>')
            elif tag in {"ul", "ol"}:
                if not active:
                    active = tag
                    body.append(f"<{tag}>")
                body.append(f"<li>{inline(value, route=route)}</li>")
            elif tag == "quote":
                paragraphs = "".join(f"<p>{inline(row, route=route)}</p>" for row in value.splitlines())
                body.append(f"<blockquote>{paragraphs}</blockquote>")
            elif tag == "pre":
                body.append(f"<pre><code>{escape(value)}</code></pre>")
            elif tag == "table":
                body.append(table(value, route))
            else:
                target = f' id="{escape(targets[number])}"' if targets and number in targets else ""
                body.append(f"<p{target}>{inline(value, route=route)}</p>")
            if after and number in after:
                if active:
                    body.append(f"</{active}>")
                    active = ""
                body.append(after[number])
        except ValueError as error:
            raise ValueError(f"line {number}: {error}") from error
    if active:
        body.append(f"</{active}>")
    return "\n".join(body)


def headings(markdown: str) -> list[tuple[int, str, str]]:
    return document(markdown)[0]


STYLE = """body{margin:auto;padding:1rem;font:1.125rem/1.65 ui-serif,Georgia,serif;color:#182633;background:#ffffff;overflow-wrap:anywhere}
main,aside,nav{min-width:0;max-width:72ch;margin-inline:auto;width:100%}
h1,h2,h3,h4,h5,h6,nav,aside{font-family:system-ui,sans-serif;line-height:1.3}
h1{font-size:clamp(2rem,4vw,3.2rem)}h2{font-size:clamp(1.6rem,3vw,2.2rem);margin-top:4rem;border-top:1px solid;padding-top:1.5rem}
h3{margin-top:2.5rem}a{color:#154f73;text-decoration:underline}
:focus-visible,:target{outline:3px solid #095879;outline-offset:3px}
nav{font-size:1rem}nav ul{list-style:none;padding:0}nav ul ul{padding-left:1rem}nav a{display:block;padding:.3rem}
table,pre,math[display=block]{display:block;max-width:100%;overflow:auto}
table{border-collapse:collapse;font-size:.95em}th,td{padding:.5rem;text-align:left;border:1px solid #78909c}
th,blockquote,pre,aside{background:#eef5f7}pre,aside,blockquote{padding:1rem;margin:1rem 0;box-sizing:border-box}
blockquote{border-left:4px solid #154f73}blockquote p{margin:.25rem}code{overflow-wrap:anywhere}
@media (width > 64rem){
body{display:grid;grid-template-columns:18rem minmax(0,72ch);justify-content:center;column-gap:3rem}
nav{position:sticky;top:1rem;max-height:calc(100vh - 2rem);overflow:auto;align-self:start;padding:.5rem;box-sizing:border-box}
main,aside{grid-column:2}}"""
SCRIPT = """function navigate(){
  try {
    const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (target) target.focus();
  } catch (error) { return; }
}
window.addEventListener("load", navigate);
window.addEventListener("hashchange", navigate);"""


def digest(content: str) -> str:
    return "sha256-" + base64.b64encode(hashlib.sha256(content.encode()).digest()).decode()


def render(markdown: str) -> str:
    return page(markdown, None)


def contents(titles: list[Heading]) -> str:
    entries: list[tuple[str, list[str]]] = []
    children: list[str] | None = None
    for level, name, key in titles:
        if level > 3:
            continue
        link = f'<a href="#{quote(key)}">{escape(name)}</a>'
        if level == 3 and children is not None:
            children.append(f"<li>{link}</li>")
            continue
        nested: list[str] = []
        entries.append((link, nested))
        children = nested if level == 2 else None

    items: list[str] = []
    for link, group in entries:
        sublist = "<ul>" + "".join(group) + "</ul>" if group else ""
        items.append(f"<li>{link}{sublist}</li>")
    return "<ul>" + "".join(items) + "</ul>"


def page(markdown: str, metrics: dict[str, int] | None) -> str:
    titles, body = document(markdown)
    title = escape(titles[0][1]) if titles else "Document"
    nav = contents(titles)
    banner = ""
    if metrics is not None:
        banner = (f'<aside>{metrics["python_files"]} Python files including {metrics["test_files"]} test modules · '
                  f'{metrics["lean_files"]} Lean files</aside>')
    policy = security(STYLE, SCRIPT)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{policy}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{STYLE}</style></head>
<body><nav aria-label="Contents">{nav}</nav><main>{body}</main>{banner}
<script>{SCRIPT}</script></body></html>
"""


def security(style: str, script: str) -> str:
    return ("default-src 'none'; base-uri 'none'; form-action 'none'; object-src 'none'; "
            f"img-src 'self' data:; style-src '{digest(style)}'; script-src '{digest(script)}'")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--output-dir", "--out-dir", type=Path)
    group.add_argument("--standalone-file", type=Path)
    parser.add_argument("--input-md", type=Path)
    args = parser.parse_args(argv)
    if args.input_md and args.standalone_file:
        parser.error("--input-md requires --output-dir")
    source = args.input_md or BOOK
    try:
        markdown = source.read_text(encoding="utf-8")
        if args.input_md:
            html = render(markdown)
            args.output_dir.mkdir(parents=True, exist_ok=True)
            (args.output_dir / "index.html").write_bytes(html.encode())
            return 0
        files = publication(markdown, args.standalone_file is not None)
        for name, data in files.items():
            path = args.standalone_file or args.output_dir / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"{source}: {error}", file=sys.stderr)
        return 2
    return 0


PROMPTS = (
    "Six prism rays · Chebyshev delivery-box lab · four-part harbor story",
    "Trace the claim · anchor four shared goals · test claim delivery",
    "Six reusable questions · finite-to-asymptotic panels · scaling lab",
    "Spot scalar and counter collapse · check exact gaps · quantization loupe",
    "Check eligibility · keep the exact frontier · allocate four-stage savings",
    "Seven pinned case dossiers · 28 Lean 4 proofs · manifest auditor",
)


def verify_webp_header(data: bytes, name: str) -> None:
    size = int.from_bytes(data[16:20], "little")
    width = int.from_bytes(data[26:28], "little") & 0x3FFF
    height = int.from_bytes(data[28:30], "little") & 0x3FFF
    if (data[:4] != b"RIFF" or data[8:16] != b"WEBPVP8 " or size < 10
            or int.from_bytes(data[4:8], "little") + 8 != len(data)
            or 20 + size + (size & 1) != len(data)
            or data[20] & 1 or data[23:26] != bytes.fromhex("9d012a")
            or (width, height) != (1248, 832)):
        raise RuntimeError(f"{name}: expected one 1248 × 832 VP8 keyframe")


def render_plate_webp(jpg_path: Path) -> bytes:
    path = jpg_path.resolve(strict=True)
    stat = path.stat()
    for encoder in ("cwebp", "magick", "convert"):
        if shutil.which(encoder):
            return _encode_plate(path, stat.st_mtime_ns, stat.st_size, encoder)
    raise RuntimeError("Install cwebp or ImageMagick (magick or convert) to publish the atlas")


@lru_cache(maxsize=64)
def _encode_plate(path: Path, mtime_ns: int, size: int, encoder: str) -> bytes:
    with tempfile.TemporaryDirectory() as folder:
        output = Path(folder).resolve() / "plate.webp"
        if encoder == "cwebp":
            args = [encoder, "-quiet", "-q", "82", "-m", "6", "-metadata", "none", str(path), "-o", str(output)]
        else:
            args = [encoder, str(path), "-strip", "-quality", "82", "-define", "webp:lossless=false",
                    "-define", "webp:method=6", str(output)]
        try:
            subprocess.run(args, cwd=folder, check=True, timeout=60)
            data = output.read_bytes()
        except (OSError, subprocess.SubprocessError) as exc:
            raise RuntimeError(f"{encoder} failed to render {path.name}: {exc}") from exc
        verify_webp_header(data, path.name)
        return data


def publication(markdown: str, bundle: bool) -> dict[str, bytes]:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    if TYPE_CHECKING:
        import interactive_labs
        import visual_atlas
    else:
        if __package__:
            from scripts import interactive_labs, visual_atlas
        else:
            import interactive_labs
            import visual_atlas

    specs = visual_atlas.PAGES
    home, vision, concepts, pitfalls, calculus, cases = specs
    source = list(blocks(markdown))
    titles = plan(source)
    groups: dict[str, list[Block]] = {p.slug: [] for p in specs}
    sitemap_anchors: dict[str, tuple[Heading, ...]] = {}
    counts = [0] * 5
    part = 0
    dossiers: list[int] = []
    owner = home
    before: dict[int, str] = {}
    after: dict[int, str] = {}
    diagrams = {
        1: (visual_atlas.vision_visuals, "pipeline compass".split()),
        2: (visual_atlas.concept_diagram, "dag midstate prefix corridor pir memory".split()),
        3: (visual_atlas.pitfall_diagram, "meters blind-spot fan loupe".split()),
        4: (visual_atlas.calculus_diagram, "bridge guards ratio waterfall yukon".split()),
    }

    files: dict[str, bytes] = {}

    def plate_src(filename: str) -> str:
        master = Path(filename).with_suffix(".jpg")
        path = "assets/" + master.with_suffix(".webp").name
        data = render_plate_webp(ROOT / "docs/assets" / master.name)
        if bundle:
            return "data:image/webp;base64," + base64.b64encode(data).decode()
        files[path] = data
        return path

    def section_plate(page: visual_atlas.PageSpec) -> str:
        return visual_atlas.section_plate(page.section_key, plate_src(page.section_key + ".webp"))

    pending_lab = ""
    goal_targets: dict[int, str] = {}
    for block in source:
        number, tag, value = block
        if tag in ("h2", "h3") and pending_lab:
            tail = groups[owner.slug][-1][0]
            after[tail] = after.get(tail, "") + interactive_labs.playground_html(pending_lab)
            pending_lab = ""
        if tag == "h2":
            part += 1
            owner = next(p for p in specs if p.part == part)
        elif tag == "h3":
            counts[part] += 1
            ordinal = counts[part]
            owner, = [p for p in specs if p.part == part and ordinal in p.h3s]
            if owner == cases:
                if ordinal > 6:
                    key = ("prism", "harness", "kernel", "receipt")[ordinal - 7]
                    after[number] = visual_atlas.cases_proofs_diagram(key)
                    if key == "kernel":
                        after[number] = section_plate(owner) + after[number]
            else:
                draw, keys = diagrams[part]
                key = keys[ordinal - 1]
                if key == "pipeline":
                    after[number] = visual_atlas.section_plate("pipeline-at-sea", plate_src("pipeline-at-sea.webp"))
                elif key in ("loupe", "waterfall"):
                    pending_lab = key
                    after[number] = ""
                elif key in interactive_labs.PLAYGROUND_KINDS:
                    after[number] = interactive_labs.playground_html(key)
                else:
                    after[number] = draw(key)
                if key in ("compass", "pir", "loupe", "waterfall"):
                    after[number] = section_plate(owner) + after[number]
                if owner == concepts:
                    after[number] = visual_atlas.concept_crest(ordinal) + after[number]
        elif tag == "h4":
            dossiers.append(number)
        elif owner == pitfalls and value.startswith("A hard ceiling"):
            before[number] = visual_atlas.pitfall_diagram("cliff")
        elif owner == vision and counts[1] == 2 and tag == "p" and value.startswith("**"):
            goal_targets[number] = visual_atlas.GOAL_IDS[len(goal_targets)]
        if number in titles:
            before[number] = before.get(number, "") + visual_atlas.section_beacon(titles[number][2], part, owner.slug)
        groups[owner.slug].append(block)
    if counts != [0, 2, 6, 4, 10] or len(dossiers) != 7 or sum(map(len, groups.values())) != len(source):
        raise ValueError("unexpected book structure")

    for spec in specs:
        extra: list[Heading] = []
        if spec != home:
            extra.append((1, spec.title, "title-" + spec.slug))
        if spec == cases:
            extra.append((2, "Cases and proofs", "cases-overview"))
        sitemap_anchors[spec.slug] = (*extra, *(titles[n] for n, _, _ in groups[spec.slug] if n in titles))
    owners = {key: slug for slug, rows in sitemap_anchors.items() for _, _, key in rows}
    landmarks = {
        "webp-three-worlds-observatory": "index",
        "opening-decision": "index",
        "field-guide": "index",
        **dict.fromkeys(visual_atlas.GOAL_IDS, "vision"),
        "play-budget": "index",
        "box-story": "index",
        "play-claim": "vision",
        "play-scaling": "concepts",
        "play-loupe": "pitfalls",
        "calculus-pipeline": "calculus",
        "play-waterfall": "calculus",
        "play-auditor": "cases-and-proofs",
    }
    overlap = set(owners) & set(landmarks)
    if overlap:
        raise ValueError(f"landmark overlaps heading anchor: {sorted(overlap)}")
    owners.update(landmarks)
    by_slug = {p.slug: p for p in specs}

    def resolver(current: str) -> Route:
        def resolve(url: str) -> str:
            if url in by_slug:
                return "#page-" + url if bundle else by_slug[url].filename
            if not url.startswith("#"):
                if not url.startswith("https://"):
                    raise ValueError(f"unknown publication link {url}")
                return safe_url(url)
            key = unquote(url[1:], errors="strict")
            if key not in owners:
                raise ValueError(f"unknown source fragment {url}")
            dest = owners[key]
            return ("" if bundle or dest == current else by_slug[dest].filename) + "#" + quote(key)
        return resolve

    for number in dossiers:
        after[number] = visual_atlas.case_dossier_card(titles[number][1], resolver(cases.slug), plate_src) + after.get(number, "")

    def card(index: int, route: Route, label: str) -> str:
        chapter = specs[index]
        theme = visual_atlas.PAGE_THEMES[chapter.slug]
        return (f'<a class="card" data-theme="{theme}" href="{escape(route(chapter.slug))}">'
                f'{visual_atlas.chapter_icon_svg(chapter.slug)} <small>{label}</small>'
                f'<strong>{escape(chapter.title)}</strong>{escape(PROMPTS[index])}</a>')

    def panel(index: int) -> str:
        chapter = specs[index]
        slug = chapter.slug
        route = resolver(slug)
        rows = sitemap_anchors[slug]
        rail = visual_atlas.sidebar_nav_html(slug, sitemap_anchors, route, bundle)
        theme = visual_atlas.PAGE_THEMES[slug]
        hero = visual_atlas.theme_crest(slug) + visual_atlas.cali_mascot(chapter.pose, chapter.tips)
        hero += f'<div class="hero">{visual_atlas.hero_plate(slug, plate_src(chapter.plate))}</div>'
        if chapter == home:
            links = {p.slug: route(p.slug) for p in specs}
            links.update({key: route("#" + key) for level, _, key in sitemap_anchors[concepts.slug] if level == 3})
            links.update({key: route("#" + key) for key in visual_atlas.GOAL_IDS})
        if chapter == calculus:
            hero += visual_atlas.nautilus_calculus_html(plate_src, route)
            hero += ('<p>Teal columns mark candidates. Amber tablets mean “Get the ruler: limits and rounding”. '
                     'Violet bipyramids track credit for a change.</p>')
        else:
            hero += visual_atlas.chapter_strip_html(slug, route)
        intro = ""
        if chapter == home:
            first = groups[slug][0][0]
            after[first] = f'<strong class="subtitle">{escape(home.title)}</strong>' + hero
        else:
            for level, title, anchor in rows:
                if anchor.startswith("title-") or anchor == "cases-overview":
                    intro += visual_atlas.section_beacon(anchor, chapter.part, slug)
                    intro += f'<h{level} id="{anchor}" tabindex="-1">{escape(title)}</h{level}>'
                    if level == 1:
                        intro += hero
        content = groups[slug][:1] if chapter == home else groups[slug]
        body = emit(content, titles, route, before, after, goal_targets)
        if chapter == home:
            body += visual_atlas.opening_html(route)
            body += visual_atlas.picture_story_html(plate_src) + interactive_labs.playground_html("budget")
            body += visual_atlas.prism_rays_html(links) + visual_atlas.field_guide_html()
            body += section_plate(home) + visual_atlas.home_atlas_html(links)
            body += emit(groups[slug][1:], titles, route)
        if chapter == vision:
            body += interactive_labs.playground_html("claim")
        if chapter == concepts:
            body += interactive_labs.playground_html("scaling")
        if chapter == cases:
            body += interactive_labs.playground_html("auditor")
        adjacent = "".join(card(i, route, label) for i, label in ((index - 1, "← Previous"), (index + 1, "Next →"))
                           if 0 <= i < len(specs))
        return (f'<section class="page-panel" id="page-{slug}" data-page="{slug}" tabindex="-1" data-theme="{theme}">'
                f'<nav aria-label="Contents">{rail}</nav><div class="chapter">{intro}{body}'
                f'<div class="cards">{adjacent}</div></div></section>')

    style = "\n".join((STYLE, visual_atlas.VISUAL_STYLE, interactive_labs.LAB_STYLE, SITE_STYLE))
    script = "\n;\n".join((ROUTER, visual_atlas.VISUAL_SCRIPT, interactive_labs.LAB_SCRIPT)) + "\n;"
    if re.search(r"</(?:style|script)", style + script, re.I):
        raise ValueError("raw text delimiter")
    metrics = repo_metrics(ROOT)
    banner = (f'<aside>{metrics["python_files"]} Python files including {metrics["test_files"]} test modules · '
              f'{metrics["lean_files"]} Lean files</aside>')
    for i, spec in enumerate(specs):
        route = resolver(spec.slug)
        links_for_nav: list[str] = []
        for p in specs:
            current = ' aria-current="page"' if not bundle and p.slug == spec.slug else ""
            theme = visual_atlas.PAGE_THEMES[p.slug]
            links_for_nav.append(f'<a data-nav="{p.slug}" href="{route(p.slug)}"{current} data-theme="{theme}">'
                                 f'{visual_atlas.chapter_icon_svg(p.slug, 20)} {escape(p.nav_label)}</a>')
        nav = "".join(links_for_nav)
        lab_ids = tuple("play-" + kind for kind in interactive_labs.PLAYGROUND_KINDS)
        scout = visual_atlas.agent_scout_atlas("standalone" if bundle else spec.slug, sitemap_anchors, lab_ids)
        panels = "\n".join(panel(j) for j in range(len(specs)) if bundle or j == i)
        html = f"""<!doctype html>
{scout}
<html lang="en"><head>
<meta http-equiv="Content-Security-Policy" content="{security(style, script)}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(spec.title)}</title><style>{style}</style></head>
<body class="atlas"><nav aria-label="Atlas">{nav}</nav><main>{panels}</main>{banner}
<script>{script}</script></body></html>
"""
        files[spec.filename] = html.encode("utf-8-sig")
        if bundle:
            break
    return files


SITE_STYLE = """body.atlas{display:block;background:#fbf8f1;color:#182633;max-width:98rem;padding:0 clamp(1rem,3vw,3rem) 12rem}
.atlas main,.atlas nav{max-width:none}.atlas .chapter{width:100%;margin-block:0}
.atlas :is(button,input){max-width:100%}
.atlas button{color:#182633;background:#fffdf9;border:1px solid #0f5c6e}
.atlas [data-playground]>p{max-width:68ch}
.atlas [data-playground]{overflow:auto}.atlas figure figcaption{font:1rem/1.5 system-ui,sans-serif}
.atlas .page-panel:focus{outline:none}
.atlas .chapter>h1{font-size:clamp(2rem,4.4vw,3.8rem);margin-bottom:1rem}
.atlas .subtitle{display:inline-block;font:600 1.15rem/1.4 system-ui,sans-serif}
.atlas .page-panel>nav a{text-decoration:none}
.atlas a{color:#0f5c6e;text-underline-offset:.2em}
.atlas>nav{display:flex;flex-wrap:wrap;justify-content:center;position:sticky;top:0;z-index:10;
background:#fbf8f1;border-bottom:2px solid #d9822b;padding:.6rem 0;gap:.25rem}
.atlas>nav a,button{padding:.55rem .85rem;font-weight:650;border-radius:2rem;text-decoration:none}
.atlas>nav a[data-theme],.atlas .card[data-theme]{color:var(--theme-ink);background:var(--theme-wash)}
.atlas>nav a[data-theme]:is(:hover,[aria-current=page]),.atlas .card[data-theme]:hover{
  background:var(--theme-glow);color:var(--theme-ink);box-shadow:inset 0 0 0 2px var(--theme-accent)}
.atlas .card[data-theme]{border-top:4px solid var(--theme-accent)}
.card[data-theme] small{color:inherit}
.atlas [aria-current=page],.atlas button[aria-pressed=true]{background:#0f5c6e;color:white}
.atlas :focus-visible{outline:3px solid #c85a32;outline-offset:3px}
html:has(body.cali-floating){scroll-padding-bottom:12rem}
.atlas [id]{scroll-margin-top:8rem;scroll-margin-bottom:12rem}.chapter{min-width:0;max-width:78rem;margin:auto}
.chapter>:is(p,ul,ol:not(.strip),blockquote){max-width:68ch}
.atlas h1{letter-spacing:-.04em;line-height:1.08;text-wrap:balance}
.atlas .chapter :is(h2,h3){color:var(--theme-ink);border-bottom:2px solid var(--theme-accent)}
.atlas .chapter blockquote{border-color:var(--theme-accent)}
.atlas .chapter blockquote{background:var(--theme-wash);color:var(--theme-ink)}
.atlas .page-panel a,.atlas .subtitle{color:var(--theme-ink)}
.page-panel>nav{position:static;box-sizing:border-box;font: .9rem/1.35 system-ui,sans-serif;margin:1rem auto;
  background:#fffdf9;border:1px solid #dbcdb8;border-left:4px solid var(--theme-accent);border-radius:1rem;
  padding:.85rem;box-shadow:0 4px 0 #18263310}
.nav-head,.atlas .page-panel>nav a{display:flex;align-items:center;gap:.45rem}
.nav-head{padding:.2rem .55rem .65rem;border-bottom:1px solid #dbcdb8}
.nav-head small,.nav-head strong{display:block}.nav-head small{letter-spacing:.08em;text-transform:uppercase}
.nav-chapters,.nav-sections,.nav-subsections{list-style:none;padding:0;margin:.35rem 0}
.nav-chapters li{margin:.12rem 0}.nav-chapter-link{font-weight:700}
.nav-sections,.nav-subsections{margin-left:.5rem;padding-left:.3rem;border-left:1px solid var(--theme-accent);font-size:.84rem}
.nav-subsections{font-size:.78rem}
.nav-tag{margin-left:auto;border-radius:2rem;padding:.1rem .4rem;background:var(--theme-glow);color:var(--theme-ink);font-weight:700}
.atlas .page-panel>nav a[data-active="true"]{background:var(--theme-wash);box-shadow:inset 3px 0 0 var(--theme-accent)}
.atlas .page-panel>nav .nav-chapter-link[aria-current=page],.atlas .page-panel>nav .nav-chapter-link:is(:hover,:focus-visible){
  background:var(--theme-glow);color:var(--theme-ink);box-shadow:inset 0 0 0 2px var(--theme-accent)}
.cards,.strip{display:grid;gap:1rem;align-items:center;margin:2rem 0}
.hero{display:block;margin:1.6rem 0}
.atlas figure{margin:1rem 0;overflow:auto}.atlas .comic figure{margin:0}
.atlas .dossier figure.dossier-plate{margin:0}
.atlas figure.plate{margin:1.6rem 0}.atlas img{width:100%;height:auto;border-radius:1rem}
:where(.atlas) svg{max-width:100%;height:auto}
.cards{grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));align-items:stretch}
.card,.strip{padding:1.2rem;background:#fffdf9;border:1px solid #dbcdb8;
border-radius:1rem;box-shadow:0 4px 0 #18263310;font:1rem/1.5 system-ui,sans-serif}
.card strong{display:block;font-size:1.25rem;margin:.5rem 0}.card small{color:#933d20}
.strip{list-style:none;background:var(--theme-strip);color:white;grid-template-columns:repeat(3,minmax(0,1fr));align-items:stretch;counter-reset:tip}
.strip li{display:flex;margin:0}
.atlas .page-panel .strip a{display:grid;align-content:start;gap:.35rem;width:100%;box-sizing:border-box;padding:.85rem 1rem;border-radius:.75rem;border:1px solid #ffffff38;background:#ffffff12;color:white;text-decoration:none}
.atlas .page-panel .strip a:hover{background:#ffffff24;border-color:var(--theme-num)}
.atlas .page-panel .strip a:focus-visible{outline:3px solid var(--theme-num);outline-offset:2px}
.strip strong{display:block;font-size:1.05rem;line-height:1.3}
.strip strong:before{counter-increment:tip;content:counter(tip) " · ";color:var(--theme-num)}
.strip span{font-size:.92rem;line-height:1.45;color:#fffdf9eb}
[hidden],.hidden{display:none!important}
.atlas button{cursor:pointer}
@media(min-width:64rem){.page-panel{display:grid;grid-template-columns:17.5rem minmax(0,1fr);gap:2.5rem}
.page-panel>nav{position:sticky;top:6rem;max-height:calc(100vh - 7rem);overflow:auto;align-self:start;}
.cali-floating .page-panel>nav{max-height:calc(100vh - 17.5rem)}}
@media(max-width:42rem){.strip{grid-template-columns:1fr}.atlas>nav{font-size:.8rem}}
.atlas .chapter :where(p,li,td,blockquote,figcaption) a:not(.stage-jump,.strip a,.calculus-rail a,.pill),.dossier a:not(.pill){
  background-image:linear-gradient(var(--theme-glow,#ffe3b3),var(--theme-glow,#ffe3b3));background-repeat:no-repeat;
  background-position:0 100%;background-size:0% .38em;text-decoration-thickness:.1em;text-underline-offset:.2em;
  transition:background-size .24s cubic-bezier(.22,1,.36,1),color .18s ease,text-underline-offset .2s ease,text-decoration-color .18s ease}
.atlas .chapter :where(p,li,td,blockquote,figcaption) a:not(.stage-jump,.strip a,.calculus-rail a,.pill):is(:hover,:focus-visible),
.dossier a:not(.pill):is(:hover,:focus-visible){
  background-size:100% .38em;text-underline-offset:.28em;text-decoration-color:var(--theme-accent,#c85a32)}
.atlas .page-panel>nav a{border-radius:.45rem;padding:.32rem .55rem;
  transition:transform .22s cubic-bezier(.22,1,.36,1),background-color .18s ease,color .18s ease,box-shadow .22s ease}
.atlas .page-panel>nav a:is(:hover,:focus-visible){transform:translateX(4px);background:var(--theme-wash);
  box-shadow:inset 3px 0 0 var(--theme-accent);text-decoration:none}
.atlas>nav a[data-theme],.atlas .card[data-theme],.atlas-grid a,.calculus-rail a,.atlas .page-panel .strip a,
.prism .ray,.dossier .pill,.comic a.stage-jump{
  transition:transform .24s cubic-bezier(.22,1,.36,1),box-shadow .24s cubic-bezier(.22,1,.36,1),
  background-color .18s ease,border-color .18s ease,color .18s ease}
.atlas .card[data-theme]:is(:hover,:focus-visible){transform:translateY(-3px);background:var(--theme-glow);
  box-shadow:0 10px 20px -8px #18263330,inset 0 0 0 2px var(--theme-accent)}
:is(.atlas-grid a,.calculus-rail a):is(:hover,:focus-visible){
  transform:translateY(-3px);box-shadow:0 10px 20px -8px #18263329}
.atlas .page-panel .strip a:is(:hover,:focus-visible){
  transform:translateY(-3px);box-shadow:0 10px 20px -8px #00000045;border-color:var(--theme-num)}
.atlas>nav a[data-theme]:is(:hover,:focus-visible){transform:translateY(-2px);background:var(--theme-glow);
  box-shadow:0 6px 14px -6px #18263330,inset 0 0 0 2px var(--theme-accent)}
:is(.dossier .pill,.comic a.stage-jump):is(:hover,:focus-visible){
  transform:translateY(-2px);background:var(--theme-glow);box-shadow:0 5px 12px -5px #1826332b}
:is(.atlas .card[data-theme],.atlas-grid a,.calculus-rail a,.atlas .page-panel .strip a):active{
  transform:translateY(-1px)}
@media(prefers-reduced-motion: reduce){
  *,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}
  :is(a,.ray,.cali-dock,.cali svg):is(:hover,:focus-visible,:active),:is(a,.ray):is(:hover,:focus-visible) .prism-icon{transform:none!important}}
@media print{.atlas .page-panel[hidden],.atlas .page-panel{display:block!important;break-before:page}
.atlas .page-panel .strip{background:white;color:black;border-color:black}
.strip li{break-inside:avoid}
.atlas .page-panel .strip a,.atlas .page-panel .strip span,.atlas .page-panel .strip strong:before,.atlas .page-panel .calculus-rail a,.atlas .page-panel .comic a.stage-jump{color:black;background:white;border-color:black}
.atlas nav{display:none}.atlas table,.atlas figure,.atlas pre{overflow:visible}
.atlas .cali,.atlas.cali-floating .cali{position:static;pointer-events:auto;flex-direction:row;flex-wrap:wrap;
  max-width:none;margin:1rem 0;filter:none}
.atlas.cali-tucked .cali>div{display:block}
.atlas.cali-tucked .cali output{display:block}
.atlas .cali svg{filter:none}.atlas .cali button,.atlas .cali .cali-count{display:none}
.atlas .cali button.cali-dock{display:none}
.atlas .cali>div:before{display:none}
.atlas .art-scroll,.atlas [data-playground]{overflow:visible}
.atlas .art-scroll svg,.atlas [data-playground] svg{min-width:0}
.atlas :is(a,.ray,.prism-icon,.cali svg){background-image:none!important;box-shadow:none!important;transform:none!important;
  animation:none!important;transition:none!important}}"""


ROUTER = """(() => {
  const panels = [...document.querySelectorAll(".page-panel")];
  function navigate() {
    let target;
    try { target = document.getElementById(decodeURIComponent(location.hash.slice(1))); }
    catch { target = null; }
    const current = target?.closest(".page-panel") || panels[0];
    if (!target?.closest(".page-panel")) target = current;
    for (const panel of panels) panel.hidden = panel !== current;
    for (const link of document.querySelectorAll("[data-nav]")) {
      if (link.dataset.nav === current.dataset.page) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
    if (!target.hasAttribute("tabindex")) target.tabIndex = -1;
    if (Boolean(location.hash) || panels.length > 1) {
      target.focus({preventScroll:true});
      target.scrollIntoView({block:"start"});
    }
  }
  if (location.hash) window.addEventListener("load", navigate, {once:true});
  navigate();
  window.addEventListener("hashchange", navigate);
  document.addEventListener("click", event => {
    const link = event.target.closest("a");
    if (link && location.hash && link.href === location.href) {
      event.preventDefault();
      navigate();
    }
  });
})();"""

if __name__ == "__main__":
    sys.exit(main())
