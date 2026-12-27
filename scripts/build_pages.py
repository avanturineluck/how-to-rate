# SPDX-License-Identifier: MIT-0
"""Offline Markdown subset. Math commands are SYMBOLS plus frac, sqrt and text."""

import argparse
import base64
import hashlib
import re
import sys
import unicodedata
from collections.abc import Callable, Iterator, Sequence
from html import escape
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import quote, unquote, urlsplit

ROOT = Path(__file__).parents[1]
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
         before: dict[int, str] | None = None, after: dict[int, str] | None = None) -> str:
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
                body.append(f"<p>{inline(value, route=route)}</p>")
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


PROMPTS = ("choose a goal / set limits / inspect trade-offs", "name the claim / trace the artifact / check delivery",
           "identify the change / hold controls / measure", "find the collapse / restore cells / compare",
           "guard / rank / attribute", "pin inputs / check premises / replay")


def publication(markdown: str, bundle: bool) -> dict[str, bytes]:
    if TYPE_CHECKING:
        import visual_atlas
    else:
        if __package__:
            from scripts import visual_atlas
        else:
            import visual_atlas

    specs = visual_atlas.PAGES
    home, vision, concepts, pitfalls, calculus, cases = specs
    source = list(blocks(markdown))
    titles = plan(source)
    groups: dict[str, list[Block]] = {p.slug: [] for p in specs}
    sitemap_anchors: dict[str, tuple[Heading, ...]] = {}
    counts = [0] * 5
    part = dossiers = 0
    owner = home
    before: dict[int, str] = {}
    after: dict[int, str] = {}
    diagrams = {
        1: (visual_atlas.vision_visuals, "pipeline compass".split()),
        2: (visual_atlas.concept_diagram, "dag midstate prefix corridor pir memory".split()),
        3: (visual_atlas.pitfall_diagram, "meters blind-spot fan loupe".split()),
        4: (visual_atlas.calculus_diagram, "bridge guards ratio waterfall yukon".split()),
    }
    for block in source:
        number, tag, value = block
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
            else:
                draw, keys = diagrams[part]
                key = keys[ordinal - 1]
                after[number] = visual_atlas.playground_html(key) if key in ("loupe", "waterfall") else draw(key)
        elif tag == "h4":
            dossiers += 1
            before[number] = visual_atlas.case_dossier_card(titles[number][1])
        elif owner == pitfalls and value.startswith("A hard ceiling"):
            before[number] = visual_atlas.pitfall_diagram("cliff")
        if number in titles:
            before[number] = before.get(number, "") + visual_atlas.section_beacon(titles[number][2], part, owner.slug)
        groups[owner.slug].append(block)
    if counts != [0, 2, 6, 4, 10] or dossiers != 7 or sum(map(len, groups.values())) != len(source):
        raise ValueError("unexpected book structure")

    files: dict[str, bytes] = {}
    plates: dict[str, str] = {}
    for spec in specs:
        extra: list[Heading] = []
        if spec != home:
            extra.append((1, spec.title, "title-" + spec.slug))
        if spec == cases:
            extra.append((2, "Cases and proofs", "cases-overview"))
        sitemap_anchors[spec.slug] = (*extra, *(titles[n] for n, _, _ in groups[spec.slug] if n in titles))
        if spec.plate:
            src = "assets/" + spec.plate
            data = (ROOT / "docs" / src).read_bytes()
            if bundle:
                src = "data:image/webp;base64," + base64.b64encode(data).decode()
            else:
                files[src] = data
            plates[spec.slug] = src
    owners = {key: slug for slug, rows in sitemap_anchors.items() for _, _, key in rows}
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

    def card(index: int, route: Route, label: str) -> str:
        chapter = specs[index]
        return (f'<a class="card" href="{escape(route(chapter.slug))}"><small>{label}</small>'
                f'<strong>{escape(chapter.title)}</strong>{PROMPTS[index]}</a>')

    def panel(index: int) -> str:
        chapter = specs[index]
        slug = chapter.slug
        route = resolver(slug)
        rows = sitemap_anchors[slug]
        rail = "".join(f'<a class="level-{level}" href="{route("#" + key)}">{escape(name)}</a>'
                       for level, name, key in rows if level <= 3 or chapter == cases)
        hero = visual_atlas.cali_mascot(chapter.pose, chapter.tips)
        if slug in plates:
            hero += f'<div class="hero">{visual_atlas.hero_plate(slug, plates[slug])}</div>'
        strip = "".join(f"<li>{prompt}</li>" for prompt in PROMPTS[index].split(" / "))
        hero += f'<ol class="strip" aria-label="TL;DR">{strip}</ol>'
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
        body = emit(groups[slug], titles, route, before, after)
        if chapter == home:
            links = {p.slug: route(p.slug) for p in specs[1:]}
            links.update({key: route("#" + key) for level, _, key in sitemap_anchors[concepts.slug] if level == 3})
            body += visual_atlas.home_atlas_html(links) + visual_atlas.playground_html("budget")
            body += visual_atlas.pitfall_diagram("comic")
            body += '<div class="cards">' + "".join(card(i, route, "✦") for i in range(1, 6)) + "</div>"
        adjacent = "".join(card(i, route, label) for i, label in ((index - 1, "← Previous"), (index + 1, "Next →"))
                           if 0 <= i < len(specs))
        return (f'<section class="page-panel" id="page-{slug}" data-page="{slug}" tabindex="-1">'
                f'<nav aria-label="Contents">{rail}</nav><div class="chapter">{intro}{body}'
                f'<div class="cards">{adjacent}</div></div></section>')

    style = "\n".join((STYLE, visual_atlas.VISUAL_STYLE, SITE_STYLE))
    script = "\n;\n".join((ROUTER, visual_atlas.VISUAL_SCRIPT, PLAY)) + "\n;"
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
            links_for_nav.append(f'<a data-nav="{p.slug}" href="{route(p.slug)}"{current}>{escape(p.nav_label)}</a>')
        nav = "".join(links_for_nav)
        scout = visual_atlas.agent_scout_atlas("standalone" if bundle else spec.slug, sitemap_anchors)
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
.atlas .page-panel:focus{outline:none}.atlas>nav a{transition:background .16s,color .16s}
.atlas .chapter>h1{font-size:clamp(2rem,4.4vw,3.8rem);margin-bottom:1rem}
.atlas .subtitle{display:inline-block;font:600 1.15rem/1.4 system-ui,sans-serif}
.atlas .page-panel>nav a{text-decoration:none}.atlas .page-panel>nav a:hover{text-decoration:underline}
.atlas a{color:#0f5c6e;text-underline-offset:.2em}
.atlas>nav{display:flex;flex-wrap:wrap;justify-content:center;position:sticky;top:0;z-index:10;
background:#fbf8f1;border-bottom:2px solid #d9822b;padding:.6rem 0;gap:.25rem}
.atlas>nav a,button{padding:.55rem .85rem;font-weight:650;border-radius:2rem;text-decoration:none}
.atlas>nav a:not([aria-current=page]):hover,.card:hover{background:#ffead6}
.atlas [aria-current=page],.atlas button[aria-pressed=true]{background:#0f5c6e;color:white}
.atlas :focus-visible{outline:3px solid #c85a32;outline-offset:3px}
html:has(body.cali-floating){scroll-padding-bottom:12rem}
.atlas [id]{scroll-margin-top:8rem;scroll-margin-bottom:12rem}.chapter{min-width:0;max-width:78rem;margin:auto}
.chapter>:is(p,ul,ol:not(.strip),blockquote){max-width:68ch}
.atlas h1{letter-spacing:-.04em;line-height:1.08;text-wrap:balance}
.atlas h2{border-color:#d9822b}.atlas h3,.subtitle{color:#0f5c6e}
.page-panel>nav{position:static;font-size:.9rem;margin:1rem auto;border-left:3px solid #c85a32;padding-left:.8rem}
.level-3,.level-4{margin-left:1rem}.level-4{font-size:.85em}
.cards,.strip{display:grid;gap:1rem;align-items:center;margin:2rem 0}
.hero{display:block;margin:1.6rem 0}
.atlas figure{margin:1rem 0;overflow:auto}.atlas img{width:100%;height:auto;border-radius:1rem}
:where(.atlas) svg{max-width:100%;height:auto}
.cards{grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));align-items:stretch}
.card,.strip,.atlas [data-playground]{padding:1.2rem;background:#fffdf9;border:1px solid #dbcdb8;
border-radius:1rem;box-shadow:0 4px 0 #18263310;font:1rem/1.5 system-ui,sans-serif}
.card strong{display:block;font-size:1.25rem;margin:.5rem 0}.card small{color:#933d20}
.strip{list-style:none;background:#182633;color:white;grid-template-columns:repeat(3,1fr);counter-reset:tip}
.strip li:before{counter-increment:tip;content:counter(tip) "  ";color:#ffc27a;font-weight:bold}
[hidden],.hidden{display:none!important}.rejected circle{fill:none;stroke:#c85a32}
.dominated{text-decoration:line-through}.future{opacity:.35}.highlight{stroke:#c85a32;stroke-width:4}
[data-bar]{transition:y .3s,height .3s}.atlas button{cursor:pointer}
@media(min-width:64rem){.page-panel{display:grid;grid-template-columns:15rem minmax(0,1fr);gap:2.5rem}
.page-panel>nav{position:sticky;top:6rem;max-height:calc(100vh - 7rem)}}
@media(max-width:42rem){.strip{grid-template-columns:1fr}.atlas>nav{font-size:.8rem}}
@media(prefers-reduced-motion: reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
@media print{.atlas .page-panel[hidden],.atlas .page-panel{display:block!important;break-before:page}
.atlas nav{display:none}.atlas table,.atlas figure,.atlas pre{overflow:visible}
.atlas .cali,.atlas.cali-floating .cali{position:static;pointer-events:auto;flex-direction:row;flex-wrap:wrap;
  max-width:none;margin:1rem 0;filter:none}
.atlas .cali svg{filter:none}.atlas .cali button{display:none}
.atlas .art-scroll,.atlas [data-playground]{overflow:visible}
.atlas .art-scroll svg,.atlas [data-playground] svg{min-width:0}}"""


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

PLAY = """(() => {
  function fraction([n,d]) {
    let a = n, b = d;
    while (b) [a,b] = [b,a%b];
    return d === a ? String(n/a) : n/a + "/" + d/a;
  }
  function roundEven(n, spacing) {
    const q = n / spacing, twice = 2n * (n % spacing);
    return (q + (twice > spacing || (twice === spacing && q % 2n) ? 1n : 0n)) * spacing;
  }
  const presets = {
    quality: [[6,6,3], [["Copy",1,1,30],["Service",6,5,3],["Spare",5,6,2]]],
    balanced: [[6,6], [["Fast",2,9],["Balanced",6,6],["Small",9,2]]],
    width: [[10,4], [["Wide",3,8],["Narrow",8,4],["Slow",10,4]]]
  };
  function initialize(root) {
    const one = selector => root.querySelector(selector);
    const all = selector => [...root.querySelectorAll(selector)];
    const result = one("[data-result]");
    function press(key,value) {
      for (const button of all("[data-"+key+"]"))
        button.setAttribute("aria-pressed", String(button.dataset[key] === String(value)));
    }
    let preset = "quality", issue = "148", view = "summary", reverse = false;
    function budget(change) {
      if (change.preset) preset = change.preset;
      press("preset",preset);
      const [limits,rows] = presets[preset];
      const axes = ["w","s","gamma"].slice(0,limits.length);
      one("[data-gamma-row]").hidden = limits.length === 2;
      const target = axes.map((axis,i) => {
        const input = one("[data-axis="+axis+"]");
        if (change.preset) input.value = limits[i];
        one("[data-value="+axis+"]").textContent = input.value;
        return BigInt(input.value);
      });
      const box = one("[data-box]");
      box.setAttribute("x",40);
      box.setAttribute("y",280n-20n*target[1]);
      box.setAttribute("width",20n*target[0]);
      box.setAttribute("height",20n*target[1]);
      const feasible = [];
      rows.forEach(([name,...coords],i) => {
        const v = coords.map(BigInt);
        const failed = axes.filter((axis,j) => v[j] > target[j]);
        const ratio = v.map((x,j) => [x,target[j]]).reduce(([a,b],[c,d]) => a*d >= c*b ? [a,b] : [c,d]);
        const row = one('[data-row="'+i+'"]');
        const point = one('[data-point="'+i+'"]');
        point.setAttribute("transform","translate("+(40+20*coords[0])+" "+(280-20*coords[1])+")");
        point.toggleAttribute("hidden",failed.includes("gamma"));
        point.classList.toggle("hidden",failed.includes("gamma"));
        point.classList.toggle("rejected",Boolean(failed.length));
        point.querySelector("text").textContent = name + (v.length === 3 ? " γ="+v[2] : "");
        row.classList.remove("dominated");
        row.querySelector("[data-name]").textContent = name;
        row.querySelector("[data-vector]").textContent = "("+v.join(",")+")";
        row.querySelector("[data-ratio]").textContent = fraction(ratio);
        const status = row.querySelector("[data-status]");
        status.textContent = failed.length ? "REJECT "+failed.join(", ") : "FIT";
        if (!failed.length) feasible.push({name,v,row,status});
      });
      const pairs = [], dominated = new Set();
      const weak = (a,b) => a.v.every((x,i) => x <= b.v[i]);
      for (const [i,a] of feasible.entries()) {
        for (const b of feasible.slice(i+1)) {
          if (weak(a,b) === weak(b,a)) {
            pairs.push(a.name+(weak(a,b) ? " EQUIVALENT " : " INCOMPARABLE ")+b.name);
          } else {
            const [winner,loser] = weak(a,b) ? [a,b] : [b,a];
            pairs.push(winner.name+" DOMINATES "+loser.name);
            dominated.add(loser);
            loser.row.classList.add("dominated");
            loser.status.textContent = "FIT · dominated";
          }
        }
      }
      const frontier = feasible.filter(p => !dominated.has(p)).map(p => p.name);
      result.textContent = (pairs.join(". ") || "No feasible pairs")+". Frontier: "+(frontier.join(", ") || "empty");
    }

    function loupe(change) {
      issue = change.issue || issue;
      view = change.view || view;
      press("issue",issue);
      press("view",view);
      const exact = view === "exact";
      let values, readings, message;
      if (issue === "148") {
        const D = 10n**18n;
        const inputs = [262144n*D+2n,262144n*D+1n];

        const summary = "262144.00000000006";
        const [whole,decimals] = summary.split(".");
        const reported = BigInt(whole)*D + BigInt(decimals.padEnd(18,"0"));
        values = exact ? inputs : [reported,reported];
        const direct = inputs.map(n => roundEven(n*(2n**34n),D)/(D*(2n**34n)));
        readings = inputs.map((n,i) => exact
          ? (i ? "B S=2888 γ=" : "A S=2880 γ=")+"262144+"+(n-262144n*D)+"/10^18"
          : (i ? "B" : "A")+" W=16 S="+(i ? 2888 : 2880)+" γ="+summary);
        message = (exact ? "Exact A − B = 1/1000000000000000000. A saves eight bits. INCOMPARABLE."
                         : "Reported summaries: gap 0. A appears to DOMINATE B.") +
          " Direct nearest binary64 from exact inputs: "+direct.join(" and ")+" (spacing 2^-34).";
      } else if (issue === "3741") {
        const inputs = [BigInt("56392931679990097728"),BigInt("56392931679990100000")];
        const rounded = inputs.map(n => roundEven(n,8192n));
        values = exact ? inputs : rounded;
        readings = values.map((n,i) => (i ? "scores[0]" : "cyclesExact")+" = "+n);
        message = "Exact gap "+(inputs[1]-inputs[0])+". Remainders "+inputs.map(n => n%8192n).join(", ")+
          ". Nearest binary64 at spacing 8192: "+rounded.join(" and ")+", adjacent. Second exceeds first by "+
          (values[1]-values[0])+" in this view.";
      } else {
        return;
      }
      const [a,b] = values, low = a < b ? a : b, span = (a < b ? b : a)-low;
      ["a","b"].forEach((key,i) => {
        const tick = one("[data-tick="+key+"]");
        const x = 60n+(span ? 240n*(values[i]-low)/span : 0n);
        if (tick.localName === "g") tick.setAttribute("transform","translate("+x+" 0)");
        else for (const attr of ["x1","x2"]) tick.setAttribute(attr,x);
        one("[data-reading="+key+"]").textContent = readings[i];
      });
      result.textContent = "Magnified residual axis · "+message;
    }

    function waterfall(change) {
      const slider = one("[data-stage]");
      if (change.step !== undefined) slider.value = change.step;
      if (change.order !== undefined) reverse = !reverse;
      const stage = +slider.value;
      press("step",stage);
      one("[data-order]").setAttribute("aria-pressed",String(reverse));
      const names = ["Baseline","Model","Structure","Target tuning","Realization"];
      const states = [[10,20],[9,19],[7,15],[6,15],[5,13]];
      states.forEach((state,i) => ["target","companion"].forEach((lane,j) => {
        const key = i+"-"+lane;
        const bar = one('[data-bar="'+key+'"]'), label = one('[data-label="'+key+'"]');
        const v = state[j], previous = i ? states[i-1][j] : 0;
        const top = 230-10*Math.max(previous,v);
        bar.setAttribute("y",top);
        bar.setAttribute("height",Math.abs(previous-v)*10 || 2);
        label.setAttribute("y",top-5);
        label.textContent = v;
        for (const el of [bar,label]) el.classList.toggle("future",i>stage);
      }));
      one("[data-control]").classList.toggle("highlight",stage>=3);
      one("[data-control]").classList.toggle("future",stage<3);
      const saving = from => "("+states[from].map((x,i) => x-states[stage][i]).join(",")+")";
      result.textContent = names[stage]+" · saved "+saving(Math.max(0,stage-1))+" · cumulative "+saving(0)+
        (stage>=3 ? " · 15 == 15 · off_target_zero" : "");
      one("[data-ledger]").textContent = (reverse ? "10×2 → 10×1 → 5×1 · price saves 10, count saves 5"
                                                : "10×2 → 5×2 → 5×1 · count saves 10, price saves 5")+" · total 15";
    }

    const update = {budget,loupe,waterfall}[root.dataset.playground];
    update({});
    root.addEventListener("click", event => {
      const button = event.target.closest("button");
      if (button && button.closest("[data-playground]") === root) update(button.dataset);
    });
    for (const type of ["input","change"]) root.addEventListener(type,event => {
      if (event.target.matches("input") && event.target.closest("[data-playground]") === root) update({});
    });
  }
  document.querySelectorAll("[data-playground]").forEach(initialize);
})();"""


if __name__ == "__main__":
    sys.exit(main())
