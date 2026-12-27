# SPDX-License-Identifier: MIT-0
import json
import subprocess
import sys
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path
from typing import Any

from how_to_rate import audit_yukon_manifest, cases

Manifest = dict[str, Any]


def pareto(name: str, *names: str) -> Manifest:
    return {"name": name, "mode": "pareto", "direction": "-",
            "objectives": [{"name": n, "direction": "-"} for n in names]}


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
        signature, commitment, recursion, lattice, pir = profiles()

        def codes(data: Manifest) -> list[str]:
            return [finding.code for finding in audit_yukon_manifest(data).findings]

        self.assertEqual(codes(signature), ["CLIFF_RISK", "KEY_UNSCORED", "SINGLE_POINT"])
        self.assertEqual(len(audit_yukon_manifest(commitment).tracks), 6)
        self.assertEqual(codes(commitment), ["SINGLE_POINT", "VERIFIER_UNSCORED", "VERIFIER_UNSCORED"] * 3)
        timed = ["HARDWARE_TIME", "PRECISION_RISK", "REDUNDANT_IF_EXACT", "VERIFIER_UNSCORED"]
        self.assertEqual(codes(recursion), timed * 2)
        del recursion["tracks"][0]["hardware"]
        self.assertEqual(codes(recursion), timed[1:] + timed)
        self.assertEqual(codes(pir), ["POLICY_CONTEXT", "PRECISION_RISK"])
        self.assertEqual(codes(lattice), ["INDEX_RANGE", "PRECISION_RISK"])
        result = audit_yukon_manifest(lattice)
        self.assertEqual(result.tracks, ("dim-${index}",))
        self.assertEqual(result.findings[0].path, "/indexedTracks/index")
        for token in ("2", "1024", "metrics.n"):
            self.assertIn(token, result.findings[0].detail)
        self.assertEqual(result.findings[1].path, "/indexedTracks/trackTemplate/objectives")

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
            for data in profiles():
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
            ("shrincs.golf", "79e069af35c6cc7b8ed2ebdb166ee297db099754"),
            ("commit.golf", "f86a4e12660e10b0256fd06587d6244048e03524"),
            ("recursion.fast", "58c98d9ae4a8b44c6fe79f7a75d7cfe06b75bc13"),
            ("hermite-svp", "f07becf105b498dd398432d0f7c419c0ffa5da71"),
            ("doubly-efficient-pir", "f21931ad5a240929bf973f0102e9ad9b93a38e26"),
        ]
        self.assertEqual([(c.name, c.revision) for c in cases()], expected)
        self.assertTrue(all(c.captured == "2026-12-27T10:14:16Z" for c in cases()))
        self.assertEqual(cli("cases").stdout, json.dumps([asdict(c) for c in cases()],
                         ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    unittest.main()
