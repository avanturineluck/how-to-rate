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

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "docs/how-to-rate.md"
SYMBOLS = dict(zip(
    "iff preceq sum le leq ge geq ne neq times cdot pm in subseteq to infty forall exists "
    "alpha beta gamma delta epsilon theta lambda mu pi rho sigma phi omega "
    "Gamma Delta Theta Lambda Pi Sigma Phi Omega".split(),
    "⇔≼∑≤≤≥≥≠≠×·±∈⊆→∞∀∃αβγδεθλμπρσφωΓΔΘΛΠΣΦΩ",
    strict=True,
))


def repo_metrics(repo_root: Path) -> dict[str, int]:
    tests = list((repo_root / "tests").glob("*.py"))
    sources = [repo_root / "how_to_rate.py", *(repo_root / "scripts").glob("*.py"), *tests]
    lean = repo_root / "lean"
    library = lean / "HowToRate"
    proofs = [lean / "HowToRate.lean"]
    if library.is_dir() and not library.is_symlink():
        proofs.extend(nested_lean(library))
    return {
        "python_files": sum(p.is_file() for p in sources),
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


def blocks(markdown: str) -> Iterator[tuple[int, str, str]]:
    lines = markdown.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        start = i + 1
        i += 1
        if not line.strip():
            continue
        if fence := FENCE.match(line):
            marker = fence[1]
            close = re.compile(r" {0,3}" + marker[0] + "{%d,}" % len(marker) + r"\s*")
            while i < len(lines) and not close.fullmatch(lines[i]):
                i += 1
            if i == len(lines):
                raise ValueError(f"line {start}: unclosed fence")
            yield start, "pre", "\n".join(lines[start:i])
            i += 1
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
            while i < len(lines) and lines[i].strip() and not any(p.match(lines[i]) for p in (FENCE, TITLE, ITEM)):
                if lines[i].strip().startswith("|"):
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


STYLE = """body{max-width:76ch;margin:auto;padding:2rem;font:1.13rem/1.6 Georgia,serif;color:#192838;background:#fffcf6}
h1,h2,h3,nav,aside{font-family:system-ui,sans-serif;line-height:1.3}
h1{font-size:clamp(2rem,6vw,3.8rem)}h2{margin-top:3rem;border-top:2px solid;padding-top:1rem}
a{color:#075e69}a:focus-visible,:target{outline:3px solid #b54b13;outline-offset:3px}
nav a{display:block;padding:.25rem}table,pre,math[display=block]{display:block;overflow:auto}
table{border-collapse:collapse;font-size:.95em}th,td{padding:.5rem;text-align:left;border-bottom:1px solid #aaa}
th,pre,aside{background:#e5efeb}pre,aside{padding:1rem}code{overflow-wrap:anywhere}"""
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


def page(markdown: str, metrics: dict[str, int] | None) -> str:
    titles, body = document(markdown)
    title = escape(titles[0][1]) if titles else "Document"
    nav = "".join(f'<a href="#{quote(key)}">{escape(name)}</a>' for level, name, key in titles if level <= 2)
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
<body>{banner}<nav aria-label="Contents">{nav}</nav><main>{body}</main>
<script>{SCRIPT}</script></body></html>
"""


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", "--out-dir", required=True, type=Path)
    parser.add_argument("--input-md", type=Path, default=BOOK)
    args = parser.parse_args(argv)
    try:
        source = Path(args.input_md).resolve()
        output = Path(args.output_dir)
        metrics = repo_metrics(ROOT) if source == BOOK.resolve() else None
        html = page(source.read_text(encoding="utf-8"), metrics)
        output.mkdir(parents=True, exist_ok=True)
        (output / "index.html").write_bytes(html.encode())
    except (OSError, ValueError, RuntimeError) as error:
        print(f"{args.input_md}: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
