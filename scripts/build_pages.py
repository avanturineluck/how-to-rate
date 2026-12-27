# SPDX-License-Identifier: MIT-0
"""Offline Markdown subset. Math commands are SYMBOLS plus frac, sqrt and text."""

import argparse
import base64
import hashlib
import re
import sys
import unicodedata
from collections.abc import Iterator, Sequence
from html import escape
from pathlib import Path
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


def inline(value: str, plain: bool = False) -> str:
    parts: list[str] = []
    end = 0
    for match in INLINE.finditer(value):
        prefix = value[end:match.start()]
        parts.append(prefix if plain else escape(prefix))
        end = match.end()
        if match[1]:
            parts.append(match[2] if plain else f"<code>{escape(match[2])}</code>")
        elif match[3]:
            url = safe_url(match[4])
            label = inline(match[3], plain)
            parts.append(label if plain else f'<a href="{escape(url)}">{label}</a>')
        elif match[5]:
            source = match[6].strip()
            math = Formula(source).emit(source, match[5] == "$$")
            parts.append(source if plain else math)
        elif match[7]:
            tag = "strong" if match[7] == "**" else "em"
            inner = inline(match[8], plain)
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


def table(value: str) -> str:
    rows: list[str] = []
    width = 0
    for line in value.splitlines():
        cells = line.strip().strip("|").split("|")
        if rows and len(cells) != width:
            raise ValueError("uneven table")
        width = len(cells)
        tag = "td" if rows else 'th scope="col"'
        content = "".join(f"<{tag}>{inline(cell.strip())}</{tag.split()[0]}>" for cell in cells)
        rows.append(f"<tr>{content}</tr>")
    return "<table><thead>" + rows[0] + "</thead><tbody>" + "".join(rows[1:]) + "</tbody></table>"


Heading = tuple[int, str, str]


def document(markdown: str) -> tuple[list[Heading], str]:
    titles: list[Heading] = []
    used: set[str] = set()
    body: list[str] = []
    active = ""
    for number, tag, value in blocks(markdown):
        if active and active != tag:
            body.append(f"</{active}>")
            active = ""
        try:
            if tag.startswith("h"):
                title = inline(value, True)
                folded = unicodedata.normalize("NFC", title).casefold()
                stem = re.sub(r"[\W_]+", "-", folded).strip("-") or "section"
                anchor = stem
                suffix = 2
                while anchor in used:
                    anchor = f"{stem}-{suffix}"
                    suffix += 1
                used.add(anchor)
                titles.append((int(tag[1]), title, anchor))
                body.append(f'<{tag} id="{anchor}" tabindex="-1">{inline(value)}</{tag}>')
            elif tag in {"ul", "ol"}:
                if not active:
                    active = tag
                    body.append(f"<{tag}>")
                body.append(f"<li>{inline(value)}</li>")
            elif tag == "quote":
                paragraphs = "".join(f"<p>{inline(row)}</p>" for row in value.splitlines())
                body.append(f"<blockquote>{paragraphs}</blockquote>")
            elif tag == "pre":
                body.append(f"<pre><code>{escape(value)}</code></pre>")
            elif tag == "table":
                body.append(table(value))
            else:
                body.append(f"<p>{inline(value)}</p>")
        except ValueError as error:
            raise ValueError(f"line {number}: {error}") from error
    if active:
        body.append(f"</{active}>")
    return titles, "\n".join(body)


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
    policy = ("default-src 'none'; base-uri 'none'; form-action 'none'; object-src 'none'; "
              f"style-src '{digest(STYLE)}'; script-src '{digest(SCRIPT)}'")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{policy}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{STYLE}</style></head>
<body><nav aria-label="Contents">{nav}</nav><main>{body}</main>{banner}
<script>{SCRIPT}</script></body></html>
"""


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", "--out-dir", required=True, type=Path)
    parser.add_argument("--input-md", type=Path)
    args = parser.parse_args(argv)
    try:
        source = BOOK if args.input_md is None else Path(args.input_md)
        output = Path(args.output_dir)
        metrics = repo_metrics(ROOT) if args.input_md is None else None
        html = page(source.read_text(encoding="utf-8"), metrics)
        output.mkdir(parents=True, exist_ok=True)
        (output / "index.html").write_bytes(html.encode())
    except (OSError, ValueError, RuntimeError) as error:
        print(f"{source}: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
