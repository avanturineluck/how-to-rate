# SPDX-License-Identifier: MIT-0
import json
import subprocess
import sys
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path
from typing import Any

from how_to_rate import (
    Axis, Case, Concept, Contract, Direction, Entry, Fields, Q, Vec, audit_yukon_manifest, cases,
    chebyshev, concepts, exact, frontier,
)

Manifest = dict[str, Any]


def pareto(name: str, *names: str) -> Manifest:
    return {"name": name, "mode": "pareto", "direction": "-",
            "objectives": [{"name": n, "direction": "-"} for n in names]}


ROOT_CASE: Manifest = {
    "schemaVersion": 1, "name": "ecadd-challenge-test", "direction": "-",
    "description": "Optimize the qubit-toffoli product for a reversible circuit that adds a quantum "
                   "elliptic curve point to a classical elliptic curve point.",
}
CONSENSUS: Manifest = {"schemaVersion": 2, "name": "consensus-fast",
                       "tracks": [{"name": "full", "direction": "-", "description": "Synthetic agreement latency"}]}


def profiles() -> list[Manifest]:
    tracks: list[Manifest] = []
    for stem in ("base", "64", "96"):
        tracks.append({"name": stem, "direction": "-",
                       "description": "commitment cycles + opening cycles, opening-proof bytes for 128 leaves"})
        tracks.append(pareto(stem + "-front", "proverCycles", "proofBytes"))
    signature = {"name": "full", "direction": "-",
                 "description": "signature bytes, breaking ties under ceilings"}
    recursion = [dict(pareto(n, "score", "prover_time_s", "proof_size_bytes"),
                      hardware="r7a.2xlarge", description="their product") for n in ("final", "max")]
    pir = pareto("main", "probe_growth")
    pir["paretoPolicies"] = {"scoring": {"version": "pir-server-work-v1"}}
    return [
        {"schemaVersion": 2, "name": "shrincspl.us", "tracks": [signature]},
        {"schemaVersion": 2, "name": "commit-golf", "tracks": tracks},
        {"schemaVersion": 2, "name": "recursion-fast", "tracks": recursion},
        {"schemaVersion": 3, "name": "hermite-svp-pareto", "indexedTracks": {
            "index": {"min": 2, "max": 1024, "resultField": "metrics.n"},
            "nameTemplate": "dim-${index}", "trackTemplate": pareto("cutoff", "W", "S", "gamma")}},
        {"schemaVersion": 2, "name": "doubly-efficient-pir", "tracks": [pir]},
    ]


def cli(*args: str, stdin: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-O", "-m", "how_to_rate", *args],
                          input=stdin, text=True, capture_output=True)


class Profiles(unittest.TestCase):
    def test_findings(self) -> None:
        self.assertEqual(tuple(audit_yukon_manifest(m).version for m in profiles()[:5]), (2, 2, 2, 3, 2))
        signature, commitment, recursion, lattice, pir = profiles()

        def codes(data: Manifest) -> list[str]:
            return [finding.code for finding in audit_yukon_manifest(data).findings]

        self.assertEqual(codes(signature), ["CLIFF_RISK", "KEY_UNSCORED", "SINGLE_POINT"])
        self.assertEqual(len(audit_yukon_manifest(commitment).tracks), 6)
        self.assertEqual(codes(commitment), ["SINGLE_POINT", "VERIFIER_UNSCORED", "VERIFIER_UNSCORED"] * 3)
        timed = ["HARDWARE_TIME", "PRECISION_RISK", "REDUNDANT_IF_EXACT", "VERIFIER_UNSCORED"]
        self.assertEqual(codes(recursion), timed * 2)
        recursion["tracks"][0]["hardware"] = " \t"
        self.assertEqual(codes(recursion), timed[1:] + timed)
        self.assertEqual(codes(pir), ["POLICY_CONTEXT", "PRECISION_RISK"])
        self.assertEqual(codes(lattice), ["INDEX_RANGE", "PRECISION_RISK"])
        template = lattice["indexedTracks"]["trackTemplate"]
        del template["direction"]
        result = audit_yukon_manifest(lattice)
        self.assertEqual(codes(lattice), ["INDEX_RANGE", "PRECISION_RISK"])
        del template["objectives"][0]["direction"]
        with self.assertRaises(ValueError):
            audit_yukon_manifest(lattice)
        self.assertEqual(result.tracks, ("dim-${index}",))
        self.assertEqual(result.findings[0].path, "/indexedTracks/index")
        for token in ("2", "1024", "metrics.n"):
            self.assertIn(token, result.findings[0].detail)
        self.assertEqual(result.findings[1].path, "/indexedTracks/trackTemplate/objectives")

    def test_root(self) -> None:
        result = audit_yukon_manifest(ROOT_CASE)
        self.assertEqual(result.version, 1)
        self.assertEqual(result.tracks, ("ecadd-challenge-test",))
        self.assertEqual([f.code for f in result.findings], ["PRODUCT_SCALAR", "SINGLE_POINT", "UNSCORED_DIMENSION"])
        self.assertEqual([f.path for f in result.findings], ["/description"] * 3)
        self.assertEqual([f.track for f in result.findings], [result.name] * 3)
        minimal: Manifest = {"schemaVersion": 1, "name": "sample", "direction": "-"}
        self.assertFalse(audit_yukon_manifest(minimal).findings)
        for description in ("", "unrelated"):
            self.assertFalse(audit_yukon_manifest(dict(minimal, description=description)).findings)
        text = ROOT_CASE["description"].upper().replace(" ", " \n")
        self.assertEqual(audit_yukon_manifest(dict(ROOT_CASE, description=text)), result)
        deeper = dict(ROOT_CASE, description=text + " DEPTH")
        self.assertEqual(audit_yukon_manifest(deeper).findings, result.findings[:2])
        self.assertEqual(audit_yukon_manifest(dict(ROOT_CASE, description=text + " 128 leaves")), result)
        consensus = audit_yukon_manifest(CONSENSUS)
        self.assertEqual(consensus.tracks, ("full",))
        self.assertFalse(consensus.findings)

    def test_consumer_replays(self) -> None:
        def fields(keys: str) -> Fields:
            return tuple(sorted((key, "na") for key in keys.split()))

        def vector(text: str) -> Vec:
            return tuple(exact(cell) for cell in text.split())

        def replay(task: str, target: str, rows: tuple[str, ...], ratios: str,
                   unbounded: tuple[int, ...], bounded: tuple[int, ...]) -> None:
            limits = vector(target)
            ideal = (Q(0),) * len(limits)
            axes = tuple(Axis(name, "units", Direction.MIN, "maximum") for name in task.split())
            contract = Contract(task, fields("workload users lifetime state inputs"),
                                fields("correctness security resources evidence"),
                                fields("oracle counter cache tariff hardware sampling"), None)
            entries = tuple(Entry(contract, ("sample",), axes, (vector(row),)) for row in rows)
            self.assertEqual(frontier(entries), tuple(entries[i] for i in unbounded))
            self.assertEqual(frontier(entries, (limits,)), tuple(entries[i] for i in bounded))
            self.assertEqual(tuple(chebyshev(e.values[0], limits, ideal) for e in entries), vector(ratios))

        replay("work space loss", "6 6 3", ("1 1 30", "6 5 3", "5 6 2"), "10 1 1", (0, 1, 2), (1, 2))
        replay("cycles bytes", "6 6", ("2 9", "6 6", "9 2"), "3/2 1 3/2", (0, 1, 2), (1,))
        replay("cycles bytes", "3 9", ("2 9", "6 6", "9 2"), "1 2 3", (0, 1, 2), (0,))
        replay("cycles bytes", "9 3", ("2 9", "6 6", "9 2"), "3 2 1", (0, 1, 2), (2,))
        replay("operations width", "10 4", ("3 8", "8 4", "10 4"), "2 1 1", (0, 1), (1,))

    def test_bad_root(self) -> None:
        missing = ROOT_CASE.copy()
        del missing["direction"]
        data: Manifest
        for data in (missing, dict(ROOT_CASE, tracks=None), dict(ROOT_CASE, indexedTracks=None),
                     dict(ROOT_CASE, tracks=[], indexedTracks={}), dict(ROOT_CASE, schemaVersion=True),
                     dict(ROOT_CASE, schemaVersion=1.0), dict(ROOT_CASE, description=3),
                     dict(ROOT_CASE, objectives=[])):
            with self.assertRaises(ValueError):
                audit_yukon_manifest(data)
            failure = cli("audit", "-", stdin=json.dumps(data))
            self.assertEqual(failure.returncode, 2)
            self.assertTrue(failure.stderr)
            self.assertFalse(failure.stdout)

    def test_invalid(self) -> None:
        signature, commitment, recursion, lattice, pir = profiles()
        lattice["indexedTracks"]["index"]["min"] = 1025
        commitment["tracks"][1]["name"] = "base"
        recursion["tracks"][0]["objectives"][1]["name"] = "score"
        pir["tracks"][0]["objectives"] = []
        signature["tracks"][0]["direction"] = "min"
        data: dict[str, Any]
        for data in (signature, commitment, recursion, lattice, pir, dict(profiles()[0], indexedTracks={}),
                     dict(profiles()[0], schemaVersion=4), dict(profiles()[0], schemaVersion=True)):
            with self.assertRaises(ValueError):
                audit_yukon_manifest(data)

    def test_commands(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.json"
            self.assertEqual(cli("audit", str(path)).returncode, 2)
            for data in (*profiles(), ROOT_CASE, CONSENSUS):
                raw = json.dumps(data)
                path.write_text(raw, encoding="utf-8")
                result = cli("audit", "-", stdin=raw)
                self.assertEqual(result.returncode, 0, result.stderr)
                expected = json.dumps(asdict(audit_yukon_manifest(data)), sort_keys=True,
                                      ensure_ascii=False, separators=(",", ":")) + "\n"
                self.assertEqual(result.stdout, expected)
                self.assertEqual(cli("audit", str(path)).stdout, expected)
        for fragment in ('{"x":1,"x":2}', 'NaN', 'Infinity', '-Infinity'):
            raw = json.dumps(profiles()[0])[:-1] + ',"extension":' + fragment + '}'
            failure = cli("audit", "-", stdin=raw)
            self.assertEqual(failure.returncode, 2)
            self.assertTrue(failure.stderr)
            self.assertFalse(failure.stdout)
        self.assertEqual(cli("self-check").stdout, '{"ok":true}\n')
        self.assertEqual(cli("--help").returncode, 0)
        self.assertEqual(cli("audit").returncode, 2)

    def test_ledger(self) -> None:
        expected = [
            ("shrincs.golf", "79e069af35c6cc7b8ed2ebdb166ee297db099754", "2026-12-27T10:14:16Z"),
            ("commit.golf", "f86a4e12660e10b0256fd06587d6244048e03524", "2026-12-27T10:14:16Z"),
            ("recursion.fast", "58c98d9ae4a8b44c6fe79f7a75d7cfe06b75bc13", "2026-12-27T10:14:16Z"),
            ("hermite-svp", "f07becf105b498dd398432d0f7c419c0ffa5da71", "2026-12-27T10:14:16Z"),
            ("doubly-efficient-pir", "f21931ad5a240929bf973f0102e9ad9b93a38e26", "2026-12-27T10:14:16Z"),
            ("ecdsafail-challenge", "a47300a2c2b9618daa705750b71ee862a2ee2961", "2026-12-27T11:52:46Z"),
            ("consensus-fast-public", "4324f3d69b5fc155594e0782e3b9340a6e58491a", "2026-12-27T11:52:46Z"),
        ]
        records = cases()
        self.assertEqual([(c.name, c.revision, c.captured) for c in records], expected)
        self.assertEqual(Case("sample", "", "", (), "", "", "").concepts, ())
        self.assertEqual(tuple(c.concepts for c in records), (
            (Concept.MODEL_FIDELITY, Concept.REGIME_TRADEOFF, Concept.REALIZATION_CRAFT),
            (Concept.STRUCTURAL_INVENTION, Concept.REGIME_TRADEOFF, Concept.SCALING_COHERENCE),
            (Concept.PROOF_COMPOSABILITY, Concept.REGIME_TRADEOFF, Concept.REALIZATION_CRAFT),
            (Concept.PROOF_COMPOSABILITY, Concept.SCALING_COHERENCE),
            (Concept.STRUCTURAL_INVENTION, Concept.SCALING_COHERENCE),
            (Concept.REGIME_TRADEOFF,),
            (Concept.MODEL_FIDELITY, Concept.PROOF_COMPOSABILITY, Concept.REGIME_TRADEOFF, Concept.SCALING_COHERENCE),
        ))
        for case in records:
            self.assertTrue(all(isinstance(member, Concept) for member in case.concepts))
            self.assertEqual(case.sources[0], case.name + ".benchmark.json")
        self.assertEqual(records[0].sources[-3:], ("shrincs-bip.README.md", "shrincs-bip.SHRINCS.md",
                                                  "shrincs-bip.shrincs.py"))
        self.assertIn("f1af5a76edaec3dc7330bad2a237c08b0f78fc1b", records[0].limitation)
        self.assertIn("2026-12-27T11:52:46Z", records[0].limitation)
        self.assertEqual(records[5].sources[1:], ("ecdsafail-challenge.README.md",))
        self.assertEqual(records[6].sources[1:], ("consensus-fast-public.README.md", "consensus-fast-public.RULES.md"))

    def test_exports(self) -> None:
        outputs = {
            "cases": [asdict(c) for c in cases()],
            "concepts": [asdict(g) for g in concepts()],
        }
        for command, rows in outputs.items():
            result = cli(command)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")
            self.assertEqual(result.stdout, json.dumps(rows, ensure_ascii=False, sort_keys=True,
                                                       separators=(",", ":")) + "\n")
            for row in json.loads(result.stdout):
                if command == "concepts":
                    self.assertEqual(set(row), {"concept", "title", "question", "evidence"})
                    self.assertTrue(all(isinstance(value, str) for value in row.values()))
                else:
                    self.assertEqual(set(row), {"name", "captured", "revision", "sources", "observation",
                                                "limitation", "recommendation", "concepts"})
                    for key in ("sources", "concepts"):
                        self.assertIsInstance(row[key], list)
                        self.assertTrue(all(isinstance(value, str) for value in row[key]))
        failure = cli("concepts", "extra")
        self.assertEqual(failure.returncode, 2)
        self.assertFalse(failure.stdout)
        self.assertTrue(failure.stderr)


if __name__ == "__main__":
    unittest.main()
