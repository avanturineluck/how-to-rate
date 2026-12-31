# SPDX-License-Identifier: MIT-0
import base64
import hashlib
import importlib
import itertools
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from dataclasses import FrozenInstanceError, replace
from io import StringIO
from pathlib import Path
from typing import Any, cast
from unittest.mock import patch

from how_to_rate import (
    Audit, Axis, Concept, Contract, Direction, Entry, Fields, Grid, Q, Relation, Vec, attribute,
    audit_yukon_manifest, chebyshev, compare, concepts, exact, frontier, linear, product, self_check, slack,
)


def fields(keys: str) -> Fields:
    return tuple(sorted((key, "na") for key in keys.split()))


CARD = Contract("example", fields("workload users lifetime state inputs"),
                fields("correctness security resources evidence"),
                fields("oracle counter cache tariff hardware sampling"), None)
X = Axis("cycles", "ticks", Direction.MIN, "worst")
Y = Axis("space", "bits", Direction.MIN, "peak")
PAIRS = tuple(itertools.product((Q(0), Q(1)), repeat=2))


def entry(pair: Vec, second: Axis = Y) -> Entry:
    return Entry(CARD, ("a",), (X, second), (pair,))


def mixed_entries() -> tuple[Entry, Entry, Entry, Entry]:
    reward = replace(Y, direction=Direction.MAX)
    a = entry((Q(2), Q(6)), reward)
    return a, entry((Q(1), Q(4)), reward), entry((Q(3), Q(5)), reward), replace(a)


class Order(unittest.TestCase):
    def test_singleton_receiver_boxes(self) -> None:
        for x, y in itertools.product(PAIRS, repeat=2):
            left, right = entry(x), entry(y)
            covers = all(not frontier((right,), (limit,)) or frontier((left,), (limit,)) == (left,)
                         for limit in PAIRS)
            self.assertEqual(covers, all(a <= b for a, b in zip(x, y, strict=True)))

    def test_frontier_order(self) -> None:
        a, b, c, d = mixed_entries()
        self.assertIsNot(a, d)
        result = frontier((c, a, b, d, a))
        for actual, expected in zip(result, (a, b, d, a), strict=True):
            self.assertIs(actual, expected)
        self.assertEqual(frontier((b,)), (b,))

    def test_frontier_bounds(self) -> None:
        a, b, c, d = mixed_entries()
        items = (c, a, b, d, a)
        self.assertEqual(frontier(items, a.values), (a, d, a))
        self.assertEqual(frontier(items, b.values), (b,))
        self.assertEqual(frontier(items, ((Q(1), Q(6)),)), ())
        first = a.values[0]
        limits = (first, (Q(1, 3), Q(7)))
        both = replace(a, panel=("a", "b"), values=limits)
        self.assertEqual(frontier((both,), limits), (both,))
        for row in ((Q(1, 2), Q(7)), (Q(1, 3), Q(6))):
            self.assertEqual(frontier((replace(both, values=(first, row)),), limits), ())

    def test_frontier_invalid(self) -> None:
        a, b, c, _ = mixed_entries()
        with self.assertRaisesRegex(ValueError, "^empty frontier input$"):
            frontier(())
        bad = cast(Entry, object())
        for items in ((bad, a), (a, bad)):
            with self.assertRaisesRegex(ValueError, "^expected Entry$"):
                frontier(items)
        with self.assertRaisesRegex(ValueError, "^different contracts$"):
            frontier((a, b, replace(c, contract=replace(CARD, task="other"))), a.values)
        both = replace(a, panel=("a", "b"), values=a.values + b.values)
        x, y = both.axes
        for changed in (replace(both, panel=("b", "a")), replace(both, axes=(y, x)),
                        replace(both, axes=(replace(x, unit="seconds"), y)),
                        replace(both, axes=(replace(x, direction=Direction.MAX), y)),
                        replace(both, axes=(replace(x, statistic="mean"), y))):
            with self.assertRaisesRegex(ValueError, "^different panels or axes$"):
                frontier((both, changed))

    def test_frontier_grid(self) -> None:
        a = entry((Q(2), Q(6)))
        row = a.values[0]
        for grid in (cast(Grid, [row]), (row, row)):
            with self.assertRaisesRegex(ValueError, "^invalid grid$"):
                frontier((a,), grid)
        for invalid in (cast(Grid, (list(row),)), ((Q(2),),),
                        cast(Grid, ((2, Q(6)),)), cast(Grid, ((Q(2), 6.0),))):
            with self.assertRaisesRegex(ValueError, "^invalid rational vector$"):
                frontier((a,), invalid)

    def test_security_case(self) -> None:
        def guarantees(value: str) -> Fields:
            return tuple((k, value if k == "security" else v) for k, v in CARD.guarantees)

        for spelling in ("na", "NA", "Na", "nA"):
            card = replace(CARD, guarantees=guarantees(spelling))
            self.assertEqual(dict(card.guarantees)["security"], spelling)
            self.assertEqual(card == CARD, spelling == "na")
            with self.assertRaisesRegex(ValueError, "^security required for a floor$"):
                replace(card, floor=Q(1))
        replace(CARD, guarantees=guarantees("Non-linear"))
        replace(CARD, guarantees=guarantees("bits"), floor=Q(1))
        with self.assertRaisesRegex(ValueError, "^positive floor required$"):
            replace(CARD, guarantees=guarantees("bits"), floor=Q(0))

    def test_self_check(self) -> None:
        self_check()
        for name, message in (("concepts", "concept count failed"), ("cases", "case count failed"),
                              ("frontier", "frontier failed")):
            with patch(f"how_to_rate.{name}", return_value=()), self.assertRaisesRegex(ValueError, f"^{message}$"):
                self_check()

        def wrong_version(data: dict[str, object]) -> Audit:
            result = audit_yukon_manifest(data)
            return replace(result, version=2) if result.version == 1 else result

        with patch("how_to_rate.audit_yukon_manifest", side_effect=wrong_version):
            with self.assertRaisesRegex(ValueError, "^root audit failed$"):
                self_check()

    def test_binary(self) -> None:
        for a, b in itertools.product(PAIRS, repeat=2):
            forward = all(x <= y for x, y in zip(a, b))
            reverse = all(x >= y for x, y in zip(a, b))
            relation = compare(entry(a), entry(b))
            self.assertEqual(relation == Relation.EQUIVALENT, a == b)
            self.assertEqual(relation == Relation.DOMINATES, forward and not reverse)
            self.assertEqual(relation == Relation.DOMINATED, reverse and not forward)
            self.assertEqual(relation == Relation.INCOMPARABLE, not forward and not reverse)
            self.assertEqual(compare(entry(a), entry(a)), Relation.EQUIVALENT)
        weak = (Relation.DOMINATES, Relation.EQUIVALENT)
        for first, middle, last in itertools.product(map(entry, PAIRS), repeat=3):
            if compare(first, middle) in weak and compare(middle, last) in weak:
                self.assertIn(compare(first, last), weak)
        reward = replace(Y, direction=Direction.MAX)
        self.assertEqual(compare(entry(PAIRS[0], reward), entry(PAIRS[1], reward)), Relation.DOMINATED)

    def test_guards(self) -> None:
        other = replace(CARD, conventions=tuple((k, "changed" if k == "counter" else v)
                                                for k, v in CARD.conventions))
        a = entry(PAIRS[0])
        self.assertEqual(compare(a, replace(a, contract=other)), Relation.MODEL_SHIFT_CONFOUND)
        with self.assertRaises(ValueError):
            replace(CARD, guarantees=fields("security"))
        with self.assertRaises(ValueError):
            replace(CARD, environments=tuple((k, "unknown") for k, v in CARD.environments))
        with self.assertRaises(ValueError):
            replace(a, values=((Q(0),),))
        with self.assertRaises(ValueError):
            compare(a, replace(a, panel=("b",)))
        with self.assertRaises(ValueError):
            replace(a, axes=(X, X))

    def test_precision(self) -> None:
        invalid: tuple[Any, ...] = (True, 0.1, "1/0", "1e2", " 3", "１", "1/-2")
        self.assertEqual(exact("2/4"), exact("0.5"))
        self.assertEqual(exact("1.249"), Q(1249, 1000))
        for bad in invalid:
            with self.assertRaises(ValueError):
                exact(bad)
        gamma = exact("262144.00000000006")
        tolerance = exact("1.0000000000000002")
        probability = replace(Y, direction=Direction.MAX)
        for a, b, axis, projected in (
            ((Q(2880), Q(262144) + Q(2, 10**18)), (Q(2888), Q(262144) + Q(1, 10**18)),
             Y, ((Q(2880), gamma), (Q(2888), gamma))),
            ((1 + Q(1, 10**17), Q(1, 2)), (1 + Q(2, 10**17), Q(3, 4)),
             probability, ((tolerance, Q(1, 2)), (tolerance, Q(3, 4)))),
        ):
            self.assertEqual(compare(entry(a, axis), entry(b, axis)), Relation.INCOMPARABLE)
            self.assertEqual(compare(entry(projected[0], axis), entry(projected[1], axis)),
                             Relation.DOMINATES if axis == Y else Relation.DOMINATED)
        self.assertLess(exact("131548924696047410/100000000000000000"),
                        exact("131548924696047411/100000000000000000"))
        self.assertEqual(exact("1.3154892469604742"), Q(13154892469604742, 10**16))
        self.assertEqual(exact("56392931679990100000") - exact("56392931679990097728"), 2272)
        inputs = (56392931679990097728, 56392931679990100000)
        rounded: list[int] = []
        for value in inputs:
            quotient, remainder = divmod(value, 8192)
            if 2 * remainder > 8192 or (2 * remainder == 8192 and quotient % 2 == 1):
                quotient += 1
            rounded.append(quotient * 8192)
        self.assertEqual(rounded, [56392931679990095872, 56392931679990104064])
        self.assertEqual(rounded[1] - rounded[0], 8192)

    def test_concepts(self) -> None:
        expected = (
            ("STRUCTURAL_INVENTION", "Structural and algebraic invention",
             "Which saving survives a change of implementation?",
             "A family of work bounds and matched baselines"),
            ("MODEL_FIDELITY", "Model fidelity and security-boundary integrity",
             "Which guarantees and charges travel with the result?",
             "Paired contract cards and a scope statement"),
            ("PROOF_COMPOSABILITY", "Composable proof architecture",
             "What can a second proof import unchanged?",
             "A statement, its dependencies and an artifact link"),
            ("REGIME_TRADEOFF", "Multi-regime trade-off mastery",
             "Which consumer would choose each point?",
             "An exact frontier and declared budgets"),
            ("SCALING_COHERENCE", "Asymptotic-to-finite scaling coherence",
             "Where does the growth claim become useful?",
             "A bound and a finite panel with units"),
            ("REALIZATION_CRAFT", "Systems and hardware realization craft",
             "What changed on the same machine at fixed abstract work?",
             "Matched runs and a resource breakdown"),
        )
        guides = concepts()
        self.assertIsInstance(guides, tuple)
        self.assertEqual(guides, concepts())
        self.assertEqual([(member.name, member.value) for member in Concept], [(r[0], r[0]) for r in expected])
        self.assertEqual(tuple(g.concept for g in guides), tuple(Concept))
        self.assertEqual(tuple((g.concept.value, g.title, g.question, g.evidence) for g in guides), expected)
        with self.assertRaises(FrozenInstanceError):
            setattr(guides[0], "title", "changed")

    def test_malformed_vectors(self) -> None:
        malformed: tuple[Any, ...] = (None, Q(1), [Q(1)])
        for value in malformed:
            with self.assertRaises(ValueError):
                linear(value, (Q(1),))
            with self.assertRaises(ValueError):
                product(value, (1,))
            with self.assertRaises(ValueError):
                chebyshev(value, (Q(2),), (Q(0),))
        with self.assertRaises(ValueError):
            replace(CARD, floor=Q(1))
        self.assertEqual(replace(CARD, floor=None), CARD)

    def test_scores(self) -> None:
        def extend(pair: Vec) -> Entry:
            return Entry(CARD, ("a",), (X, Y, replace(X, name="score")),
                         (pair + (product(pair, (1, 1)),),))

        points = list(itertools.product((Q(1), Q(4), Q(6), Q(9)), repeat=2))
        for a, b in itertools.product(points, repeat=2):
            self.assertEqual(compare(entry(a), entry(b)), compare(extend(a), extend(b)))
        target = (Q(6), Q(6))
        for x, y in ((1, 9), (9, 1), (4, 4), (6, 6)):
            pair = (Q(x), Q(y))
            self.assertEqual(linear(pair, (Q(1), Q(1))), x + y)
            self.assertEqual(product(pair, (1, 1)), x * y)
            if x != 4:
                self.assertEqual(chebyshev(pair, target, (Q(0), Q(0))), Q(max(x, y), 6))
        with self.assertRaises(ValueError):
            chebyshev(target, target, target)
        with self.assertRaises(ValueError):
            product((Q(0),), (1,))
        self.assertEqual([slack(Q(c), Q(4)) for c in (0, 4, 5)], [1, 0, Q(-1, 4)])
        with self.assertRaises(ValueError):
            slack(Q(1), Q(0))

    def test_path(self) -> None:
        states = tuple(((Q(a),), (Q(b),)) for a, b in ((10, 20), (9, 19), (7, 15), (6, 15), (5, 13)))
        effect = attribute(states, 0)
        changes = (effect.model, effect.structure, effect.point, effect.realization)
        self.assertEqual([tuple(row[0] for row in grid) for grid in changes],
                         [(1, 1), (2, 4), (1, 0), (1, 2)])
        for i in range(2):
            self.assertEqual(sum(grid[i][0] for grid in changes), states[0][i][0] - states[-1][i][0])
        self.assertLess(attribute((states[0], states[1], states[3], states[2], states[4]), 0).point[0][0], 0)
        for bad in (states[:-1], states[:3] + states[:2], tuple(s[:1] for s in states)):
            with self.assertRaises(ValueError):
                attribute(bad, 0)
        self_check()


class Gate(unittest.TestCase):
    def test_samples(self) -> None:
        gate = importlib.import_module("scripts.gate")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "cgroup").write_text("0::/shared/unit\n")
            mount = root / "sample mount"
            mount.mkdir()
            escaped = str(mount).replace(" ", r"\040")
            entry = f"1 0 0:1 /shared {escaped} rw shared:1"
            group = mount / "unit"
            group.mkdir()
            info = root / "mountinfo"
            for invalid in (entry, "1 - cgroup2 none rw", entry + " - cgroup2 none",
                            entry + " - ext4 none rw - cgroup2 none rw"):
                info.write_text(invalid)
                self.assertIsNone(gate.resolve_group(root))
            info.write_text(entry + " - cgroup2 none rw\n")
            self.assertEqual(gate.resolve_group(root), group)
            (group / "memory.max").write_text("max")
            (group / "memory.events").write_text("oom_kill 4\n")
            reasons: list[str] = []
            start = gate.sample(group, reasons, "start")
            self.assertEqual(start["memory.max"], "max")
            self.assertIsNone(start["memory.current"])
            self.assertIsNone(gate.deltas(start, dict(start, oom_kill=1), reasons)["oom_kill"])
            self.assertTrue(any("reset" in reason for reason in reasons))

            (group / "memory.max").write_text("4096")
            self.assertEqual(gate.sample(group, reasons, "end")["memory.max"], 4096)
            (group / "memory.max").write_text("invalid")
            reasons.clear()
            self.assertIsNone(gate.sample(group, reasons, "end")["memory.max"])
            self.assertTrue(any("memory.max" in reason for reason in reasons))

    def test_tool_version(self) -> None:
        gate = importlib.import_module("scripts.gate")
        with patch.object(gate, "run", side_effect=["Lean 4.33.1", "", ""]), patch.object(gate, "reports"):
            gate.proofs()
        for version in ("14.33.1", "4.33.10"):
            with patch.object(gate, "run", return_value=version), self.assertRaisesRegex(ValueError, "version"):
                gate.proofs()

    def test_page_policy(self) -> None:
        gate = importlib.import_module("scripts.gate")

        def digest(data: str) -> str:
            return base64.b64encode(hashlib.sha256(data.encode()).digest()).decode()

        style = digest("/* α */")
        script = digest("run()")
        policy = ("default-src 'none'; base-uri 'none'; form-action 'none'; object-src 'none'; img-src 'self' data:; "
                  f"style-src 'sha256-{style}'; script-src 'sha256-{script}'")
        meta = f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
        page = (f"<head>{meta}<style>/* α */</style></head><body><main><math></math>{policy}</main>"
                f"<!-- example {meta} ignored --><script>run()</script></body>")

        def validate(markup: str) -> None:
            parser = gate.PagePolicy()
            parser.feed(markup)
            parser.close()
            parser.validate()

        validate(page)
        validate(page.replace(meta, '<meta charset="utf-8"><meta name="viewport" content="width=device-width">' + meta, 1))
        for css in ("@import 'https://example.org/a';", "p{background:url(//example.org/a)}",
                    "@font-face{src:url(https://example.org/font)}"):
            with self.assertRaises(ValueError):
                validate(page.replace("/* α */", css).replace(style, digest(css)))
        extras = ('<meta http-equiv="refresh">', '<meta http-equiv="">', '<meta http-equiv>',
                  '<meta http-equiv="x" http-equiv="x">', '<meta http-equiv="refresh" HTTP-EQUIV="other">',
                  '<meta HTTP-EQUIV="other" http-equiv="refresh">',
                  '<meta content="a" CONTENT="b">', '<meta charset="a" CHARSET="b">')
        mutations = [page.replace(meta, extra + meta, 1) for extra in extras]
        for tag in ("style", "script"):
            for attr in ('type="text/plain"', 'nonce="abc"'):
                mutations.append(page.replace(f"<{tag}>", f"<{tag} {attr}>"))
        for tag in ("link", "iframe", "img", "object", "embed", "base", "form"):
            mutations.append(page.replace("<main>", f"<main><{tag}>"))
        for name in ("SrC", "StYLe", "OnClick"):
            mutations.append(page.replace("<main>", f'<main {name}="x">'))
        for attribute in ("srcset", "srcdoc", "ping", "background"):
            mutations.append(page.replace("<main>", f'<main {attribute}="x">'))
        for extra in ('<svg><use href="https://invalid.example/a"></use></svg>', '<span id="a"></span><b id="a"></b>',
                      '<script src="bad.js"></script>', '<img src="https://invalid.example/b" alt="b">',
                      '<img src="a" src="b" alt="b">', '<!-- a--b -->', '<!--'):
            mutations.append(page.replace("<main>", "<main>" + extra))
        for mutation in mutations:
            with self.assertRaises(ValueError):
                validate(mutation)
        for changed in (page.replace(meta, "", 1), page.replace("α", "β"), page.replace("run()", "stop()"),
                        page.replace(style, script, 1), page.replace(meta, meta * 2, 1),
                        page.replace(meta, "", 1).replace("<body>", "<body>" + meta),
                        page.replace(meta, "", 1).replace("</head>", meta + "</head>"),
                        page.replace("form-action", "frame-src", 1),
                        page.replace("base-uri", "object-src", 1),
                        page.replace("base-uri", "img-src 'none'; base-uri", 1)):
            with self.assertRaises(ValueError):
                validate(changed)

    def test_generated_pages(self) -> None:
        gate = importlib.import_module("scripts.gate")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            gate.pages(root)
            site = root / "_site"
            single = root / "single"
            index = site / "index.html"
            atlas = single / "atlas.html"
            source = index.read_text(encoding="utf-8-sig")
            standalone = atlas.read_text(encoding="utf-8-sig")
            plate = str(gate.PLATES["index.html"][0])
            other = str(gate.PLATES["vision.html"][0])
            mutations = [
                (index, source.replace("assets/" + plate, "assets/" + other, 1)),
                (index, source.replace(' alt="', ' missing="', 1)),
                (index, source.replace('<main>', '<main><span id="page-index"></span>', 1)),
                (index, source.replace('href="vision.html"', 'href="vision.html#absent"', 1)),
                (index, source.replace('data-page="index"', 'data-missing="index"', 1)),
                (index, source.replace('<!-- ', '<!-- bad--edge ', 1)),
                (index, source.replace('<!-- ', '<!-- >bad ', 1)),
                (index, source.replace('<main>', '<main><meta http-equiv="refresh">', 1)),
                (index, source.replace('<main>', '<main><svg><use href="https://invalid.example/a"></use></svg>', 1)),
                (index, source.replace('<main>', '<main><a href="../index.html">Up</a>', 1)),
                (atlas, standalone.replace("data:image/webp;base64,", "data:image/webp;base64,!", 1)),
                (atlas, standalone.replace('href="#page-vision"', 'href="vision.html"', 1)),
            ]
            for path, modified in mutations:
                original = path.read_bytes()
                self.assertNotEqual(original, modified.encode("utf-8-sig"))
                try:
                    path.write_bytes(modified.encode("utf-8-sig"))
                    with self.assertRaises(ValueError):
                        gate.verify_tree(path.parent, path == atlas)
                finally:
                    path.write_bytes(original)

    def test_comment_edges(self) -> None:
        visual = importlib.import_module("scripts.visual_atlas")
        self.assertEqual(visual.safe_comment("ok"), "<!-- ok -->")
        for value in ("", " ", "x\0y", "a--b", "a---b", "part-i--title", "-a", "a-", ">a", "a>",
                      "  -a ", " a-  ", "  >a", "a>  "):
            with self.subTest(value=value), self.assertRaises(ValueError):
                visual.safe_comment(value)

    def test_source_outputs(self) -> None:
        gate = importlib.import_module("scripts.gate")
        expected = {"self-check": '{"ok":true}', "cases": "[1]", "concepts": "[2]"}

        def source_run(step: str, *args: str) -> str:
            if step == "mypy":
                return ""
            self.assertEqual(args, (gate.PY, "-m", "how_to_rate", step))
            return expected[step]

        with patch.object(gate, "run", side_effect=source_run), patch.object(gate, "tests"), \
                patch.object(gate, "proofs"), patch.object(gate, "pages"), patch.object(gate, "wheel") as wheel, \
                redirect_stdout(StringIO()):
            self.assertEqual(gate.main(), 0)
            wheel.assert_called_once()
            self.assertEqual(wheel.call_args.args[1], expected)

    def test_wheel_outputs(self) -> None:
        gate = importlib.import_module("scripts.gate")
        expected = {"self-check": '{"ok":true}', "cases": "[1]", "concepts": "[2]"}
        for mismatch in ("", *expected):
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                installed: list[str] = []

                def fake_run(step: str, *args: str, cwd: Path) -> str:
                    if step == "wheel":
                        (root / "wheels" / "sample.whl").touch()
                    if step == "location":
                        return str(root / "venv/site-packages/how_to_rate.py")
                    if step.startswith("installed_"):
                        command = args[-1]
                        installed.append(command)
                        self.assertEqual(cwd, root / "outside")
                        if command != "self-check":
                            self.assertEqual(args[0], str(root / "venv/bin/how-to-rate"))
                        return "null" if command == mismatch else expected[command]
                    return ""

                with patch.object(gate, "run", side_effect=fake_run):
                    if mismatch:
                        with self.assertRaisesRegex(ValueError, "installed output"):
                            gate.wheel(root, expected)
                    else:
                        gate.wheel(root, expected)
                        self.assertEqual(installed, list(expected))

    def test_axiom_reports(self) -> None:
        gate = importlib.import_module("scripts.gate")
        names = sorted(gate.THEOREMS)
        self.assertEqual(len(names), 28)
        self.assertTrue({"box_mono", "corner_uneliminated", "panel_extension_splits",
                         "chebyshev_fit_iff"}.issubset(names))
        lines = [f"'HowToRate.{name}' does not depend on any axioms" for name in names]
        lines[0] = f"'HowToRate.{names[0]}' depends on axioms: [propext,\n Classical.choice, Quot.sound]"
        gate.reports("\n".join(lines))
        for invalid in (lines[1:], lines + lines[:1], lines + ["warning: fixture"],
                        [lines[0].replace("propext", "custom"), *lines[1:]]):
            with self.assertRaises(ValueError):
                gate.reports("\n".join(invalid))

    def test_failure(self) -> None:
        gate = importlib.import_module("scripts.gate")
        output = StringIO()
        with redirect_stdout(output):
            with self.assertRaises(FileNotFoundError):
                gate.run("missing", "/missing/how-to-rate-test")
            with patch.object(gate, "preflight"), patch.object(gate.subprocess, "run",
                    return_value=subprocess.CompletedProcess(["test"], 7, "", "")) as child:
                self.assertEqual(gate.main(), 1)
                self.assertEqual(child.call_count, 1)
        records = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(records[1]["exit_code"], 7)
        self.assertEqual(records[-1]["failed_step"], "unit")
        self.assertEqual(sum(row["status"] == "skipped" for row in records), 4)


if __name__ == "__main__":
    unittest.main()
