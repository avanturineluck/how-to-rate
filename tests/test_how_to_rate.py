# SPDX-License-Identifier: MIT-0
import importlib
import itertools
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO
from pathlib import Path
from typing import Any
from unittest.mock import patch

from how_to_rate import (
    Axis, Contract, Direction, Entry, Fields, Q, Relation, Vec, attribute, chebyshev,
    compare, exact, linear, product, self_check, slack,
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


class Order(unittest.TestCase):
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
            (root / "mountinfo").write_text(f"1 0 0:1 /shared {root} rw - cgroup2 none rw\n")
            group = root / "unit"
            group.mkdir()
            self.assertEqual(gate.resolve_group(root), group)
            (group / "memory.max").write_text("max")
            (group / "memory.events").write_text("oom_kill 4\n")
            reasons: list[str] = []
            start = gate.sample(group, reasons, "start")
            self.assertEqual(start["memory.max"], "max")
            self.assertIsNone(start["memory.current"])
            self.assertIsNone(gate.deltas(start, dict(start, oom_kill=1), reasons)["oom_kill"])
            self.assertTrue(any("reset" in reason for reason in reasons))

    def test_axiom_reports(self) -> None:
        gate = importlib.import_module("scripts.gate")
        names = sorted(gate.THEOREMS)
        self.assertEqual(len(names), 24)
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
