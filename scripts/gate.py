# SPDX-License-Identifier: MIT-0
"""Offline verification with shared cgroup and cumulative child accounting."""

from urllib.parse import unquote, urlsplit
import base64
import hashlib
import importlib
from html.parser import HTMLParser
import json
import os
import re
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PY = sys.executable
ROOT = Path(__file__).resolve().parents[1]
MODULES = ("Dominance", "Quantization", "Attribution")
THEOREMS = set("""
weak_refl weak_trans same_refl same_symm same_trans strict_irrefl strict_trans
guard_refl guard_trans guard_mismatch append_iff rat_refl rat_scale mono_pair
collision_tie tradeoff false_strict reflect_lt delta_self delta_reverse delta_chain
telescope_four shift_invariant off_target_zero
box_mono corner_uneliminated panel_extension_splits chebyshev_fit_iff
""".split())
Record = dict[str, Any]


def check(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def unescape(path: str) -> Path:
    return Path(re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), path))


def resolve_group(proc: Path = Path("/proc/self")) -> Path | None:
    membership = next((line[3:] for line in (proc / "cgroup").read_text().splitlines()
                       if line.startswith("0::")), "")
    group = Path(membership)
    if not group.is_absolute() or ".." in group.parts:
        return None
    candidates: list[Path] = []
    for line in (proc / "mountinfo").read_text().splitlines():
        parts = line.split()
        try:
            separator = parts.index("-")
        except ValueError:
            continue
        if separator < 6 or len(parts) < separator + 4 or parts[separator + 1] != "cgroup2":
            continue
        root, mount = unescape(parts[3]), unescape(parts[4])
        if group.is_relative_to(root):
            candidates.append(mount / group.relative_to(root))
        candidates.append(mount / group.relative_to("/"))
    return next((p for p in candidates if p.is_dir()), None)


def sample(group: Path | None, reasons: list[str], phase: str) -> Record:
    result: Record = {}

    def read(file: str) -> str:
        if group is None:
            return ""
        try:
            return (group / file).read_text().strip()
        except (OSError, UnicodeError) as error:
            reasons.append(f"{phase} {file}: {error}")
            return ""

    def number(key: str, raw: str, average: bool = False) -> int | float | None:
        if re.fullmatch(r"[0-9]+", raw):
            return int(raw)
        if average and re.fullmatch(r"[0-9]+\.[0-9]+", raw):
            return float(raw)
        reasons.append(f"{phase} {key} missing or invalid")
        return None

    # The kernel exposes the high-water mark as memory.peak.
    for file in ("memory.current", "memory.peak", "memory.max"):
        raw = read(file)
        if file == "memory.max":
            result[file] = raw if raw == "max" else number(file, raw)
        else:
            result[file] = number(file, raw)
    for file, keys in (("cpu.stat", "usage_usec user_usec system_usec nr_throttled throttled_usec"),
                       ("memory.events", "oom_kill")):
        fields = dict(re.findall(r"^(\w+)\s+(\d+)$", read(file), re.M))
        for key in keys.split():
            result[key] = number(key, fields.get(key, ""))
    for resource_name in ("cpu", "memory", "io"):
        file = resource_name + ".pressure"
        lines = read(file).splitlines()
        for kind in ("some", "full"):
            line = next((s for s in lines if s.startswith(kind + " ")), "")
            values = dict(re.findall(r"(\w+)=(\S+)", line))
            for metric in ("avg10", "avg60", "avg300", "total"):
                key = f"{file}.{kind}.{metric}"
                result[key] = number(key, values.get(metric, ""), metric != "total")
    return result


def deltas(start: Record, end: Record, reasons: list[str]) -> Record:
    result: Record = {}
    for key, before in start.items():
        if key == "memory.max":
            continue
        after = end.get(key)
        if before is None or after is None:
            result[key] = None
            reasons.append(f"{key} delta unavailable")
        elif after < before and key != "memory.current" and ".avg" not in key:
            reasons.append(f"{key} reset")
            result[key] = None
        else:
            result[key] = after - before
    return result


@contextmanager
def measure(step: str) -> Iterator[Record]:
    start = time.monotonic_ns()
    record: Record = {"step": step, "started_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                      "status": "pass", "exit_code": 0}
    reasons: list[str] = []
    try:
        group = resolve_group()
    except (OSError, ValueError, IndexError) as error:
        reasons.append(str(error))
        group = None
    if group is None:
        reasons.append("unified cgroup unavailable")
    before = sample(group, reasons, "start")
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    try:
        yield record
    except Exception as error:
        record.update(status="fail", exit_code=getattr(error, "returncode", 1))
        print(f"{step}: {error}", file=sys.stderr)
        raise
    finally:
        final = resource.getrusage(resource.RUSAGE_CHILDREN)
        after = sample(group, reasons, "end")
        delta = deltas(before, after, reasons)
        user = final.ru_utime - usage.ru_utime
        system = final.ru_stime - usage.ru_stime
        record.update(wall_ns=time.monotonic_ns() - start, user_s=user, system_s=system,
                      maxrss_kib=final.ru_maxrss, maxrss_kib_cumulative=final.ru_maxrss,
                      cgroup_scope=f"shared-node-cgroup:{group}" if group else None,
                      start=before, end=after, deltas=delta, unavailable=reasons,
                      memory_current_before_bytes=before["memory.current"],
                      memory_current_after_bytes=after["memory.current"],
                      memory_peak_bytes=after["memory.peak"], memory_max_bytes=after["memory.max"],
                      oom_kill_delta=delta["oom_kill"])
        print(json.dumps(record, sort_keys=True), flush=True)


def run(step: str, *args: str, cwd: Path = ROOT) -> str:
    with measure(step) as record:
        env = os.environ.copy()
        env.pop("PYTHONPATH", None)
        env["PIP_NO_INDEX"] = "1"
        child = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True)
        record["exit_code"] = child.returncode
        print(child.stdout, child.stderr, sep="", end="", file=sys.stderr)
        child.check_returncode()
        if step in ("version", "build", "axioms"):
            check("warning:" not in child.stderr.lower(), "Lean warning")
        if step in ("discover", "build", "axioms"):
            return child.stdout + child.stderr
        return child.stdout


def reports(output: str) -> None:
    pattern = re.compile(r"'HowToRate\.(\w+)' (?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])")
    seen: set[str] = set()
    for match in pattern.finditer(output):
        name, dependencies = match.groups()
        check(name in THEOREMS and name not in seen, f"unexpected report {name}")
        seen.add(name)
        if dependencies and dependencies.strip():
            check(all(d.strip() in {"propext", "Classical.choice", "Quot.sound"}
                      for d in dependencies.split(",")), f"unexpected axioms for {name}")
    check(seen == THEOREMS and not pattern.sub("", output).strip(), "incomplete or unparsed axiom output")


def proofs() -> None:
    lean = ROOT / "lean"
    files = [lean / "HowToRate.lean", *(lean / "HowToRate").rglob("*.lean")]
    allowed = {"Init", "HowToRate", *("HowToRate." + m for m in MODULES)}
    for path in files:
        source = re.sub(r"/-.*?-/|--[^\n]*", "", path.read_text(), flags=re.S)
        check(not re.search(r"\b(sorry|admit|axiom|native_decide|sorryAx|unsafe)\b", source),
              f"forbidden proof construct in {path}")
        for imports in re.findall(r"^\s*(?:public\s+)?import\s+([^\n]+)", source, re.M):
            check(set(imports.split()) <= allowed, f"unexpected import in {path}")
    output = run("version", "lean", "--version", cwd=lean)
    check(re.search(r"\b4\.33\.1\b", output) is not None, "wrong Lean version")
    build = run("build", "lake", "build", "HowToRate", cwd=lean)
    check("warning:" not in build.lower(), "Lean build warning")
    reports(run("axioms", "lake", "env", "lean", "HowToRate.lean", cwd=lean))

def wheel(tmp: Path, expected: dict[str, str]) -> None:
    source, wheels, venv, outside = (tmp / name for name in ("source", "wheels", "venv", "outside"))
    for directory in (source, wheels, outside):
        directory.mkdir()
    for file in ("pyproject.toml", "how_to_rate.py"):
        shutil.copyfile(ROOT / file, source / file)
    run("wheel", PY, "-m", "pip", "wheel", "--no-index", "--no-deps", "--no-build-isolation",
        "-w", str(wheels), str(source), cwd=outside)
    artifacts = list(wheels.glob("*.whl"))
    check(len(artifacts) == 1, "expected one wheel")
    run("venv", PY, "-m", "venv", str(venv), cwd=outside)
    interpreter = str(venv / "bin/python")
    installer = ([interpreter, "-m", "pip"] if (venv / "bin/pip").is_file()
                 else [PY, "-m", "pip", "--python", interpreter])
    run("install", *installer, "install", "--no-index", "--no-deps", str(artifacts[0]), cwd=outside)
    location = run("location", interpreter, "-I", "-c", "import how_to_rate; print(how_to_rate.__file__)",
                   cwd=outside)
    check("site-packages" in location and Path(location.strip()).resolve().is_relative_to(venv.resolve()),
          "module outside installed environment")
    for command, prefix in (("self-check", [interpreter, "-I", "-m", "how_to_rate"]),
                            ("cases", [str(venv / "bin/how-to-rate")]),
                            ("concepts", [str(venv / "bin/how-to-rate")])):
        actual = run("installed_" + command, *prefix, command, cwd=outside)
        check(json.loads(actual) == json.loads(expected[command]), "installed output differs")


PLATES: dict[str, tuple[str, ...]] = {
    "index.html": (
        "cali-prism-hero.webp",
        "box-story-1-product-drive.webp",
        "box-story-2-six-by-six-crate.webp",
        "box-story-3-tall-and-wide-jam.webp",
        "box-story-4-balanced-fits.webp",
        "three-worlds-observatory.webp",
    ),
    "vision.html": (
        "vision-sea-stations.webp",
        "pipeline-at-sea.webp",
        "four-goals-harbor.webp",
    ),
    "concepts.html": ("six-concept-ateliers.webp", "nautilus-scaling-jetty.webp"),
    "pitfalls.html": ("micro-golf-cliff.webp", "loupe-rounding-bench.webp"),
    "calculus.html": (
        "calculus-nautilus-chambers.webp",
        "calculus-stage-1-eligibility.webp",
        "calculus-stage-2-exact-frontier.webp",
        "calculus-stage-3-chebyshev-box.webp",
        "calculus-stage-4-attribution.webp",
        "attribution-sluice-locks.webp",
    ),
    "cases-and-proofs.html": (
        "kernel-balance-scale.webp",
        "case-1-shrincs-golf.webp",
        "case-2-commit-golf.webp",
        "case-3-recursion-fast.webp",
        "case-4-hermite-svp.webp",
        "case-5-doubly-efficient-pir.webp",
        "case-6-ecdsafail-challenge.webp",
        "case-7-consensus-fast-public.webp",
        "crystal-archive-vault.webp",
    ),
}
PLATE_NAMES = tuple(name for plates in PLATES.values() for name in plates)
PLATE_JPG_NAMES = tuple(Path(name).stem + ".jpg" for name in PLATE_NAMES)
MODEL_NAMES: tuple[str, ...] = ("cali.jpg",)
INSTRUMENT_NAMES: tuple[str, ...] = (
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
DRAWING_NAMES: tuple[str, ...] = (
    "archive-three-cabinets-ledger.jpg",
    "atelier-composable-proof-sheet.jpg",
    "chebyshev-box-chart.jpg",
    "gatehouse-contract-ledger.jpg",
    "kernel-axiom-certificate.jpg",
    "recursion-cap-schedule.jpg",
    "telescoping-four-drops-chart.jpg",
    "three-worlds-convergence-spread.jpg",
)
PROP_NAMES: tuple[str, ...] = (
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


def verify_webp_bytes(data: bytes, name: str) -> None:
    check(len(data) >= 30 and data.startswith(b"RIFF") and data[8:16] == b"WEBPVP8 ", f"bad WebP header {name}")
    check(int.from_bytes(data[4:8], "little") == len(data) - 8, f"wrong RIFF length {name}")
    payload = int.from_bytes(data[16:20], "little")
    check(payload >= 10 and (payload + 1) // 2 * 2 == len(data) - 20, f"unexpected chunks in {name}")
    check(data[20] % 2 == 0 and data[23:26] == b"\x9d\x01\x2a", f"invalid keyframe {name}")
    for start, expected in ((26, 1248), (28, 832)):
        check(int.from_bytes(data[start:start + 2], "little") % 16384 == expected, f"wrong dimensions {name}")


def asset_bytes() -> dict[str, bytes]:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    pages = importlib.import_module("scripts.build_pages")

    assets: dict[str, bytes] = {}
    for name in PLATE_NAMES:
        data = pages.render_plate_webp(ROOT / "docs/assets" / Path(name).with_suffix(".jpg"))
        verify_webp_bytes(data, name)
        assets["assets/" + name] = data
    return assets


def references(text: str) -> list[str]:
    refs: list[str] = []
    for match in re.finditer(r"""(?i)\burl\s*\(\s*(['"]?)(.*?)\1\s*\)""", text, re.S):
        check(match[2].startswith("#"), "external resource")
        refs.append(match[2][1:])
    return refs


class PagePolicy(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_head = False
        self.policy: str | None = None
        self.blocks: dict[str, str] = {}
        self.active: str | None = None
        self.ids: set[str] = set()
        self.links: list[str] = []
        self.refs: list[str] = []
        self.images: list[tuple[str, str]] = []
        self.panels: list[str] = []
        self.comments: list[str] = []
        self.headings: list[tuple[str, str]] = []
        self.targets: dict[str, str] = {}
        self.plate_parts: list[str] | None = None
        self.tags: set[str] = set()
        self.owner = ""
        self.main_count = 0
        self.body_seen = False
        self.head_seen = False
        self.parts: dict[str, int] = {}

    def unknown_decl(self, data: str) -> None:
        raise ValueError("unexpected declaration")

    def handle_comment(self, data: str) -> None:
        check(bool(data.strip()) and "--" not in data and "\0" not in data
              and not data.strip().startswith(("-", ">")) and not data.strip().endswith(("-", ">")),
              "invalid comment")
        self.comments.append(data.strip())

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.casefold()
        pairs = [(k.casefold(), v) for k, v in attrs]
        names = [k for k, _ in pairs]
        check(len(names) == len(set(names)), "duplicate attribute")
        fields = dict(pairs)
        if tag == "figure" and (fields.get("id") or "").startswith("webp-"):
            check(self.plate_parts is None, "nested plate")
            self.plate_parts = []
        elif self.plate_parts is not None and tag in ("img", "figcaption", "details", "summary", "div"):
            if tag == "details":
                check(fields.get("class") == "math-ledger", "unexpected plate content")
            self.plate_parts.append(tag)
        check(tag not in ("link", "iframe", "object", "embed", "base", "form", "video", "audio", "source",
                          "track", "portal", "frame", "image", "foreignobject", "animate", "set", "feimage"),
              f"forbidden element {tag}")
        for name, value in pairs:
            check(name not in ("srcset", "style", "poster", "ping", "background", "srcdoc", "action", "formaction")
                  and name != "data" and not name.startswith("on") and (name != "src" or tag == "img"), f"forbidden attribute {name}")
            if name in ("href", "xlink:href"):
                href = value or ""
                if tag == "a" and name == "href":
                    check(bool(href), "empty href")
                    self.links.append(href)
                else:
                    check(href.startswith("#"), "external SVG reference")
                    self.refs.append(unquote(href[1:]))
            if name in ("aria-labelledby", "aria-describedby", "aria-controls", "for", "headers", "list"):
                self.refs.extend((value or "").split())
            if name in ("fill", "stroke", "filter", "clip-path", "mask") or name.startswith("marker"):
                self.refs.extend(references(value or ""))
        if tag in ("head", "body"):
            if tag == "head":
                check(not self.head_seen and not self.body_seen, "repeated or late head")
                self.head_seen = True
            else:
                check(not self.body_seen and self.policy is not None, "invalid body")
                self.body_seen = True
            self.in_head = tag == "head"
        elif tag == "meta":
            if "http-equiv" in fields:
                check((fields["http-equiv"] or "").casefold() == "content-security-policy", "unexpected pragma")
                check(self.in_head and self.policy is None and not self.blocks, "late or duplicate policy")
                self.policy = fields.get("content") or ""
        elif tag in ("style", "script"):
            check(self.policy is not None and (tag == "style") == self.in_head, "misplaced resource")
            check(tag != "script" or self.body_seen, "script outside body")
            check(not attrs and tag not in self.blocks, f"invalid {tag}")
            self.active = tag
            self.blocks[tag] = ""
        elif tag == "img":
            src = fields.get("src") or ""
            check(bool(self.policy and (fields.get("alt") or "").strip()), "missing policy or alt")
            check(src in {"assets/" + plate for plate in PLATE_NAMES}
                  or src.startswith("data:image/webp;base64,"), "invalid image")
            self.images.append((self.owner, src))
        if tag == "a":
            check(bool(fields.get("href")), "missing link")
        self.tags.add(tag)
        if tag == "main":
            self.main_count += 1
        key = fields.get("id") or ""
        if "id" in fields:
            check(bool(key) and not re.search(r"\s", key) and key not in self.ids, f"invalid id {key}")
            self.ids.add(key)
            self.targets[key] = tag
        if "data-page" in fields:
            self.owner = fields["data-page"] or ""
            check(tag == "section" and key == "page-" + self.owner and "page-panel" in
                  (fields.get("class") or "").split() and fields.get("tabindex") == "-1", "invalid panel")
            check(self.owner + ".html" in PLATES, "unexpected chapter")
            self.panels.append(self.owner)
            self.parts[self.owner] = min(4, list(PLATES).index(self.owner + ".html"))
        if re.fullmatch("h[1-6]", tag):
            self.headings.append((self.owner, key))

    def handle_data(self, data: str) -> None:
        if self.active is not None:
            self.blocks[self.active] += data
        elif "<!--" in data or "-->" in data:
            raise ValueError("broken comment")

    def handle_endtag(self, tag: str) -> None:
        if self.plate_parts is not None and tag in ("div", "details", "summary", "figcaption"):
            self.plate_parts.append("/" + tag)
        if tag == "figure" and self.plate_parts is not None:
            check(self.plate_parts == ["img", "figcaption", "details", "summary", "/summary", "/details", "/figcaption"], "wrong plate order")
            self.plate_parts = None
        if tag == "head":
            self.in_head = False
        if tag == self.active:
            self.active = None

    def validate(self) -> None:
        check(self.plate_parts is None, "unclosed plate")
        check(self.policy is not None, "missing head policy")
        rules = ["default-src 'none'", "base-uri 'none'", "form-action 'none'", "object-src 'none'", "img-src 'self' data:"]
        for tag in ("style", "script"):
            check(tag in self.blocks and self.active is None, f"missing or incomplete {tag}")
            digest = hashlib.sha256(self.blocks[tag].encode("utf-8")).digest()
            rules.append(f"{tag}-src 'sha256-{base64.b64encode(digest).decode()}'")
        check(self.policy == "; ".join(rules), "content security policy mismatch")
        css = re.sub(r"/\*.*?\*/", "", self.blocks["style"], flags=re.S)
        check(not re.search(r"@import|@font-face|\\|(?:image-set|src)\s*\(", css, re.I), "external CSS")
        self.refs.extend(references(css))
        check(set(self.refs) <= self.ids, "missing local reference")
        for href in self.links:
            decoded = unquote(href, errors="strict")
            check(all(ord(c) >= 32 and ord(c) != 127 and c != "\\" for c in href + decoded), "unsafe link")
            url = urlsplit(href)
            if href.startswith("https://"):
                host = url.hostname or ""
                check(all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                          for label in host.split(".")), "invalid DNS label")
                check(bool(url.hostname) and url.username is None and url.password is None
                      and url.port != 0, "invalid host")
                continue
            path, separator, identifier = href.partition("#")
            check((not path or path in PLATES) and (bool(path) or bool(separator))
                  and (not separator or bool(identifier)), "invalid internal URL")
            if not path:
                check(unquote(identifier) in self.ids, "unknown local anchor")
        check(not re.search(r"</(?:script|style)", self.blocks["script"] + css, re.I), "raw delimiter")

    def publication(self, filename: str, bundle: bool, assets: dict[str, bytes]) -> None:
        expected = [Path(name).stem for name in PLATES] if bundle else [Path(filename).stem]
        check(self.main_count == 1 and self.panels == expected, "wrong panels")
        if bundle or filename in ("concepts.html", "pitfalls.html", "calculus.html", "cases-and-proofs.html"):
            check("math" in self.tags, "missing equations")
        check(bool(self.comments), "missing Scout")
        scout = self.comments[0]
        for field in "THESIS PAGE SITEMAP CONCEPTS CASES CODEBASE THEMES MODELS TOOLKIT DRAWINGS PROPS SCENES CLUTTER PICTURES INSTRUMENTS".split():
            check(scout.count(f"[SCOUT:{field}]") == 1, f"missing or repeated Scout {field}")

        def scout_lines(field: str) -> list[str]:
            return scout.split(f"[SCOUT:{field}]", 1)[1].split("[SCOUT:", 1)[0].strip().splitlines()

        for field, folder, names in (("MODELS", "models", MODEL_NAMES), ("TOOLKIT", "instruments", INSTRUMENT_NAMES),
                                     ("DRAWINGS", "drawings", DRAWING_NAMES), ("PROPS", "props", PROP_NAMES)):
            check(scout_lines(field) == [folder + "/" + name for name in names], f"wrong {folder} inventory")
        for folder in ("scenes", "clutter"):
            check(f"{folder}/README.md" in scout_lines(folder.upper()), f"missing {folder} guide")
        pictures = scout_lines("PICTURES")
        check(len(pictures) == len(PLATE_NAMES), "wrong picture count")
        for line, name in zip(pictures, PLATE_NAMES, strict=True):
            check(line.startswith(f"docs/assets/{Path(name).stem}.jpg → assets/{name} | "), f"wrong picture {name}")
        identity = "standalone" if bundle else expected[0]
        check(identity in scout.split("[SCOUT:PAGE]", 1)[1].split("[SCOUT:", 1)[0], "Scout identity")
        for name in PLATES:
            check(name in scout, "incomplete sitemap")
        for theorem in THEOREMS:
            check(re.search(rf"\b{theorem}\b", scout) is not None, f"missing {theorem}")
        book = (ROOT / "docs/how-to-rate.md").read_text(encoding="utf-8")
        bridge = re.findall(r"^\| \[([^\]]+)\]\(#[^)]+\) \| \[([^\]]+)\]\(#[^)]+\) \|", book, re.M)
        check(len(bridge) == 6, "incomplete concept table")
        for concept, instrument in bridge:
            check(concept in scout and instrument in scout, f"missing bridge pair {concept}")
        for case in re.findall(r"^#### (.+)$", book, re.M):
            check(case in scout, f"missing case {case}")
        for match in re.finditer(r"https://github.com/[\w.-]+/[\w.-]+/issues/\d+", book):
            line = book[match.end():].split("\n", 1)[0]
            captured = re.search(r"captured(?:\s+at)?\s+(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)", line)
            check(captured is not None, f"missing capture time for {match[0]}")
            if captured is not None:
                check(f"{match[0]} {captured[1]}" in scout, f"missing issue capture {match[0]}")
        for repo, revision, instant in re.findall(
                r"https://github.com/([\w.-]+/[\w.-]+)/(?:tree|blob)/([a-f0-9]{40})[^\n]*?(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)",
                book):
            check(repo in scout and revision in scout and instant in scout, f"missing capture {repo}")
        sections: list[tuple[str, str]] = []
        visuals: set[str] = set()
        for comment in self.comments[1:]:
            if comment.startswith("[SCOUT:SECTION"):
                section = re.fullmatch(r"\[SCOUT:SECTION id=(\S+) part=(\d+) page=([a-z-]+)\]", comment)
                if not section:
                    raise ValueError("malformed section beacon")
                check(self.parts.get(section[3]) == int(section[2]), "section part mismatch")
                sections.append((section[3], section[1]))
                check(section[1] in scout, "missing sitemap fragment")
            if comment.startswith("[SCOUT:VISUAL"):
                visual = re.fullmatch(r"\[SCOUT:VISUAL kind=(svg|webp|interactive|mascot) id=(\S+) title=(.+)\]", comment)
                if not visual:
                    raise ValueError("malformed visual beacon")
                check(visual[2] in self.ids and visual[2] not in visuals, "invalid visual target")
                if visual[1] == "svg":
                    check(self.targets[visual[2]] == "svg", "misdirected SVG beacon")
                visuals.add(visual[2])
        check(sections == self.headings and bool(visuals), "beacon mismatch")
        check({key for key, tag in self.targets.items() if tag == "svg"} <= visuals, "missing SVG beacon")
        ordered = [(slug, plate) for slug in expected for plate in PLATES[slug + ".html"]]
        check(len(self.images) == len(ordered), "missing or extra plates")
        for (slug, plate), (owner, src) in zip(ordered, self.images, strict=True):
            check(owner == slug, "misplaced plate")
            path = "assets/" + plate
            if bundle:
                prefix = "data:image/webp;base64,"
                check(src.startswith(prefix), "relative bundle image")
                payload = src[len(prefix):]
                data = base64.b64decode(payload, validate=True)
                check(data == assets[path] and base64.b64encode(data).decode() == payload, "wrong embedded plate")
            else:
                check(src == path, "wrong chapter plate")


def verify_tree(directory: Path, bundle: bool) -> None:
    assets = asset_bytes()
    expected = {"atlas.html"} if bundle else set(PLATES) | set(assets) | {"assets"}
    entries = list(directory.rglob("*"))
    check(all(not p.is_symlink() for p in entries) and
          {p.relative_to(directory).as_posix() for p in entries} == expected, "unexpected publication tree")
    if not bundle:
        for name, data in assets.items():
            check((directory / name).read_bytes() == data, f"plate mismatch {name}")
    documents: dict[str, PagePolicy] = {}
    for filename in (["atlas.html"] if bundle else list(PLATES)):
        raw = (directory / filename).read_bytes()
        html = raw.decode("utf-8-sig")
        check(raw.startswith(b"\xef\xbb\xbf") and html.startswith("<!doctype html>\n<!-- === AGENT SCOUT ATLAS ===")
              and "\r" not in html, "missing publication signature")
        parser = PagePolicy()
        parser.feed(html)
        parser.close()
        parser.validate()
        check(bool(parser.comments) and html.startswith("<!doctype html>\n<!-- " + parser.comments[0] + " -->\n<html"),
              "broken Scout boundary")
        parser.publication(filename, bundle, assets)
        documents[filename] = parser
    for name, surface in documents.items():
        for href in surface.links:
            if href.startswith("https://"):
                continue
            target, sep, fragment = href.partition("#")
            check((not target or not bundle and target in documents) and (bool(target) or bool(sep))
                  and (not sep or unquote(fragment) in documents[target or name].ids), f"dead link {href}")


def pages(tmp: Path) -> None:
    site = tmp / "_site"
    single = tmp / "single"
    single.mkdir()
    run("publish", PY, "scripts/build_pages.py", "--output-dir", str(site))
    run("bundle", PY, "scripts/build_pages.py", "--standalone-file", str(single / "atlas.html"))
    verify_tree(site, False)
    verify_tree(single, True)


def verify_jpeg_header(path: Path) -> None:
    check(path.is_file() and not path.is_symlink(), f"invalid master {path}")
    data = path.read_bytes()
    check(data.startswith(b"\xff\xd8"), f"missing JPEG start in {path}")
    offset = 2
    frame = False
    scanning = False
    while offset < len(data):
        if scanning:
            offset = data.find(b"\xff", offset)
            if offset < 0:
                break
        check(data[offset] == 255, f"missing JPEG marker in {path}")
        while offset < len(data) and data[offset] == 255:
            offset += 1
        if offset >= len(data):
            break
        marker = data[offset]
        offset += 1
        if scanning and (marker == 0 or 0xD0 <= marker <= 0xD7):
            continue
        if marker == 0xD9:
            check(frame and scanning and offset == len(data), f"invalid JPEG end in {path}")
            return
        scanning = marker == 0xDA
        length = int.from_bytes(data[offset:offset + 2], "big")
        check(2 <= length <= len(data) - offset, f"invalid JPEG segment in {path}")
        if marker in (0xC0, 0xC1, 0xC2):
            check(length >= 11 and length == 8 + 3 * data[offset + 7], f"invalid frame in {path}")
            height = int.from_bytes(data[offset + 3:offset + 5], "big")
            width = int.from_bytes(data[offset + 5:offset + 7], "big")
            check((width, height) == (1248, 832), f"wrong dimensions for {path}")
            frame = True
        if scanning:
            check(frame and length >= 8 and length == 6 + 2 * data[offset + 2], f"invalid scan in {path}")
        offset += length
    raise ValueError(f"missing JPEG end in {path}")


def preflight() -> None:
    inventories = {
        "models": {"README.md", *MODEL_NAMES},
        "instruments": {"README.md", *INSTRUMENT_NAMES},
        "drawings": {"README.md", *DRAWING_NAMES},
        "props": {"README.md", *PROP_NAMES},
        "scenes": {"README.md"},
        "clutter": {"README.md"},
        "docs/assets": set(PLATE_JPG_NAMES),
    }
    for folder, expected in inventories.items():
        directory = ROOT / folder
        check(directory.is_dir() and not directory.is_symlink(), f"invalid directory {folder}")
        entries = list(directory.iterdir())
        check({entry.name for entry in entries} == expected, f"wrong inventory in {folder}")
        for entry in entries:
            check(entry.is_file() and not entry.is_symlink(), f"invalid entry {entry}")
            if entry.suffix == ".jpg":
                verify_jpeg_header(entry)
    files = ["pyproject.toml", "how_to_rate.py", "scripts/gate.py", "scripts/build_pages.py",
             "scripts/interactive_labs.py", "tests/test_interactive_labs.py",
             "tests/test_how_to_rate.py", "tests/test_layr_cases.py", "tests/test_pages_build.py",
             "lean/lean-toolchain", "lean/lakefile.lean", "lean/HowToRate.lean", "docs/how-to-rate.md",
             *(f"lean/HowToRate/{module}.lean" for module in MODULES)]
    for extra in ("scripts/visual_atlas.py", "docs/visual-story-ledger.md"):
        path = ROOT / extra
        check(path.is_file() and not path.is_symlink(), f"invalid publication source {extra}")
    for file in files:
        check((ROOT / file).is_file(), f"missing {file}")
    for path in [ROOT / "how_to_rate.py", *ROOT.glob("scripts/*.py"), *ROOT.glob("tests/*.py")]:
        check(not re.search(r"(?m)^\s*(?:from|import)\b.*#\s*type:\s*ignore", path.read_text()),
              f"import suppression in {path}")


def tests() -> None:
    preflight()
    output = run("discover", PY, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py")
    check(bool(re.search(r"Ran [1-9]\d* tests?\b", output)), "no tests discovered")


def main() -> int:
    with measure("whole_gate") as total:
        total["failed_step"] = None
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory).resolve()
            expected: dict[str, str] = {}

            def analysis() -> None:
                run("mypy", PY, "-m", "mypy", "--strict", "how_to_rate.py", "scripts", "tests")
                for command in ("self-check", "cases", "concepts"):
                    expected[command] = run(command, PY, "-m", "how_to_rate", command)
                    json.loads(expected[command])

            def packaging() -> None:
                check(not tmp.is_relative_to(ROOT), "temporary root inside checkout")
                wheel(tmp, expected)

            def document() -> None:
                pages(tmp)

            batteries: list[tuple[str, Callable[[], None]]] = [
                ("unit", tests), ("analysis", analysis), ("lean", proofs),
                ("package", packaging), ("pages", document)]
            for step, action in batteries:
                with measure(step) as record:
                    if total["failed_step"] is not None:
                        record.update(status="skipped", exit_code=None)
                        continue
                    try:
                        action()
                    except Exception as error:
                        print(f"{step}: {error}", file=sys.stderr)
                        record.update(status="fail", exit_code=1)
                        total.update(status="fail", failed_step=step, exit_code=1)
    return 1 if total["failed_step"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
