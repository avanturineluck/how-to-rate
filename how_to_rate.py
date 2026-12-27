# SPDX-License-Identifier: MIT-0
"""Exact comparisons of eligible observations and offline score inspection."""

import argparse
import json
import re
import sys
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from enum import Enum
from fractions import Fraction
from pathlib import Path
from typing import NoReturn

Q = Fraction
Vec = tuple[Q, ...]
Grid = tuple[Vec, ...]
Fields = tuple[tuple[str, str], ...]


class Direction(str, Enum):
    MIN = "MIN"
    MAX = "MAX"


class Relation(str, Enum):
    MODEL_SHIFT_CONFOUND = "MODEL_SHIFT_CONFOUND"
    DOMINATES = "DOMINATES"
    DOMINATED = "DOMINATED"
    INCOMPARABLE = "INCOMPARABLE"
    EQUIVALENT = "EQUIVALENT"


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _identifier(value: object) -> str:
    if isinstance(value, str) and value and value == value.strip():
        return value
    raise ValueError("expected a trimmed nonempty identifier")


def _fields(items: Fields, required: str) -> dict[str, str]:
    _require(isinstance(items, tuple), "expected field tuple")
    result: dict[str, str] = {}
    for pair in items:
        _require(isinstance(pair, tuple) and len(pair) == 2, "invalid field pair")
        key, value = pair
        _identifier(key)
        _identifier(value)
        _require(key not in result and value.casefold() != "unknown", "duplicate or unknown field")
        result[key] = value
    _require(list(result) == sorted(result) and set(required.split()) <= result.keys(),
             "unordered or incomplete fields")
    return result


@dataclass(frozen=True)
class Contract:
    task: str
    environments: Fields
    guarantees: Fields
    conventions: Fields
    floor: Q | None

    def __post_init__(self) -> None:
        _identifier(self.task)
        _fields(self.environments, "workload users lifetime state inputs")
        security = _fields(self.guarantees, "correctness security resources evidence")["security"]
        _fields(self.conventions, "oracle counter cache tariff hardware sampling")
        if self.floor is None:
            _require(security.casefold() == "na" or "nonlinear" in security.lower().replace("-", ""),
                     "specify a nonlinear ceiling or na")
        else:
            _require(security.casefold() != "na", "security required for a floor")
            _require(isinstance(self.floor, Q) and self.floor > 0, "positive floor required")


@dataclass(frozen=True)
class Axis:
    name: str
    unit: str
    direction: Direction
    statistic: str

    def __post_init__(self) -> None:
        for label in (self.name, self.unit, self.statistic):
            _identifier(label)
        _require(isinstance(self.direction, Direction), "invalid direction")


def _vector(row: Vec, width: int) -> None:
    _require(isinstance(row, tuple) and len(row) == width > 0
             and all(isinstance(cell, Q) for cell in row), "invalid rational vector")


def _grid(values: Grid, rows: int, width: int) -> None:
    _require(isinstance(values, tuple) and len(values) == rows > 0, "invalid grid")
    for row in values:
        _vector(row, width)


@dataclass(frozen=True)
class Entry:
    contract: Contract
    panel: tuple[str, ...]
    axes: tuple[Axis, ...]
    values: Grid

    def __post_init__(self) -> None:
        _require(isinstance(self.contract, Contract), "missing contract")
        _require(isinstance(self.panel, tuple) and isinstance(self.axes, tuple) and bool(self.axes)
                 and all(isinstance(axis, Axis) for axis in self.axes), "invalid panel or axes")
        _require(len({_identifier(p) for p in self.panel}) == len(self.panel)
                 and len({a.name for a in self.axes}) == len(self.axes), "duplicate label")
        _grid(self.values, len(self.panel), len(self.axes))


@dataclass(frozen=True)
class Attribution:
    model: Grid
    structure: Grid
    point: Grid
    realization: Grid


@dataclass(frozen=True)
class Finding:
    track: str
    code: str
    path: str
    detail: str


@dataclass(frozen=True)
class Audit:
    version: int
    name: str
    tracks: tuple[str, ...]
    findings: tuple[Finding, ...]


class Concept(str, Enum):
    STRUCTURAL_INVENTION = "STRUCTURAL_INVENTION"
    MODEL_FIDELITY = "MODEL_FIDELITY"
    PROOF_COMPOSABILITY = "PROOF_COMPOSABILITY"
    REGIME_TRADEOFF = "REGIME_TRADEOFF"
    SCALING_COHERENCE = "SCALING_COHERENCE"
    REALIZATION_CRAFT = "REALIZATION_CRAFT"


@dataclass(frozen=True)
class ConceptGuide:
    concept: Concept
    title: str
    question: str
    evidence: str


def concepts() -> tuple[ConceptGuide, ...]:
    return (
        ConceptGuide(Concept.STRUCTURAL_INVENTION, "Structural and algebraic invention",
                     "Which saving survives a change of implementation?",
                     "A family of work bounds and matched baselines"),
        ConceptGuide(Concept.MODEL_FIDELITY, "Model fidelity and security-boundary integrity",
                     "Which guarantees and charges travel with the result?",
                     "Paired contract cards and a scope statement"),
        ConceptGuide(Concept.PROOF_COMPOSABILITY, "Composable proof architecture",
                     "What can a second proof import unchanged?",
                     "A statement, its dependencies and an artifact link"),
        ConceptGuide(Concept.REGIME_TRADEOFF, "Multi-regime trade-off mastery",
                     "Which consumer would choose each point?",
                     "An exact frontier and declared budgets"),
        ConceptGuide(Concept.SCALING_COHERENCE, "Asymptotic-to-finite scaling coherence",
                     "Where does the growth claim become useful?",
                     "A bound and a finite panel with units"),
        ConceptGuide(Concept.REALIZATION_CRAFT, "Systems and hardware realization craft",
                     "What changed on the same machine at fixed abstract work?",
                     "Matched runs and a resource breakdown"),
    )


@dataclass(frozen=True)
class Case:
    name: str
    captured: str
    revision: str
    sources: tuple[str, ...]
    observation: str
    limitation: str
    recommendation: str
    concepts: tuple[Concept, ...] = ()


def exact(value: int | str | Q) -> Q:
    if isinstance(value, Q):
        return value
    if isinstance(value, int) and not isinstance(value, bool):
        return Q(value)
    if isinstance(value, str) and re.fullmatch(r"[+-]?[0-9]+(?:/[0-9]+|\.[0-9]+)?", value):
        try:
            return Q(value)
        except ZeroDivisionError as error:
            raise ValueError("zero denominator") from error
    raise ValueError("expected an exact decimal, integer or fraction")


def compare(left: Entry, right: Entry) -> Relation:
    if left.contract != right.contract:
        return Relation.MODEL_SHIFT_CONFOUND
    _require(left.panel == right.panel and left.axes == right.axes, "different panels or axes")
    better = worse = False
    for row, other in zip(left.values, right.values):
        for axis, a, b in zip(left.axes, row, other):
            if axis.direction == Direction.MAX:
                a, b = b, a
            better |= a < b
            worse |= a > b
    if better:
        return Relation.INCOMPARABLE if worse else Relation.DOMINATES
    return Relation.DOMINATED if worse else Relation.EQUIVALENT


def frontier(entries: Sequence[Entry], ceilings: Grid | None = None) -> tuple[Entry, ...]:
    """Keep feasible, undominated occurrences in input order."""
    items = tuple(entries)
    _require(bool(items), "empty frontier input")
    _require(all(isinstance(e, Entry) for e in items), "expected Entry")
    first = items[0]
    panel, axes = first.panel, first.axes
    for e in items[1:]:
        _require(e.contract == first.contract, "different contracts")
        _require(e.panel == panel and e.axes == axes, "different panels or axes")
    if ceilings is not None:
        _grid(ceilings, len(panel), len(axes))
        items = tuple(e for e in items if all(
            (v <= limit if axis.direction == Direction.MIN else v >= limit)
            for row, bounds in zip(e.values, ceilings)
            for axis, v, limit in zip(axes, row, bounds)
        ))
    return tuple(e for e in items if not any(
        compare(e, other) == Relation.DOMINATED for other in items
    ))


def linear(x: Vec, weights: Vec) -> Q:
    _require(isinstance(x, tuple), "invalid vector")
    _vector(x, len(x))
    _vector(weights, len(x))
    _require(all(w > 0 for w in weights), "positive weights required")
    return sum((a * w for a, w in zip(x, weights)), Q(0))


def product(x: Vec, powers: tuple[int, ...]) -> Q:
    _require(isinstance(x, tuple), "invalid vector")
    _vector(x, len(x))
    _require(isinstance(powers, tuple) and len(powers) == len(x), "unaligned powers")
    result = Q(1)
    for base, power in zip(x, powers):
        _require(base > 0 and type(power) is int and power > 0, "positive bases and powers required")
        result *= Q(base.numerator ** power, base.denominator ** power)
    return result


def chebyshev(x: Vec, target: Vec, ideal: Vec) -> Q:
    _require(isinstance(x, tuple), "invalid vector")
    for row in (x, target, ideal):
        _vector(row, len(x))
    _require(all(z < min(a, t) for a, t, z in zip(x, target, ideal)), "invalid ideal")
    return max((a - z) / (t - z) for a, t, z in zip(x, target, ideal))


def slack(cost: Q, budget: Q) -> Q:
    _vector((cost, budget), 2)
    _require(cost >= 0 and budget > 0, "invalid cost or budget")
    return (budget - cost) / budget


def attribute(states: tuple[Grid, ...], target_index: int) -> Attribution:
    _require(isinstance(states, tuple) and len(states) == 5, "five states required")
    first = states[0]
    _require(isinstance(first, tuple) and len(first) >= 2 and isinstance(first[0], tuple)
             and type(target_index) is int and 0 <= target_index < len(first), "invalid panel or target")
    for grid in states:
        _grid(grid, len(first), len(first[0]))
    for i, row in enumerate(states[2]):
        _require(i == target_index or row == states[3][i], "off-target change")

    def change(a: Grid, b: Grid) -> Grid:
        return tuple(tuple(x - y for x, y in zip(u, v)) for u, v in zip(a, b))

    a, b, c, d, e = states
    return Attribution(change(a, b), change(b, c), change(c, d), change(d, e))

def _object(value: object) -> Mapping[str, object]:
    if not isinstance(value, Mapping) or any(not isinstance(k, str) for k in value):
        raise ValueError("expected object")
    return value


def _array(value: object) -> list[Mapping[str, object]]:
    if not isinstance(value, list) or not value:
        raise ValueError("expected nonempty array")
    return [_object(item) for item in value]


def _direction(item: Mapping[str, object]) -> str:
    sign = _identifier(item.get("direction"))
    _require(sign in ("+", "-"), "invalid direction")
    return sign


def _text(item: Mapping[str, object], key: str) -> str:
    value = item.get(key, "")
    if isinstance(value, str):
        return value
    raise ValueError(f"invalid {key}")


def _inspect(name: str, track: str, item: Mapping[str, object], root: str,
             index_detail: str | None) -> list[Finding]:
    mode = item.get("mode", "scalar")
    description = _text(item, "description")
    hardware = _text(item, "hardware")
    names: list[str] = []
    minimizing = True
    if mode == "scalar":
        _direction(item)
        _require("objectives" not in item, "unexpected objectives")
    elif mode == "pareto":
        if "direction" in item:
            _direction(item)
        for objective in _array(item.get("objectives")):
            names.append(_identifier(objective.get("name")))
            if _direction(objective) != "-":
                minimizing = False
        _require(len(set(names)) == len(names), "duplicate objective")
    else:
        raise ValueError("invalid mode")

    scoring = _object(_object(item.get("paretoPolicies", {})).get("scoring", {}))
    version = _text(scoring, "version")
    found: list[Finding] = []

    def add(code: str, field: str, detail: str) -> None:
        found.append(Finding(track, code, f"{root}/{field}", detail))

    signature = name == "shrincspl.us" and track == "full"
    operation = False
    if root == "" and mode == "scalar":
        normalized = " ".join(description.casefold().split())
        product_named = "qubit-toffoli product" in normalized
        operation = "adds a quantum elliptic curve point to a classical elliptic curve point" in normalized
        if product_named:
            add("PRODUCT_SCALAR", "description", "The product combines two costs. Retain both coordinates.")
        if operation:
            add("SINGLE_POINT", "description", "One operation is described. Check workload coverage.")
        if product_named and operation and "depth" not in normalized:
            add("UNSCORED_DIMENSION", "description",
                "The description names no separate depth objective. Check the full rules.")
    if index_detail is not None:
        found.append(Finding(track, "INDEX_RANGE", "/indexedTracks/index", index_detail))
    elif ("128 leaves" in description or signature) and not operation:
        add("SINGLE_POINT", "description", "One workload is named. Check additional points before extrapolating.")
    if signature and not names and "signature bytes" in description and "key bytes" not in description:
        add("KEY_UNSCORED", "description", "Signature bytes omit key bytes here. Report key size separately.")
    if "breaking ties" in description and "ceilings" in description:
        add("CLIFF_RISK", "description", "Tie breaking under ceilings may limit changes. Check remaining slack.")
    timing = ["score", "prover_time_s", "proof_size_bytes"]
    scalar = not names and "commitment cycles + opening cycles" in description and "opening-proof bytes" in description
    if name in ("commit-golf", "recursion-fast") and (
        scalar or (minimizing and names in (["proverCycles", "proofBytes"], timing))
    ):
        add("VERIFIER_UNSCORED", "objectives" if names else "description",
            "The named prover view omits verification. Publish verifier work alongside it.")
    if minimizing and names == timing and "their product" in description:
        add("REDUNDANT_IF_EXACT", "objectives", "Check whether score exactly multiplies both costs before dropping it.")
    if hardware.strip() and "prover_time_s" in names:
        add("HARDWARE_TIME", "hardware", "Prover time uses specified hardware. Check timing distributions there.")
    if names == ["W", "S", "gamma"] or "prover_time_s" in names or "probe_growth" in names:
        add("PRECISION_RISK", "objectives", f"Inspect exact payloads for {', '.join(names)} for possible ties.")
    if "probe_growth" in names and version == "pir-server-work-v1":
        add("POLICY_CONTEXT", "paretoPolicies/scoring/version",
            "Check pir-server-work-v1 bounds and admission evidence before interpreting probe_growth.")
    return sorted(found, key=lambda finding: finding.code)


def audit_yukon_manifest(manifest: Mapping[str, object]) -> Audit:
    data = _object(manifest)
    name = _identifier(data.get("name"))
    version = data.get("schemaVersion")
    if type(version) is not int:
        raise ValueError("integer schemaVersion required")
    tracks: list[str] = []
    findings: list[Finding] = []
    if version == 1 and "tracks" not in data and "indexedTracks" not in data:
        tracks.append(name)
        findings.extend(_inspect(name, name, data, "", None))
    elif version == 2 and "indexedTracks" not in data:
        for i, item in enumerate(_array(data.get("tracks"))):
            track = _identifier(item.get("name"))
            _require(track not in tracks, "duplicate track")
            tracks.append(track)
            findings.extend(_inspect(name, track, item, f"/tracks/{i}", None))
    elif version == 3 and "tracks" not in data:
        layout = _object(data.get("indexedTracks"))
        bounds = _object(layout.get("index"))
        low, high = bounds.get("min"), bounds.get("max")
        _require(type(low) is int and type(high) is int and 0 < low <= high, "invalid index")
        field = _identifier(bounds.get("resultField"))
        track = _identifier(layout.get("nameTemplate"))
        _require(track.count("${index}") == 1, "invalid template")
        tracks.append(track)
        detail = f"Index {low} through {high} uses {field}. Check each cutoff independently."
        findings.extend(_inspect(name, track, _object(layout.get("trackTemplate")),
                                 "/indexedTracks/trackTemplate", detail))
    else:
        raise ValueError("unsupported or mixed layout")
    return Audit(version, name, tuple(tracks), tuple(findings))


def cases() -> tuple[Case, ...]:
    later = "2026-12-27T11:52:46Z"
    captured = "2026-12-27T10:14:16Z"
    return (
        Case("shrincs.golf", captured, "79e069af35c6cc7b8ed2ebdb166ee297db099754",
             ("shrincs.golf.benchmark.json", "shrincs.golf.RULES.md", "shrincs.golf.issue-630.json",
              "shrincs.golf.issue-861.json", "shrincs-bip.README.md", "shrincs-bip.SHRINCS.md",
              "shrincs-bip.shrincs.py"),
             "The stateless single-user classical contract has a 16-byte key, lifetime 2^40 and shared "
             "Q/2^127 ceiling. Signature bytes S precede image bytes. For verification, 4121S−5024N "
             "vanishes at S = 5024 and N = 4121. Track 200S−C separately from signing tails.",
             "The boundary is arithmetic. #861 raises unverified accounting concerns about another revision. #630 discusses a per-key pk_seed "
             "draft. SHRINCS/shrincs-bip f1af5a76edaec3dc7330bad2a237c08b0f78fc1b captured "
             "2026-12-27T11:52:46Z is experimental. A 48-byte random input yields three 16-byte seeds. "
             "The separate 48-byte public key joins pk_seed and the stateless and stateful roots. "
             "T_sl pads pk_seed with 48 zero bytes. "
             "Reusing a SHA-256 midstate requires matching prefixes. The benchmark charges the full input.",
             "Publish separate contract cards with key size and query accounting.",
             concepts=(Concept.MODEL_FIDELITY, Concept.REGIME_TRADEOFF, Concept.REALIZATION_CRAFT)),
        Case("commit.golf", captured, "f86a4e12660e10b0256fd06587d6244048e03524",
             ("commit.golf.benchmark.json", "commit.golf.RULES.md", "commit.golf.issue-72.json"),
             "With a 32-byte commitment and 120-bit binding and hiding targets, 128 openings among 2^24 leaves of 2048 bits, worst-case honest commitment plus opening "
             "cycles and proof bytes trade off at synthetic (2,6) and (3,4), both scoring 12. "
             "Permutation cost rises from 8 to 30 cycles. Compression stays at 8 but input grows "
             "from 64 to 96 bytes in the last variant.",
             "The launch checklist #72 cannot establish promotion behavior.",
             "Publish each tariff’s frontier, checking work and storage separately.",
             concepts=(Concept.STRUCTURAL_INVENTION, Concept.REGIME_TRADEOFF, Concept.SCALING_COHERENCE)),
        Case("recursion.fast", captured, "58c98d9ae4a8b44c6fe79f7a75d7cfe06b75bc13",
             ("recursion.fast.benchmark.json", "recursion.fast.issue-362.json"),
             "Both r7a.2xlarge tracks list score, prover_time_s and proof_size_bytes. An exact consistent "
             "product adds no ordering information. Final and maximum proof sizes differ in scope.",
             "The alloc_zeroed warning in #362 leaves diagnosis and measured savings open.",
             "Retain intermediate caps and measure verification work and timing distributions in controlled runs.",
             concepts=(Concept.PROOF_COMPOSABILITY, Concept.REGIME_TRADEOFF, Concept.REALIZATION_CRAFT)),
        Case("hermite-svp", captured, "f07becf105b498dd398432d0f7c419c0ffa5da71",
             ("hermite-svp.benchmark.json", "hermite-svp.issue-148.json", "hermite-svp.issue-3741.json"),
             "Each cutoff from 2 to 1024 covers dimensions from 1 through that cutoff. At cutoff 2 and W = 16, (2880,262144 + 2/10^18) and (2888,262144 + 1/10^18) trade off. "
             "Shared gamma 262144.00000000006 favors the first. For (1 + 1/10^17,1/2) versus "
             "(1 + 2/10^17,3/4), emitted tolerance 1.0000000000000002 favors the second. "
             "131548924696047410/10^17 and 131548924696047411/10^17 both emit 1.3154892469604742. "
             "#3741 reports 56392931679990097728 cycles versus 56392931679990100000, differing by 2272. "
             "Binary64 loses consecutive coverage above 2^53. Decimal 1.249 equals 1249/1000.",
             "#148 covers local verifier fixtures only. Hosted ranking remains unverified.",
             "Keep exact fields within each cutoff and independently check summaries.",
             concepts=(Concept.PROOF_COMPOSABILITY, Concept.SCALING_COHERENCE)),
        Case("doubly-efficient-pir", captured, "f21931ad5a240929bf973f0102e9ad9b93a38e26",
             ("doubly-efficient-pir.benchmark.json", "doubly-efficient-pir.rules.md"),
             "Perfect correctness, single-server information-theoretic privacy and a stateless client apply. "
             "Under pir-server-work-v1, probe_growth selects total online bit-work U at index 4 of "
             "T,S,C,P,U,L across two noncolluding servers after acceptance. Constant and log³ n "
             "both have exponent zero under limsup log₂(max(2,B(n)))/log₂ n.",
             "A growth index cannot predict a crossover. Admission and provisional mathematical assessment provide distinct evidence.",
             "Publish full bounds, probe counts and provenance with correctness and privacy guarantees.",
             concepts=(Concept.STRUCTURAL_INVENTION, Concept.SCALING_COHERENCE)),
        Case("ecdsafail-challenge", later, "a47300a2c2b9618daa705750b71ee862a2ee2961",
             ("ecdsafail-challenge.benchmark.json", "ecdsafail-challenge.README.md"),
             "The root manifest names a qubit–Toffoli product for a reversible point-addition task.",
             "The product alone does not display peak width and Toffoli count separately.",
             "Retain both reported coordinates beside the score.",
             concepts=(Concept.REGIME_TRADEOFF,)),
        Case("consensus-fast-public", later, "4324f3d69b5fc155594e0782e3b9340a6e58491a",
             ("consensus-fast-public.benchmark.json", "consensus-fast-public.README.md", "consensus-fast-public.RULES.md"),
             "The full track uses synthetic one-shot agreement latency at seven nodes over all 21 faulty pairs with four behavior weights of 40/20/20/20.",
             "The frozen profile does not estimate production-network latency.",
             "Report each behavior beside the aggregate and distinguish the certificate scope from the simulated panel.",
             concepts=(Concept.MODEL_FIDELITY, Concept.PROOF_COMPOSABILITY, Concept.REGIME_TRADEOFF, Concept.SCALING_COHERENCE)),
    )


def self_check() -> None:
    def fields(keys: str) -> Fields:
        return tuple(sorted((k, "na") for k in keys.split()))

    contract = Contract("example", fields("workload users lifetime state inputs"),
                        fields("correctness security resources evidence"),
                        fields("oracle counter cache tariff hardware sampling"), None)
    axes = (Axis("cost", "cycles", Direction.MIN, "maximum"),)
    left = Entry(contract, ("a",), axes, ((exact("2/4"),),))
    right = Entry(contract, ("a",), axes, ((exact("0.6"),),))
    _require(compare(left, right) == Relation.DOMINATES, "comparison failed")
    costs = axes + (Axis("loss", "points", Direction.MIN, "maximum"),)
    cheap = Entry(contract, left.panel, costs, ((Q(1), Q(9)),))
    balanced = Entry(contract, left.panel, costs, ((Q(3), Q(3)),))
    bids = (cheap, balanced)
    _require(frontier(bids) == bids and frontier(bids, ((Q(3), Q(3)),)) == (balanced,),
             "frontier failed")
    states = tuple(((Q(a),), (Q(b),)) for a, b in ((10, 20), (9, 19), (7, 15), (6, 15), (5, 13)))
    _require(attribute(states, 0).point == ((Q(1),), (Q(0),)), "attribution failed")
    item = {"name": "full", "direction": "-"}
    simple = audit_yukon_manifest({"schemaVersion": 2, "name": "shrincspl.us", "tracks": [item]})
    indexed = audit_yukon_manifest({"schemaVersion": 3, "name": "example", "indexedTracks": {
        "index": {"min": 2, "max": 1024, "resultField": "metrics.n"},
        "nameTemplate": "dim-${index}", "trackTemplate": item}})
    _require(simple.findings[0].code == "SINGLE_POINT" and indexed.findings[0].code == "INDEX_RANGE",
             "audit failed")
    root = audit_yukon_manifest({"schemaVersion": 1, "name": "sample", "direction": "-"})
    _require((root.version, root.tracks, root.findings) == (1, ("sample",), ()), "root audit failed")
    _require(len(concepts()) == 6, "concept count failed")
    _require(len(cases()) == 7, "case count failed")


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(pairs)
    _require(len(result) == len(pairs), "duplicate JSON key")
    return result


def _invalid(token: str) -> NoReturn:
    raise ValueError(f"invalid number {token}")


def _encode(value: object) -> object:
    if isinstance(value, Q):
        return f"{value.numerator}/{value.denominator}"
    if isinstance(value, (Case, ConceptGuide, Audit)):
        return asdict(value)
    raise TypeError("unsupported JSON value")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="how-to-rate")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("audit").add_argument("path")
    commands.add_parser("cases")
    commands.add_parser("concepts")
    commands.add_parser("self-check")
    try:
        args = parser.parse_args(argv)
    except SystemExit as error:
        return 0 if error.code == 0 else 2
    result: object
    try:
        if args.command == "audit":
            raw = sys.stdin.buffer.read() if args.path == "-" else Path(args.path).read_bytes()
            payload = json.loads(raw.decode("utf-8"), parse_float=Q, parse_constant=_invalid,
                                 object_pairs_hook=_unique)
            result = audit_yukon_manifest(_object(payload))
        elif args.command == "cases":
            result = cases()
        elif args.command == "concepts":
            result = concepts()
        else:
            self_check()
            result = {"ok": True}
        line = json.dumps(result, default=_encode, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False)
        sys.stdout.buffer.write((line + "\n").encode("utf-8"))
    except Exception as error:
        print(f"how-to-rate: {error}", file=sys.stderr)
        return 1 if args.command == "self-check" else 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
