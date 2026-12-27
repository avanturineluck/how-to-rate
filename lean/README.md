# HowToRate proofs

SPDX-License-Identifier: MIT-0

From this directory, use the preinstalled Lean 4.33.1 toolchain. The library imports only Init and its own modules. Lake supplies the package configuration.

```sh
lean --version
lake build HowToRate
lake env lean HowToRate.lean
```

The last command prints one report for each of the 24 theorems in the HowToRate namespace. Expect either no dependencies on axioms or a subset of `propext`, `Classical.choice` and `Quot.sound`.

## What the proofs assume

Compare eligible entries on the same ordered panel with aligned units and directions. Smaller losses are preferable. A guard checks key equality. The caller must encode the entire contract in that key. The abstract order permits an empty index type, while a benchmark needs observations.

Cross-products compare natural numbers with positive denominators. Clearing a common positive denominator preserves order. The collision examples model exact integers and leave the second coordinate intact. They make no claim about a particular rounding implementation.

For each cell, express all five losses in a common unit and clear rational denominators by the same positive factor. Subtract the later loss from the earlier loss. Positive differences measure savings. Interpreting a difference requires evidence for each intermediate state and for the factors held fixed.

## Reading the calculus

The order and guard results explain [Eligibility and exact frontiers](../docs/how-to-rate.md#eligibility-and-exact-frontiers). The collision witnesses in [What the kernel checks](../docs/how-to-rate.md#what-the-kernel-checks) show how rounding changes a comparison. The signed differences justify the accounting in [Attribution across a panel](../docs/how-to-rate.md#attribution-across-a-panel).

## Theorems

| Name | Statement in words |
| --- | --- |
| weak_refl | A reflexive relation compares each vector to itself. |
| weak_trans | Pointwise comparison inherits transitivity. |
| same_refl | Reflexivity gives mutual comparison with oneself. |
| same_symm | Mutual comparison reverses. |
| same_trans | Mutual comparisons compose under transitivity. |
| strict_irrefl | A vector cannot strictly dominate itself. |
| strict_trans | Strict comparisons compose under transitivity. |
| guard_refl | A reflexive comparison passes with the same key. |
| guard_trans | Key equality and transitive comparisons compose. |
| guard_mismatch | Unequal keys rule out guarded comparison. |
| append_iff | Adding a monotone coordinate preserves and reflects weak comparison. |
| rat_refl | A fraction with positive denominator compares to itself. |
| rat_scale | Scaling one fraction by a positive common factor preserves and reflects comparison. |
| mono_pair | Applying a nondecreasing function to both coordinates preserves weak comparison. |
| collision_tie | A collision can turn strict preference into a tie. |
| tradeoff | Opposite strict changes prevent comparison in either direction. |
| false_strict | Collapsing the first coordinate makes the second coordinate decide the tradeoff. |
| reflect_lt | A strictly increasing map preserves and reflects weak order. |
| delta_self | An unchanged loss saves zero. |
| delta_reverse | Reversing a change negates its saving. |
| delta_chain | Two successive savings sum to the endpoint difference. |
| telescope_four | Four successive savings sum to the endpoint difference. |
| shift_invariant | Adding the same offset to both losses preserves savings. |
| off_target_zero | Agreement outside the target gives zero savings there. |

## Checked examples

Dominance compares constant pairs of twos, compares ones against twos strictly and rejects keys 1 and 2. Quantization sends both 1 and 2 to zero. The pairs (1, 1) and (2, 1) then tie. The pairs (1, 2) and (2, 1) trade off before projection, and the second wins afterward.

Attribution checks that moving from 5 to 7 saves −2. For the five states (10, 20), (9, 19), (7, 15), (6, 15) and (5, 13), the four savings are (1, 1), (2, 4), (1, 0) and (1, 2). The first row is the tuning target. The totals are 5 and 7 respectively.
