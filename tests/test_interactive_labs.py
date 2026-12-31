# SPDX-License-Identifier: MIT-0
"""Offline lab structure and exact reference calculations."""

import importlib
import inspect
import json
import re
import unittest
from fractions import Fraction as Q
from html import unescape
from html.parser import HTMLParser
from itertools import combinations
from typing import Any

import how_to_rate as rating

labs = importlib.import_module("scripts.interactive_labs")


class Surface(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: list[str] = []
        self.graphics: list[str] = []
        self.comments: list[str] = []
        self.configs: list[dict[str, Any]] = []
        self.tags: list[str] = []
        self.text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tags.append(tag)
        for key, value in attrs:
            if key == "style" or key.startswith("on"):
                raise AssertionError(key)
            if key == "id":
                self.ids.append(value or "")
                if tag == "svg":
                    self.graphics.append(value or "")
            if key == "data-lab-config":
                self.configs.append(json.loads(value or ""))

    def handle_comment(self, data: str) -> None:
        self.comments.append(data.strip())

    def handle_data(self, data: str) -> None:
        self.text.append(data)


def payload(kind: str) -> dict[str, Any]:
    surface = Surface()
    surface.feed(labs.playground_html(kind))
    return surface.configs[0]


class LabTests(unittest.TestCase):
    def test_instruments(self) -> None:
        ids: set[str] = set()
        for kind in labs.PLAYGROUND_KINDS:
            html = labs.playground_html(kind)
            surface = Surface()
            surface.feed(html)
            self.assertEqual(len(surface.configs), 1)
            config = surface.configs[0]
            self.assertEqual(config["kind"], kind)
            self.assertIsInstance(config["data"], dict)
            self.assertTrue(config["initial"])
            result = html.split('<output data-result aria-live="polite">', 1)[1].split("</output>", 1)[0]
            self.assertEqual(config["initial"], unescape(result))
            self.assertIn("What still holds:", config["initial"])
            self.assertEqual(html.split("<strong>", 1)[1].split("</strong>", 1)[0][-1], "?")
            self.assertIn('initial?config.initial:value', labs.LAB_SCRIPT)
            self.assertIn('initial=key==="reset"', labs.LAB_SCRIPT)
            self.assertIn("play-" + kind, surface.ids)
            self.assertIn("svg-" + kind, surface.graphics)
            self.assertEqual(len(surface.ids), len(set(surface.ids)))
            self.assertFalse(ids.intersection(surface.ids))
            ids.update(surface.ids)
            self.assertNotIn("form", surface.tags)
            self.assertNotIn("<aside>", html)
            self.assertIn("data-reset", html)
            self.assertNotRegex(html, r"innerHTML|eval\(|style=")
            self.assertTrue(all("--" not in comment for comment in surface.comments))
            for category, targets in (("interactive", ["play-" + kind]), ("svg", surface.graphics)):
                for target in targets:
                    prefix = f"[SCOUT:VISUAL kind={category} id={target} title="
                    self.assertEqual(sum(c.startswith(prefix) for c in surface.comments), 1)
        self.assertIn("svg-waterfall-area", ids)
        with self.assertRaises(ValueError):
            labs.playground_html("unknown")

    def test_button_keys(self) -> None:
        keys = re.findall(r'_buttons\("([^"]+)"', inspect.getsource(labs))
        self.assertIn("chart", keys)
        for key in keys:
            self.assertNotIn("-", key)
        self.assertIn('selected("chart")==="deltas"', labs.LAB_SCRIPT)

    def test_claim_stations(self) -> None:
        data = payload("claim")["data"]
        self.assertEqual(data["stations"], ["Proof", "Receiver Budget", "Pinned Interface", "Matched Controls"])
        html = labs.playground_html("claim")
        for label in ("Missing verification", "Extra work (+6)", "Unpinned interface", "Unmatched controls"):
            self.assertIn("> " + label + "</label>", html)

    def test_tolerance_axes(self) -> None:
        self.assertIn("2880 vs 2888 bits", payload("loupe")["initial"])
        self.assertEqual(payload("loupe")["data"]["tolerance"]["axes"], ["1/2", "1/4"])
        theorem = labs.LAB_SCRIPT.split("const theorem=", 1)[1].split(";", 1)[0]
        self.assertLess(theorem.index('exact==="INCOMPARABLE"'), theorem.index('"false_strict"'))
        self.assertLess(theorem.index('"false_strict"'), theorem.index('"mono_pair"'))

    def test_scaling_cheapest_methods(self) -> None:
        script = labs.LAB_SCRIPT
        self.assertIn("pairs.some(([x,y])=>x===minA && y===minB)", script)
        self.assertIn("const reversal=cheapestStays?", script)
        self.assertIn("The cheapest method stays the same, but two others swap places.", script)
        self.assertIn("At least one pair", script)

        def fan(k: int, n: int) -> tuple[Q, Q, Q]:
            return Q(128 * k), Q(n), Q(n * n, 128)

        for k, a, b, expected in (
            (64, 200, 2048, (True, True, False)),
            (64, 128, 2048, (True, True, True)),
            (16, 128, 2048, (True, True, True)),
            (2, 128, 2048, (False, True, True)),
        ):
            with self.subTest(k=k, a=a, b=b):
                left, right = fan(k, a), fan(k, b)
                pairs = tuple(zip(left, right, strict=True))
                cheapest_stays = (min(left), min(right)) in pairs
                split = any((x - u) * (y - v) < 0 for (x, y), (u, v) in combinations(pairs, 2))
                partial = any(x == u or y == v for (x, y), (u, v) in combinations(pairs, 2))
                self.assertEqual((cheapest_stays, split, partial), expected)

    def test_scaling_tie_at_either_cutoff(self) -> None:
        self.assertIn("const tied=[0,1].some(", labs.LAB_SCRIPT)

    def test_exact_comparison_and_controls(self) -> None:
        script = labs.LAB_SCRIPT
        method = script.split("cmp(v) {", 1)[1].split("}", 1)[0]
        self.assertNotIn("Number(", method)
        self.assertIn("d > 0n ? 1 : d < 0n ? -1 : 0", method)
        self.assertIn('<button type="button" data-order aria-pressed="false">', labs.playground_html("waterfall"))
        self.assertIn('one("[data-order]").setAttribute("aria-pressed", String(reversed))', script)
        self.assertIn('?.querySelector("output")', script)

    def test_offline_assets(self) -> None:
        css = labs.LAB_STYLE
        self.assertNotIn("\\", css)
        self.assertNotRegex(css, r"(?i)@import|@font-face|(?:image-set|src|url)\s*\(")
        for field in "ink accent wash glow strip num".split():
            self.assertRegex(css, rf"var\(--theme-{field},\s*#[0-9a-fA-F]{{6}}\)")
        script = labs.LAB_SCRIPT
        self.assertNotRegex(script, r"innerHTML|outerHTML|\beval\b|\bFunction\b|style=|\bon\w+=")
        self.assertNotRegex(css + script, r"(?i)</(?:script|style)")
        for kind in labs.PLAYGROUND_KINDS:
            self.assertIn("function " + kind + "(", script)
        self.assertIn("const controllers={" + ",".join(labs.PLAYGROUND_KINDS) + "}", script)
        # This IIFE uses division and quoted strings. Skip comments, literals and escaped characters.
        token = re.compile(r"""//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|[()[\]{}"']""", re.S)
        stack: list[str] = []
        closing = {"(": ")", "[": "]", "{": "}"}
        for match in token.finditer(script):
            item = match.group()
            if len(item) > 1:
                continue
            if item in closing:
                stack.append(closing[item])
            else:
                self.assertTrue(stack, match.start())
                self.assertEqual(stack.pop(), item, match.start())
        self.assertFalse(stack)

    def test_budget(self) -> None:
        data = payload("budget")["data"]
        self.assertEqual(next(iter(data["presets"])), "balanced")
        self.assertEqual(data["frontier"], ["Balanced"])
        for key, caps, expected in (("balanced", (6, 6), ["Balanced"]),
                                    ("balanced", (3, 9), ["Fast"]),
                                    ("balanced", (9, 3), ["Small"]),
                                    ("quality", (6, 6, 3), ["Service", "Spare"])):
            target, rows = data["presets"][key]
            fits = [name for name, row in rows.items() if all(a <= b for a, b in zip(row, caps, strict=True))]
            self.assertEqual(fits, expected)
            for name, row in rows.items():
                ratio = rating.chebyshev(tuple(map(Q, row)), tuple(map(Q, caps)), (Q(0),) * len(caps))
                self.assertEqual(ratio <= 1, name in expected)
                if key == "balanced" and list(caps) == target:
                    self.assertEqual(Q(data["ratios"][name]), ratio)
        html = labs.playground_html("budget")
        self.assertIn("data-gamma-row hidden", html)
        self.assertIn("data-placing", labs.LAB_STYLE)
        self.assertIn("data-signature-note hidden", html)
        self.assertIn('data-receiver="3x9"', html)
        self.assertIn('data-receiver="9x3"', html)
        self.assertIn("touch-action:pan-y", labs.LAB_STYLE)
        self.assertIn('data-factor min="1" max="64"', labs.playground_html("scaling"))

    def test_grid(self) -> None:
        issues = payload("loupe")["data"]
        gaps = {"148": Q(1, 10**18), "3741": Q(2272), "tolerance": Q(1, 10**17), "collision": Q(1, 10**17)}
        self.assertEqual(issues.keys(), gaps.keys())
        for issue, item in issues.items():
            a, b = map(rating.exact, item["values"])
            self.assertEqual(abs(a - b), gaps[issue])
            self.assertEqual(rating.exact(item["gap"]), gaps[issue])
            for value, snapped in zip((a, b), item["rounded"], strict=True):
                self.assertEqual(rating.exact(snapped), Q.from_float(float(value)))

    def test_attribution(self) -> None:
        data = payload("waterfall")["data"]
        states = tuple(((Q(a),), (Q(b),)) for a, b in data["levels"])
        result = rating.attribute(states, 0)
        self.assertEqual(data["deltas"], [[g[0][0], g[1][0]] for g in
                                         (result.model, result.structure, result.point, result.realization)])
        self.assertEqual(data["deltas"], [[1, 1], [2, 4], [1, 0], [1, 2]])

    def test_findings(self) -> None:
        data = payload("auditor")["data"]
        self.assertEqual(set(data["samples"]), set("ecdsafail shrincs recursion hermite pir".split()))
        for key, sample in data["samples"].items():
            findings = rating.audit_yukon_manifest(sample).findings
            self.assertTrue(findings, key)
            self.assertEqual([f["code"] for f in data["audits"][key]], [f.code for f in findings])
            self.assertEqual([f["path"] for f in data["audits"][key]], [f.path for f in findings])
