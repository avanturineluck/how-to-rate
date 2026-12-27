# HowToRate proofs

SPDX-License-Identifier: MIT-0

From this directory, use the preinstalled Lean 4.33.1 toolchain. The library imports only Init and its own modules. Lake supplies the package configuration.

```sh
lean --version
lake build HowToRate
lake env lean HowToRate.lean
```

The last command prints one report for each of the 28 theorems in the HowToRate namespace. Expect either no dependencies on axioms or a subset of `propext`, `Classical.choice` and `Quot.sound`.

## What the proofs assume

Compare eligible entries on the same ordered panel with aligned units and directions. Smaller losses are preferable. A guard checks key equality. The caller must encode the entire contract in that key. The abstract order permits an empty index type, while a benchmark needs observations.

Cross-products compare natural numbers with positive denominators. Clearing a common positive denominator preserves order. The collision examples model exact integers and leave the second coordinate intact. They make no claim about a particular rounding implementation.

For each cell, express all five losses in a common unit and clear rational denominators by the same positive factor. Subtract the later loss from the earlier loss. Positive differences measure savings. Interpreting a difference requires evidence for each intermediate state and for the factors held fixed.

## Reading the calculus

The order and guard results explain [Eligibility and exact frontiers](../docs/how-to-rate.md#eligibility-and-exact-frontiers). The collision witnesses in [What the kernel checks](../docs/how-to-rate.md#what-the-kernel-checks) show how rounding changes a comparison. The signed differences justify the accounting in [Attribution across a panel](../docs/how-to-rate.md#attribution-across-a-panel).

## Theorems

| Name | Statement in words |
| --- | --- |
| weak_refl | Base reflexivity lifts pointwise. |
| weak_trans | Base transitivity lifts pointwise. |
| same_refl | Reflexivity gives mutual comparison with oneself. |
| same_symm | Mutual comparison reverses. |
| same_trans | Mutual comparisons compose under transitivity. |
| strict_irrefl | Strict dominance excludes self-comparison. |
| strict_trans | Strict dominance composes under transitivity. |
| guard_refl | Equal keys and reflexivity permit self-comparison. |
| guard_trans | Key equality and transitive comparisons compose. |
| guard_mismatch | Different keys exclude guarded comparison. |
| append_iff | Appending a monotone summary preserves and reflects weak comparison. |
| box_mono | A weak improvement of a feasible vector stays feasible under transitivity. |
| corner_uneliminated | Two failed cells refute a proposed comparison and the corner’s fit respectively. |
| panel_extension_splits | Failure on the new cell breaks comparison despite agreement in order on the old panel. |
| rat_refl | A fraction with positive denominator compares to itself. |
| rat_scale | Positive common scaling of one numerator and denominator preserves and reflects order. |
| mono_pair | Nondecreasing projection preserves weak pair order. |
| collision_tie | A collision can turn strict preference into a tie. |
| tradeoff | Opposing strict changes prevent either weak comparison. |
| false_strict | Collapsing the first coordinate of the tradeoff leaves the second decisive. |
| reflect_lt | Strict increase preserves and reflects weak order. |
| chebyshev_fit_iff | For natural z below t and at most x, comparing distances from z is equivalent to x ≤ t. |
| delta_self | No change saves zero. |
| delta_reverse | Reversal negates savings. |
| delta_chain | Two savings sum to the endpoint difference. |
| telescope_four | Four savings sum to the endpoint difference. |
| shift_invariant | A common offset preserves savings. |
| off_target_zero | Equal off-target values give zero savings there. |

## Checked examples

Dominance compares constant pairs of twos, compares ones against twos strictly and rejects keys 1 and 2. Quantization sends both 1 and 2 to zero. The pairs (1, 1) and (2, 1) then tie. The pairs (1, 2) and (2, 1) trade off before projection, and the second wins afterward.

Attribution checks that moving from 5 to 7 saves −2. For the five states (10, 20), (9, 19), (7, 15), (6, 15) and (5, 13), the four savings are (1, 1), (2, 4), (1, 0) and (1, 2). The first row is the tuning target. The totals are 5 and 7 respectively.


For `box_mono`, constant vectors on the two Boolean inputs give 1 ≤ 2 ≤ 3, so improving from 2 to 1 preserves the bound 3. For `corner_uneliminated`, try x = 2, c = 1 and b = 0 on both inputs. At false, 2 exceeds 1. At true, 1 exceeds 0. The proposed competitor fails to dominate the corner and the corner misses the bound.

For `panel_extension_splits`, both vectors give 2 at every old input (`some`). At the added input (`none`), the first gives 2 and the second gives 1, breaking the comparison. For `chebyshev_fit_iff`, take (x,t,z) = (5,5,2). Both distances are 3, so equality fits. Follow the [five states](../docs/how-to-rate.md#attribution-across-a-panel) to replay the savings calculation above.
