# SPDX-License-Identifier: MIT-0
"""Offline verification with shared cgroup and cumulative child accounting."""

import base64
import hashlib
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


class PagePolicy(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_head = False
        self.policy: str | None = None
        self.blocks: dict[str, str] = {}
        self.active: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.casefold()
        pairs = [(k.casefold(), v) for k, v in attrs]
        names = [k for k, _ in pairs]
        check(tag not in ("link", "iframe", "img", "object", "embed", "base", "form"),
              f"forbidden element {tag}")
        for name in names:
            check(name not in ("src", "style") and not name.startswith("on"), f"forbidden attribute {name}")
        if tag in ("head", "body"):
            self.in_head = tag == "head"
        elif tag == "meta":
            check(len(set(names)) == len(names), "duplicate policy attribute")
            fields = dict(pairs)
            if (fields.get("http-equiv") or "").casefold() == "content-security-policy":
                check(self.in_head and self.policy is None and not self.blocks, "late or duplicate policy")
                self.policy = fields.get("content") or ""
        elif tag in ("style", "script"):
            check(not attrs, f"attributes on {tag}")
            check(tag not in self.blocks, f"duplicate {tag}")
            self.active = tag
            self.blocks[tag] = ""

    def handle_data(self, data: str) -> None:
        if self.active is not None:
            self.blocks[self.active] += data

    def handle_endtag(self, tag: str) -> None:
        if tag == "head":
            self.in_head = False
        if tag == self.active:
            self.active = None

    def validate(self) -> None:
        if self.policy is None:
            raise ValueError("missing head policy")
        directives: dict[str, list[str]] = {}
        for clause in self.policy.split(";"):
            tokens = clause.split()
            if tokens:
                name = tokens[0].casefold()
                check(name not in directives, f"duplicate {name}")
                directives[name] = tokens[1:]
        expected = {key: ["'none'"] for key in ("default-src", "base-uri", "object-src", "form-action")}
        for tag in ("style", "script"):
            check(tag in self.blocks and self.active is None, f"missing or incomplete {tag}")
            digest = hashlib.sha256(self.blocks[tag].encode("utf-8")).digest()
            expected[tag + "-src"] = ["'sha256-" + base64.b64encode(digest).decode("ascii") + "'"]
        check(directives == expected, "content security policy mismatch")


def pages(tmp: Path) -> None:
    out = tmp / "site"
    run("publish", PY, "scripts/build_pages.py", "--output-dir", str(out))
    html = (out / "index.html").read_bytes().decode("utf-8")
    check(bool(html.strip()) and "<main" in html and "<math" in html, "missing document or math")
    ids = re.findall(r'\bid="([^"]+)"', html)
    check(len(ids) == len(set(ids)), "duplicate identifiers")
    from urllib.parse import unquote

    for fragment in re.findall(r'href="#([^"]+)"', html):
        check(unquote(fragment) in ids, f"missing fragment {fragment}")
    parser = PagePolicy()
    parser.feed(html)
    parser.close()
    parser.validate()


def preflight() -> None:
    files = ["pyproject.toml", "how_to_rate.py", "scripts/gate.py", "scripts/build_pages.py",
             "tests/test_how_to_rate.py", "tests/test_layr_cases.py", "tests/test_pages_build.py",
             "lean/lean-toolchain", "lean/lakefile.lean", "lean/HowToRate.lean", "docs/how-to-rate.md",
             *(f"lean/HowToRate/{module}.lean" for module in MODULES)]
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
