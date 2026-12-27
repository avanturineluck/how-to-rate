# How to rate a benchmark result

SPDX-License-Identifier: MIT-0

## 1. What changed?

A sender can spend two cycles to send six bytes or three cycles to send four. Both products are twelve. Which implementation fits a receiver with room for five bytes? Which fits a sender with a two-cycle deadline?

| Synthetic result | Cycles | Bytes | Product | Fits five bytes | Meets two cycles |
| --- | --- | --- | --- | --- | --- |
| A | 2 | 6 | 12 | No | Yes |
| B | 3 | 4 | 12 | Yes | No |

Neither meets both constraints. A tie preserves the product and discards the answer to each feasibility question. Publish the pair so readers can apply their own limits.

To evaluate a claim, establish the question and comparison in sections 1–3, then follow the evidence through sections 7–9. For the arguments behind the ranking, read sections 4–6 and use section 10 to locate the proofs.

## 2. Four strata

Start a contract card with the task and its typed inputs and outputs. Record admissible environments $E$, predicates $G$ on behavior and observation conventions $D$. A reader should be able to decide whether a proposed workload belongs on the card before looking at its score.

| Contract field | Questions to settle |
| --- | --- |
| Population | Which input distribution or worst case, users, keys, lifetime and workload? Is a key fixed after generation or universally quantified? |
| Behavior | What constitutes success, what failure is allowed, and which proof or measurement establishes it? |
| State | Is each request independent, bounded by a bit cap with a reset rule, or stateful? Who chooses public seeds? |
| Observation | Which calls are visible and charged? Do repeated calls count? Who pays for cached work? |
| Feasibility | Which caps bind, which phases share setup and which equipment and sampling rules apply? |

| Stratum | Hold fixed | Publish |
| --- | --- | --- |
| Contract | Task and experiment | Quantifiers, guarantees and exclusions |
| Family | Uniform construction and parameter rule | Dependency graph, rounds, storage and reuse over a panel |
| Work | Phase and statistic | Typed counts, bytes and bits |
| Realization | Tariff and timing protocol | Instruction mix, measured ticks and residuals |

When the specified event has probability at most $Q/F$ for every allowed $Q$, retain the positive exact denominator $F$ and test $F\ge F_{\text{min}}$ under the same counting convention. A shared oracle leaves open whether the count includes honest work alongside direct adversary queries. Specify visibility, permission and price for midstate reuse separately. Give each additional guarantee its own event, range and rational coefficient. Mark inapplicable ceilings explicitly. Missing evidence leaves the question open.

Predeclare a finite ordered panel of distinct workloads, baseline, target and parameter policy. Preserve each point. For positive costs compare $C(b)/C(a)$ over two or more points and divide one family's ratio by the other's to compare growth. A zero denominator disables the ratio. A graph change is structural evidence. A measured ratio describes the panel. To see the limit of extrapolation, extend identical finite observations beyond their largest index by a constant in one family and by the index in another. No panel value distinguishes the extensions.

For positive envelopes $f=o(g)$ means that for every positive $\epsilon$ there is a threshold beyond which $f(n)\le\epsilon g(n)$. A loose upper envelope for one implementation can conceal a smaller actual cost. Comparing upper bounds alone therefore leaves the measured order open.

Separate setup, key generation, signing, proving, opening, checking and client and server phases as applicable. Charge setup divided by the positive use count only when sharing is allowed. Keep uncached blocks and the cached alternative in distinct columns, including cache setup. Count forward and inverse permutations, field operations with the field named, reads, writes and bit operations. List public key, commitment, signature, opening and proof bytes separately. Give persistent and peak transient bits. Preserve maxima, expectations, tails and observations separately, including unscored checking work. Mark unknown cells unavailable.

For disjoint charged events the predicted cost is

$$\sum_{i} p_i C_i + \text{separate overhead}$$

Record the ISA, tariff revision, RV64IM image including data, ordinary instructions, operation prices, SIMD width, allocator, cache state, compiler and machine. Report the measured value minus prediction in common units. Keep certified cycles separate from elapsed seconds. Supply integer ticks, tick unit, warmup, sample count, dispersion and a statistic chosen in advance. A mandatory hardware change alters the contract. Tuning within its allowed environment can affect realization alone.

## 3. Comparable results

Within one universe and convention, a stronger card covers every environment of the weaker card and implies its guarantees there. Inclusion and implication compose and are reflexive. Mutual strength gives equal environments and logically equivalent obligations. Expanding quantifiers and closing the obligations under implication yields the same order modulo this equivalence.

Consider two branches from a common card for one workload with a 100-byte cap. Branch A adds a second workload. Branch B lowers the original cap to 80 bytes. A may spend 90 bytes on the original workload. B may fail on the second. Neither implies the other. Across universes or conventions publish a proved translation and its resource adjustment separately.

Check eligibility first. The executable guard requires identical complete normalized cards. Callers establish semantic encoding and adequacy. Supply identical ordered panels and axes with name, unit, direction and statistic. Reject missing cells and misaligned grids. Negate maximizing coordinates and stack all rows as losses. Write $x\preceq y$ when every loss of x is at most its counterpart in y.

| Outcome for left entry | Decision |
| --- | --- |
| Contract shift | Different cards, stop before reading costs |
| EQUIVALENT | Both weak comparisons hold |
| DOMINATES | Only the forward comparison holds |
| DOMINATED | Only the reverse comparison holds |
| INCOMPARABLE | Each side loses somewhere |

Coordinatewise reflexivity and transitivity give a preorder. Both directions force equality in each coordinate, so equal-vector classes form a partial order within the chosen view. An omitted dimension may still decide deployment.

## 4. Exact ranking

For positive denominators, multiplication by their positive product preserves and reflects order.

$$\frac{a}{b}\le\frac{c}{d}\iff ad\le cb$$

A nondecreasing display map preserves weak inequalities. On a chain it reflects them exactly when strictly increasing. Indeed, collapsing two distinct ordered values makes the reverse comparison true on display. Strict increase rules out every such reversal. It suffices to check this on the observed values of each axis.

| Loss pairs with a smaller than b | Exact relation | After both first coordinates become q |
| --- | --- | --- |
| (a,2) and (b,2) | First dominates | (q,2) ties (q,2) |
| (a,2) and (b,1) | Tradeoff | (q,1) dominates (q,2) |

Preserve integer strings and reduced fractions through export and comparison. Parse decimal 1.249 as 1249/1000. Round for display after ranking. Test the exported decision against the raw one.

## 5. Choosing a score

Appending an isotone function preserves every weak comparison by monotonicity. Projection gives the converse, hence strict comparisons survive too. A product increases strictly in each positive coordinate with the others positive. A zero factor can erase that sensitivity when the product stands alone.

A positive weighted sum touches a supported lower face of the convex hull because every convex combination has the corresponding average score. Taking logs converts a positive weighted product into a weighted sum in log coordinates.

| Endpoints (1,9) and (9,1) | Equal-weight sum against 10 | Product against 9 |
| --- | --- | --- |
| (4,4) | 8 wins | 16 loses |
| (6,6) | 12 loses | 36 loses |

The arithmetic midpoint is (5,5) and the log midpoint corresponds to (3,3). The first middle point lies above the log midpoint alone. The second lies above both, so some endpoint beats it for every positive weighting of either kind. Both middle points are efficient in their respective triples.

To recover an efficient target $t$ in a finite set choose each $z_i$ strictly below every observed loss on its axis. Minimize the largest normalized distance.

$$\max_i \frac{x_i-z_i}{t_i-z_i}$$

A score at most one means every coordinate lies inside the target box from z to t. Efficiency leaves only copies of t there, each scoring one. For (6,6) and ideal (0,0), both endpoints score 3/2. Selecting the box expresses a preference.

For positive budget B and nonnegative cost c, slack is $s=(B-c)/B$.

| Budget | Cost | Slack | Extra work available |
| --- | --- | --- | --- |
| 10 | 0 | 1 | 10 |
| 10 | 10 | 0 | 0 |
| 10 | 11 | −1/10 | Infeasible |

At fixed budget a move requiring more than $Bs$ extra work fails. Recompute both sides when the budget depends on the design. Secondary savings decide only primary ties. Saturation alone establishes neither a tie nor exhaustion of the design space.

## 6. Attributing a change

Fix a commensurable loss grid over the panel. Replace contract, family, parameter policy at the target, then realization. Subtract each new grid from its predecessor. Positive values are savings.

| Intervention | Target and companion losses | Signed savings |
| --- | --- | --- |
| Baseline | (10,20) | Reference |
| Contract | (9,19) | (+1,+1) |
| Family | (7,15) | (+2,+4) |
| Target policy | (6,15) | (+1,0) |
| Realization | (5,13) | (+1,+2) |

$$\sum_{j=0}^{3}(v_j-v_{j+1})=v_0-v_4$$

Cancellation gives (5,7). A move from 7 to 9 instead saves −2. Retain mixed signs by axis and unit. Adding bytes to seconds obscures both.

For each intermediate publish a measurement or an explicit model, common workloads and units, admissibility, unchanged other factors and a portable implementation convention. A contract change needs a common observable bridge and still confounds direct ranking. Check graph changes independently and verify that tuning leaves every other row fixed. If a state is infeasible, the sampling protocol changes or another row moves during tuning, record unidentified attribution and name the missing witness. Replacing missing evidence with zero would assert equality.

Interactions accrue to the later replacement. For $L=ai$ changing a saves $(a-a')i$, which depends on the current i. Averaging over orders requires additional feasible states. The arithmetic alone identifies no cause.

## 7. Reading a manifest

For example, read `/tracks/0/description` before inferring what a scalar score rewards. A description can suggest a product, while a separate evaluator decides how to encode it. Save the original field and a minimal pair of inputs that would distinguish two interpretations.

| Layout | Read | Preserve |
| --- | --- | --- |
| v2 | Enumerated tracks | Unique names, scalar direction or ordered Pareto objectives |
| v3 | Indexed template | Inclusive bounds, result field and one symbolic name |

Read the score declaration separately from feasibility checks, rendered output and observed promotion decisions. A single Pareto coordinate is legitimate. Keep the symbolic range intact even when expanding it looks cheap.

Follow each finding to its JSON Pointer. SINGLE_POINT suggests another workload. KEY_UNSCORED and VERIFIER_UNSCORED invite companion columns. CLIFF_RISK calls for slack near the boundary. A redundancy finding calls for recomputing the product. HARDWARE_TIME requires a machine record. PRECISION_RISK requests raw fields. INDEX_RANGE and POLICY_CONTEXT identify where to look for scope and interpretation. These profiles inspect declarations. An omitted objective may have a rigorous bound, and an empty report leaves evidence quality open.

## 8. Five case studies

The ledger and all five cases use the snapshot at 2026-12-27T10:14:16Z from `captured_at_utc.txt` and `repo-heads.txt`. Heads identify captured repositories. Issues can discuss other revisions. The observations rely on captured text, without a hosted replay or inspection of linked proofs.

| Repository | Recorded head | Commit UTC | Captured files |
| --- | --- | --- | --- |
| shrincs.golf | 79e069af35c6cc7b8ed2ebdb166ee297db099754 | 2026-12-27T07:13:55Z | shrincs.golf.benchmark.json, shrincs.golf.RULES.md, shrincs.golf.issue-630.json, shrincs.golf.issue-861.json |
| commit.golf | f86a4e12660e10b0256fd06587d6244048e03524 | 2026-12-27T05:12:55Z | commit.golf.benchmark.json, commit.golf.RULES.md, commit.golf.issue-72.json |
| recursion.fast | 58c98d9ae4a8b44c6fe79f7a75d7cfe06b75bc13 | 2026-12-18T17:03:19Z | recursion.fast.benchmark.json, recursion.fast.issue-362.json |
| hermite-svp | f07becf105b498dd398432d0f7c419c0ffa5da71 | 2026-12-21T20:51:09Z | hermite-svp.benchmark.json, hermite-svp.issue-148.json, hermite-svp.issue-3741.json |
| doubly-efficient-pir | f21931ad5a240929bf973f0102e9ad9b93a38e26 | 2026-12-07T19:34:32Z | doubly-efficient-pir.benchmark.json, doubly-efficient-pir.rules.md |
| OpenRSI | 33b19531888a7360dffb4d46db6af6df943075a7 | 2026-12-16T23:40:40Z | openrsi-problems.README.md, openrsi-problems.authoring.md |

### shrincs.golf

The `shrincspl.us` full track minimizes signature bytes S, breaking ties by total program bytes A. Record stateless single-user classical scope, a 16-byte public key, lifetime $2^{40}$ and a shared call count Q across key generation, signing, adversary and verification with ceiling $Q/2^{127}$. One call may cover several compression blocks.

Publish worst-case verification margins $200S-C$ for cycles and $4121S-5024N$ for compressions separately from signing tails. Substituting S = 5024 and N = 4121 makes the second zero by arithmetic alone. Issue #861 raises accounting questions about a different revision. Its claims remain independently unverified.

Issue #630 discusses a draft with per-key `pk_seed` and key size. Treat BIP-363 identification, the 48 B `pk_seed` claim and Block-1 midstate caching as unverified comparative context requiring a pinned primary specification. Request separate contract cards before comparing results.

### commit.golf

Fix $2^{24}$ leaves of 2048 bits with 128 opened positions, 32 commitment bytes and 120-bit binding and hiding targets. Count worst-case honest cycles for one full commitment plus one opening alongside opening-proof bytes. The opening example's (2,6) and (3,4) share product 12 and occupy distinct frontier positions.

Keep product and frontier for each of three tariffs separately. Permutation cost rises from 8 to 30 cycles for both variants. Compression costs 8 cycles throughout, while the last variant changes input width from 64 to 96 bytes. Publish checking work and storage for each pair of tracks. The launch checklist in #72 leaves promotion behavior open.

### recursion.fast

On pinned r7a.2xlarge hardware distinguish final proof size from maximum proof size and retain intermediate caps. Both tracks minimize `score`, `prover_time_s` and `proof_size_bytes`. An exact consistent product adds no order information to the two positive factors. Publish timing distributions and verification work with each result. Issue #362 records an `alloc_zeroed` warning. Diagnosis and measured savings remain open. Treat an allocator change as a realization hypothesis until controlled runs isolate its effect.

### hermite-svp

Keep W, S and gamma within each cutoff. The following are local verifier fixtures reported by hermite-svp#148. Hosted ranking remains unverified.

| Fixture | Exact alternatives | Emitted collision | Apparent effect |
| --- | --- | --- | --- |
| Cutoff 2, W = 16 | (2880,262144 + 2/10^18) versus (2888,262144 + 1/10^18) | 262144.00000000006 | A trade becomes a win for the first |
| Minimize tolerance, maximize probability | (1 + 1/10^17,1/2) versus (1 + 2/10^17,3/4) | 1.0000000000000002 | A trade becomes a win for the second |
| Upper bounds | 131548924696047410/10^17 versus 131548924696047411/10^17 | 1.3154892469604742 | Distinct bounds tie |

Issue #3741 reports 56392931679990097728 exact cycles and 56392931679990100000 in the summary, a difference of 2272. Binary64 loses consecutive integer coverage above $2^{53}$ while retaining some larger integers. Publish an exact comparison alongside a separate test of the summary rendering.

### doubly-efficient-pir

The manual Pareto objective `probe_growth` under `pir-server-work-v1` measures total online bit-work U across two noncolluding servers. Preserve perfect correctness, information-theoretic privacy against one server, stateless client and quasilinear storage. Assess T, S, C, P, U, L together on one parameter choice. After acceptance select zero-based index 4.

For proved envelope B take the limit superior as n tends to infinity of

$$\frac{\log_2(\max(2,B(n)))}{\log_2 n}$$

Constant work and a cubed logarithm both score zero because the logarithm of a logarithm grows more slowly than a logarithm. Publish the entire bound and probe count alongside the index. Record admission checks and provisional mathematical judgment separately, with evidence for each. The OpenRSI guides in the ledger likewise distinguish local evaluator checks from release and verifier approval.

## 9. Publishing a benchmark

1. State scope and evidence class. Publish every quantifier and feasibility test.
2. Separate setup from marginal work and name omitted dimensions.
3. Choose the workload panel, stopping rules and statistic before measuring.
4. Provide exact comparator fixtures, raw fields and expected outcomes.
5. Disclose saturation, secondary ordering and observed promotion decisions separately from written policy.
6. Pin revisions and timestamp evidence in UTC. Retain counterfactuals and seek independent assessment of frontier changes.

### Reproducibility receipt

| Record | What another reader needs |
| --- | --- |
| Identity | Source and rules revisions, capture instant, artifact digest and evidence class |
| Experiment | Contract card, panel order, target index, selection policy, environment and tariff |
| Execution | Commands, tool versions, seeds, warmup, stops, raw ticks, unit and dispersion |
| Decision | Exact inputs, directions, comparator version, feasibility margins, frontier before and after, tie policy |
| Attribution | Five states, interventions, missing witnesses, signed differences and alternate explanations |
| Publication | Evaluator output, independent checks, verifier provenance, release decision and observed promotion evidence |

Replay the receipt by checking eligibility, reconstructing the exact loss grid and comparing every changed frontier pair. Then regenerate display fields independently. A discrepancy at that last step localizes a publication problem even when the original comparison survives.

## 10. Proof and implementation map

Use `exact` to parse costs and `compare` for aligned eligible entries. Apply `linear`, `product`, `chebyshev` and `slack` to the chosen losses. Use `attribute` for signed changes, `audit_yukon_manifest` for declared surfaces and `cases` for the ledger. `self_check` exercises examples and `main` serves the command line. The publisher exposes `repo_metrics`, `headings`, `render` and `main`.

Each public theorem below sits directly in the `HowToRate` namespace. Rows identify the source module and what to inspect.

| Module | Public theorems | Scope |
| --- | --- | --- |
| Dominance | `HowToRate.weak_refl`, `HowToRate.weak_trans`, `HowToRate.same_refl`, `HowToRate.same_symm`, `HowToRate.same_trans` | Coordinate order and equality classes |
| Dominance | `HowToRate.strict_irrefl`, `HowToRate.strict_trans`, `HowToRate.guard_refl`, `HowToRate.guard_trans`, `HowToRate.guard_mismatch`, `HowToRate.append_iff` | Strict order, key equality and isotone extension |
| Quantization | `HowToRate.rat_refl`, `HowToRate.rat_scale`, `HowToRate.mono_pair`, `HowToRate.reflect_lt` | Natural cross-products, scaling and coordinate maps |
| Quantization | `HowToRate.collision_tie`, `HowToRate.tradeoff`, `HowToRate.false_strict` | Two-coordinate integer witnesses after clearing denominators |
| Attribution | `HowToRate.delta_self`, `HowToRate.delta_reverse`, `HowToRate.delta_chain`, `HowToRate.telescope_four`, `HowToRate.shift_invariant`, `HowToRate.off_target_zero` | Integer cancellation and unchanged rows |

The generic order allows an empty index set. Executable entries require data. Integer witnesses model the order effect of a collision. Actual serialization needs its own fixtures. Cancellation checks the accounting, while experimental design supplies identification. Geometry, limits and provenance rely on the arguments and records above.

Further work includes general implication solving, additional manifest dialects, statistical inference for repeated runs, broader typesetting and averaging over feasible intervention orders.
