# How to rate algorithmic progress

SPDX-License-Identifier: MIT-0

## Part I — The Shared Vision and Four Common Goals

### Machine-Checked Algorithmic Science

**The reach of a result** depends on what the next person can decide from the evidence you leave behind. Imagine a small receiver with room for six units of work and six units of data. Fast uses two and nine, Small uses nine and two. Both score 18 by multiplication. Only Balanced at six and six fits, even though its score is 36. Publishing the two costs lets the next designer repeat the decision with different limits.

Imagine a paper about a sensor that sends a record to a distant receiver every evening. The authors have found a way to send a shorter record. What I want to take home from the paper is the little sentence that makes the saving possible. If two readings share a time stamp, we can store it once and still recover both readings in order.

A second laboratory takes measurements at sea. Its instruments sometimes wake up a minute apart. The researchers can use the first laboratory’s work almost immediately if they can see where equality of the time stamps enters the argument. They keep the decoder for equal times, give a separate encoding to the other pairs and measure how often each path runs. A beautifully explicit hypothesis has just become an experimental design.

Follow that first claim down to the device. A mathematical statement says that decoding an encoded pair returns the original pair. A second statement relates the bytes produced by a particular executable image to that encoding. A third bounds the space needed on the receiver, including temporary storage. Give the next lab the image, its digest, the definitions of a legal pair and the proofs with their dependencies. Now someone who has never met the authors can ask which of the three statements still applies on a smaller receiver.

Automated search and AI can suggest layouts, programs and witnesses. A kernel can check a proposed proof term against the definitions. People bring two kinds of judgment to that wonderfully mechanical act. They decide whether the definitions express the need, and they follow the object named in the theorem all the way to the object installed on the instrument. A proof about a neat sequence of bytes leaves a real question if a driver inserts padding before transmission.

### Four common goals

**Truth without trust.** Which artifact does the proof cover, and what remains trusted? Give a curious stranger the shortest route from the statement to the exact image and a way to check it. Name the kernel, the input assumptions and the link from the device to the model. The stranger can now disagree with one assumption while using the rest of the argument.

**Real-world deployment fitness.** Who pays for transmission, storage and verification? A smaller packet sent to ten thousand receivers can earn back considerable extra preparation at the sender. A little extra space at every receiver can reverse the decision. Invite a receiver designer to write a column in the experiment.

**Cumulative, reusable science.** Which lemma and experiment survive a change of workload? Put the equal-time decoder in a form that someone else can import. Keep an example with unequal times beside it. That example gives the next scientist a starting point for extending the result and a test for accidental overstatement.

**Honest attribution of progress.** What was held fixed when the result improved? Keep the old encoder running while changing the input schedule. Run the new encoder on that schedule before tuning it for the busiest station. Each intermediate result gives one more contributor a chance to point to a saving that another team can reproduce.

## Part II — Six Core Concepts the Community Wants to Shine In

The same submission can teach us several things. Choose a question that fits the contribution, then ask what the next person could carry away. The six questions below work independently. Averaging the answers would make the most interesting distinctions disappear.

### Structural and algebraic invention

A contributor notices that several paths through a computation ask for the same intermediate object. She draws the dependency graph twice, first with a separate copy on every path and then with a shared node. Her colleague immediately asks how long that node has to stay alive. That question improves the paper. Now the drawing tells us both how many operations disappear and which piece of storage makes the saving possible.

Consider a synthetic family with $m$ requests sharing a preparation of cost $a$ and each requiring a finishing step of cost $b$. With permission to share, the bill falls from $m(a+b)$ to $a+mb$. The saving is $(m-1)a$ before charging storage. At one request it vanishes. At eight requests with a ten-cycle preparation it is seventy cycles. If the tariff changes, the count of seven preparations avoided still has meaning.

The separate prices in [Layr-Labs/commit.golf](https://github.com/Layr-Labs/commit.golf/tree/f86a4e12660e10b0256fd06587d6244048e03524) `f86a4e12660e10b0256fd06587d6244048e03524` captured 2026-12-27T10:14:16Z give a second team a way to repeat that thought experiment. Publish the call vector for commitment and opening, the reference program, a second realization and matched rows for a family of opening sizes. For [Layr-Labs/doubly-efficient-pir](https://github.com/Layr-Labs/doubly-efficient-pir/tree/f21931ad5a240929bf973f0102e9ad9b93a38e26) `f21931ad5a240929bf973f0102e9ad9b93a38e26` captured 2026-12-27T10:14:16Z the analogous gift is a bound covering both servers with the other resources stated at the same parameter choice. In both settings a reader can test a structural claim even after the fastest binary has gone out of date.

> Which saving survives a change of implementation?

### Model fidelity and security-boundary integrity

A colleague reading a signature result asks whether the first block of a hash can be prepared once. Two unusually clear specifications let us ask a better question. What information does each program receive at the beginning of a call, and how does its contract charge the call?

The left card comes from [Layr-Labs/shrincs.golf](https://github.com/Layr-Labs/shrincs.golf/tree/79e069af35c6cc7b8ed2ebdb166ee297db099754) `79e069af35c6cc7b8ed2ebdb166ee297db099754` captured 2026-12-27T10:14:16Z. The right follows the experimental [SHRINCS/shrincs-bip](https://github.com/SHRINCS/shrincs-bip/tree/f1af5a76edaec3dc7330bad2a237c08b0f78fc1b) `f1af5a76edaec3dc7330bad2a237c08b0f78fc1b` captured 2026-12-27T11:52:46Z.

| Field | Stateless benchmark | Experimental draft |
| --- | --- | --- |
| Public input | A 16-byte public key | A 48-byte public key with a 16-byte public seed and two roots |
| State | Each signing call receives the original secret key | Stateless and stateful components have distinct roots |
| Evidence | Oracle experiment and program charges in the rules | Draft definitions and reference function `T_sl` |
| Repetition | The full valid input contributes to the compression count | Matching first blocks permit reuse of a SHA-256 midstate |

The draft gives a programmer something concrete to look for in a trace. The benchmark gives a reader something equally valuable, a way to reconstruct the invoice without guessing about the programmer’s cache. Write down when a cache is created, who may retain it, what invalidates it and who pays to fill it. This is how careful specification and faithful execution make each other more valuable.

A similar courtesy appears in [Layr-Labs/consensus-fast-public](https://github.com/Layr-Labs/consensus-fast-public/tree/4324f3d69b5fc155594e0782e3b9340a6e58491a) `4324f3d69b5fc155594e0782e3b9340a6e58491a` captured 2026-12-27T11:52:46Z. The authors explicitly call their latency synthetic. That word tells a network engineer exactly where a new experiment could begin. A different fault population, state lifetime or price schedule deserves its own card.

> Which guarantees and charges travel with the result?

### Composable proof architecture

A client needs a guarantee through dimension sixteen. A colleague hands over a certificate through thirty-two. Can the client use it? The answer depends on the little word *through*. In [Layr-Labs/hermite-svp](https://github.com/Layr-Labs/hermite-svp/tree/f07becf105b498dd398432d0f7c419c0ffa5da71) `f07becf105b498dd398432d0f7c419c0ffa5da71` captured 2026-12-27T10:14:16Z the obligation covers every dimension from one through the cutoff. The client can specialize the statement by showing that the chosen dimension lies in the prefix and that the basis meets the eligibility assumptions. One successful run at dimension thirty-two would leave the smaller dimensions open.

For a new candidate, separate the witness that changes from the proposition a client can rely on. In [Layr-Labs/consensus-fast-public](https://github.com/Layr-Labs/consensus-fast-public/tree/4324f3d69b5fc155594e0782e3b9340a6e58491a) `4324f3d69b5fc155594e0782e3b9340a6e58491a` captured 2026-12-27T11:52:46Z the author supplies `Consensus.Certificate submission` through `Solution.lean` against the fixed `Consensus/` definitions. A second author can read the obligations before writing a candidate. In this library a client of the order lemmas similarly supplies an index type and discharges the relation hypotheses. Publish the exact statement, imports and artifact link so the next author can tell which work is already done.

A good proof also needs to be found. The authors of [shrincs.golf #929](https://github.com/Layr-Labs/shrincs.golf/issues/929) propose a bibliography, submission lineage and wiki. The body captured at 2026-12-27T11:52:46Z reports an update at 2026-12-15T04:42:04Z. The authors of [hermite-svp #546](https://github.com/Layr-Labs/hermite-svp/issues/546) advertise a bibliography, frontier snapshot and wiki in the body captured at 2026-12-27T11:52:46Z, updated at 2026-12-18T21:47:36Z. Use these Research Commons proposals to find a predecessor, then check its actual theorem and dependencies.

> What can a second proof import unchanged?

### Multi-regime trade-off mastery

Imagine walking a proof down a corridor to three offices. The first engineer sends it across a broadcast network. The second runs a bridge that checks it once. The third has to finish producing it before a queue closes. They all like short proofs. They would buy different machines to use them.

| Synthetic bid | Key bytes | Proof bytes | Worst check cycles | Prover seconds | Peak MiB |
| --- | --- | --- | --- | --- | --- |
| A | 20 | 80 | 80 | 8 | 40 |
| B | 90 | 40 | 60 | 6 | 60 |
| C | 20 | 100 | 90 | 2 | 30 |

The broadcaster allows 100 bytes for key plus proof and 80 cycles per node. Only A fits. The bridge allows 50 proof bytes and 70 cycles for one check. It takes B. The prover allows three seconds and 32 MiB. It takes C. A second office can reuse the whole table by changing two cells in its budget sheet. Give it the exact efficient set and the budget sheet together.

The published fields of [Layr-Labs/ecdsafail-challenge](https://github.com/Layr-Labs/ecdsafail-challenge/tree/a47300a2c2b9618daa705750b71ee862a2ee2961) `a47300a2c2b9618daa705750b71ee862a2ee2961` captured 2026-12-27T11:52:46Z offer a compact illustration. A reader with a width limit needs the qubit coordinate even when the product is known. A reader scheduling operations needs the Toffoli count. Preserving both is a small act of hospitality toward consumers we have yet to meet.

> Which consumer would choose each point?

### Asymptotic-to-finite scaling coherence

A theorem can tell us that a construction will eventually win. A purchaser has a database of a particular size this morning. To bring the two readers together, take the growth index from [Layr-Labs/doubly-efficient-pir](https://github.com/Layr-Labs/doubly-efficient-pir/tree/f21931ad5a240929bf973f0102e9ad9b93a38e26) `f21931ad5a240929bf973f0102e9ad9b93a38e26` captured 2026-12-27T10:14:16Z and put the bound beside a finite experiment. Here is a synthetic planning sheet for two candidate upper envelopes. The constants are illustrative. No timings have been inferred from them.

| Database bits n | Bound A in bit operations, 64 times log base two cubed | Bound B in bit operations, n | Measured bit operations | Peak bits | Measured crossover |
| --- | --- | --- | --- | --- | --- |
| 65536 | 262144 | 65536 | Unknown | Unknown | Unknown |
| 131072 | 314432 | 131072 | Unknown | Unknown | Unknown |
| 262144 | 373248 | 262144 | Unknown | Unknown | Unknown |
| 524288 | 438976 | 524288 | Unknown | Unknown | Unknown |

Watch the last two rows. The order of the bounds changes. The order of actual programs could change much earlier, much later or never. Fill the missing columns under the same memory convention and test nearby sizes. If the distributions overlap, preserve that uncertainty in the reported crossover interval.

The 128 positions of [Layr-Labs/commit.golf](https://github.com/Layr-Labs/commit.golf/tree/f86a4e12660e10b0256fd06587d6244048e03524) `f86a4e12660e10b0256fd06587d6244048e03524` captured 2026-12-27T10:14:16Z and the seven nodes of [Layr-Labs/consensus-fast-public](https://github.com/Layr-Labs/consensus-fast-public/tree/4324f3d69b5fc155594e0782e3b9340a6e58491a) `4324f3d69b5fc155594e0782e3b9340a6e58491a` captured 2026-12-27T11:52:46Z give two precise places to begin. Measurements at other opening counts or network sizes would be additional experiments outside those frozen scores. Keep the original row visible so readers can see where extrapolation begins.

> Where does the growth claim become useful?

### Systems and hardware realization craft

Two implementations visit the same nodes in the same graph. One lays out the nodes in traversal order and releases scratch space as soon as its last reader leaves. On a constrained device this can turn an out-of-memory failure into a complete run. The graph gives us a control for recognizing the engineer’s contribution.

A smaller RV64IM image in [Layr-Labs/shrincs.golf](https://github.com/Layr-Labs/shrincs.golf/tree/79e069af35c6cc7b8ed2ebdb166ee297db099754) `79e069af35c6cc7b8ed2ebdb166ee297db099754` captured 2026-12-27T10:14:16Z can matter even if the abstract count stays fixed. The wall clock on Zen 4 in [Layr-Labs/recursion.fast](https://github.com/Layr-Labs/recursion.fast/tree/58c98d9ae4a8b44c6fe79f7a75d7cfe06b75bc13) `58c98d9ae4a8b44c6fe79f7a75d7cfe06b75bc13` captured 2026-12-27T10:14:16Z answers a different question. For a SIMD comparison keep the machine, workload, compiler options except the intended switch, thread count and output check together. Report paired raw ticks, warmup, sample count, dispersion, peak storage and image bytes including data. When the measured time falls, look for a change in instructions, cache traffic or allocation behavior that a second engineer can reproduce.

A safer allocator deserves a separate argument about initialization and lifetime. A constant-time claim needs a leakage model and evidence about the observations it permits. Timing distributions alone leave both questions open. Give the next engineer a matched pair of builds, an output comparison and the evidence appropriate to each claim.

> What changed on the same machine at fixed abstract work?

## Part III — How Narrow Measurement Sticks Drift into Micro-Golf

### Contract and counter collapse

Micro-golf begins innocently. A designer makes an experiment small enough that anyone can replay it. Someone else learns to excel at exactly that experiment. The difficulty comes when a reader wants to carry the victory across a boundary the experiment was designed to hold still.

Here is a counter sheet for [Layr-Labs/shrincs.golf](https://github.com/Layr-Labs/shrincs.golf/tree/79e069af35c6cc7b8ed2ebdb166ee297db099754) `79e069af35c6cc7b8ed2ebdb166ee297db099754` captured 2026-12-27T10:14:16Z. Imagine a valid 192-byte input. The first two cells describe the same call. The third belongs to a run that could contain many such calls.

| Oracle calls per valid HASH in the experiment | Compressions per 192-byte HASH in the program | Cycles per direct verification over all inputs |
| --- | --- | --- |
| 1 | 3 | At most $200S$ for S signature bytes |

The shared call budget includes key generation, signing, adversary queries and final verification. A compression counter answers a question about input length. The certified cycle bound covers every direct verification. A physical cycle counter samples one realization under particular conditions. Preserve the published signature and image ranking and put a warning directly beside any cross-card display.

> Scope warning. The experimental draft [SHRINCS/shrincs-bip](https://github.com/SHRINCS/shrincs-bip/tree/f1af5a76edaec3dc7330bad2a237c08b0f78fc1b) `f1af5a76edaec3dc7330bad2a237c08b0f78fc1b` captured 2026-12-27T11:52:46Z describes matching prefixes in a different interface. Its implementation can reuse internal state where the prefixes match. A cache hit there leaves the full benchmark input charge in force on the other card.

### Scalar products, fixed weights and ceiling cliffs

Take two invented bids, (2,6) and (3,4). The first buyer has two cycles. The second has room for four bytes. A product gives each buyer precisely the same number for both bids.

| Bid | Cycles | Bytes | Product | Two-cycle limit | Four-byte limit |
| --- | --- | --- | --- | --- | --- |
| A | 2 | 6 | 12 | Fits | Exceeds |
| B | 3 | 4 | 12 | Exceeds | Fits |

A product is a perfectly intelligible preference for proportional savings. Halving either positive factor halves the bill. Carry that interpretation to cycles times proof bytes in [Layr-Labs/commit.golf](https://github.com/Layr-Labs/commit.golf/tree/f86a4e12660e10b0256fd06587d6244048e03524) `f86a4e12660e10b0256fd06587d6244048e03524` captured 2026-12-27T10:14:16Z, qubits times Toffoli count in [Layr-Labs/ecdsafail-challenge](https://github.com/Layr-Labs/ecdsafail-challenge/tree/a47300a2c2b9618daa705750b71ee862a2ee2961) `a47300a2c2b9618daa705750b71ee862a2ee2961` captured 2026-12-27T11:52:46Z and `prover_time_s × proof_size_bytes` in [Layr-Labs/recursion.fast](https://github.com/Layr-Labs/recursion.fast/tree/58c98d9ae4a8b44c6fe79f7a75d7cfe06b75bc13) `58c98d9ae4a8b44c6fe79f7a75d7cfe06b75bc13` captured 2026-12-27T10:14:16Z. The buyer needs the factors as well as that preference.

Fixed weights give a community a common workload to improve. Under [Layr-Labs/consensus-fast-public](https://github.com/Layr-Labs/consensus-fast-public/tree/4324f3d69b5fc155594e0782e3b9340a6e58491a) `4324f3d69b5fc155594e0782e3b9340a6e58491a` captured 2026-12-27T11:52:46Z a ten-unit improvement in the first behavior contributes four units before rounding. The same improvement in the last contributes two. A person facing frequent failures can use the disaggregated rows to ask a different question without disturbing the published result.

There is a more subtle reason to keep the rows. Consider three synthetic loss pairs. Moving right always improves the second coordinate, so each point is efficient. Even a reader allowed to choose any positive linear weights can miss one of them.

| Point | Losses | Score with weights w and one minus w | Fits limits (6,6) |
| --- | --- | --- | --- |
| Left | (1,9) | $9-8w$ | No |
| Middle | (6,6) | $6$ | Yes |
| Right | (9,1) | $1+8w$ | No |

Add the endpoint scores. The weight cancels, leaving ten. Their average is five, so at least one endpoint beats six for every such choice of weights. The only bid the buyer can use never wins the auction. The buyer’s question is a pair of inequalities. We will give it a numerical answer in [Consumer budgets](#consumer-budgets).

A hard ceiling loses a different piece of information. The verification rules of [Layr-Labs/shrincs.golf](https://github.com/Layr-Labs/shrincs.golf/tree/79e069af35c6cc7b8ed2ebdb166ee297db099754) `79e069af35c6cc7b8ed2ebdb166ee297db099754` captured 2026-12-27T10:14:16Z give two independent margins, $200S-C$ cycles and $4121S-5024N$ in scaled compression units. At $S=5024$ the cycle ceiling is 1004800. Substituting $N=4121$ gives $4121S-5024N=0$. Reducing N by one frees 5024 scaled units. Both counts pass that inequality. Only the latter leaves room for one more compression. These are arithmetic examples. Actual eligibility requires the universal bounds and the other obligations. Publishing the margins helps a contributor decide which changes can still fit even when the tie breaker rewards a different resource.

We have seen how a product can hide a useful compromise. Now turn the question around. Which entries on an unrestricted frontier can the buyer actually use? The [hermite-svp manifest revision](https://github.com/Layr-Labs/hermite-svp/tree/f07becf105b498dd398432d0f7c419c0ffa5da71) captured 2026-12-27T10:14:16Z declares indexed cutoffs 2 through 1024 and minimizes worst-case cycles W, space in bits S and length multiplier gamma. [Community report #546](https://github.com/Layr-Labs/hermite-svp/issues/546), updated 2026-12-18T21:47:36Z and captured 2026-12-27T11:52:46Z, reports 35 accepted submissions with exact coordinates, including “1-limb copy” and reduction binaries. We have not checked the outputs, eligibility, minima or hosted ordering.

Imagine an eligible zero-reduction copy returning the input basis untouched with very poor gamma. Suppose it minimizes W and S and every improving alternative costs strictly more on at least one of them. Each such alternative fails weak dominance at that cell. A declared upper bound below its gamma excludes the copy directly (`corner_uneliminated`). Equal W and S with improved gamma would defeat the argument. Give readers both the original list and the view through their own limits.

### Single-point and asymptotic-only collapse

A single observation can be exact and leave the slope entirely open. Suppose the only measured cost is 256 operations at size 128. Consider the constant function 256, twice the size, and the square of the size divided by 64. Each tells the truth about that row.

| Size | Constant | Linear | Quadratic |
| --- | --- | --- | --- |
| 64 | 256 | 128 | 64 |
| 128 | 256 | 256 | 256 |
| 256 | 256 | 512 | 1024 |

A second row would distinguish these three hypotheses. Even a thousand rows leave room for a function that agrees everywhere tested and changes course tomorrow. A bound gives the reader a reason to expect something outside the panel. Keep its threshold and constants. A proof of an upper bound can leave considerable room below it.

Choose the scaling fan at factor 1 and setup 0. Its costs are 128, n and n²/128. Multiply all three by two to recover this table. At size 128 the lab shows a tie at 128 and the table shows a tie at 256. The common factor preserves every comparison.

At the other extreme the index in [Layr-Labs/doubly-efficient-pir](https://github.com/Layr-Labs/doubly-efficient-pir/tree/f21931ad5a240929bf973f0102e9ad9b93a38e26) `f21931ad5a240929bf973f0102e9ad9b93a38e26` captured 2026-12-27T10:14:16Z gives both constant and cubed logarithmic work exponent zero. Write $n=2^k$. For the second envelope the numerator eventually becomes $3\log_2 k$ and the denominator becomes $k$. Their ratio tends to zero. At $k=20$ the unscaled cube already amounts to 8000 units against one for constant work. Both the limit and the adjacent rows earn their space on the page.

### Quantization and summary collapse

Imagine that you maintain the report generator. A reader sends two rows from a local fixture. You can reconstruct the decision with a pencil. The context is cutoff two in [Layr-Labs/hermite-svp](https://github.com/Layr-Labs/hermite-svp/tree/f07becf105b498dd398432d0f7c419c0ffa5da71) `f07becf105b498dd398432d0f7c419c0ffa5da71` captured 2026-12-27T10:14:16Z and the fixture comes from [issue #148](https://github.com/Layr-Labs/hermite-svp/issues/148), captured 2026-12-27T10:14:16Z.

| Candidate | W in cycles | S in bits | Exact gamma | Reported summary gamma |
| --- | --- | --- | --- | --- |
| A | 16 | 2880 | $262144+2/10^{18}$ | 262144.00000000006 |
| B | 16 | 2888 | $262144+1/10^{18}$ | 262144.00000000006 |

Subtract the common integer part and multiply both remaining fractions by the same positive denominator. A asks for eight fewer bits and allows two units of excess where B allows one. If the summary becomes the input to comparison, the last column ties and the eight bits give A a strict victory. This tiny example supplies a regression test with a known answer on each side of the export boundary.

The loupe’s tolerance example reverses the scale. Maximizing success p gives the same choice as minimizing failure 1 - p. Under p → 1 - p, successes 1/2 and 3/4 become losses 1/2 and 1/4. The second choice wins both ways. Subtract before rounding to keep rare failures visible.

[Issue #3741](https://github.com/Layr-Labs/hermite-svp/issues/3741), captured 2026-12-27T10:14:16Z, gives `cyclesExact` of 56392931679990097728 and `scores[0]` of 56392931679990100000. Subtract the decimal strings as integers to obtain 2272. Binary64 ceases to cover consecutive integers above $2^{53}$. Some larger integers still have exact representations. Test the precise conversion path before assigning a cause. Both reports leave hosted decisions open.

Keep integers as strings at interchange boundaries where readers may convert numbers to floating point. Carry fractions through comparison, then round a separate display copy. A reader should be able to regenerate the pretty table and independently recover every pairwise decision. How do we issue a rating that survives that replay?

## Part IV — The Rating and Attribution Calculus in Service of the Vision

### From six questions to six instruments

Read down the middle column for the work a reader can do today. Read across to find the point at which another kind of evidence has to enter. The guide returned by `concepts` is a directory. Changing a title or a question has no effect on ordering.

| Concept | Instrument | What to bring and where inference stops |
| --- | --- | --- |
| [Structural and algebraic invention](#structural-and-algebraic-invention) | [ΔA](#attribution-across-a-panel) | A family of work bounds and matched baselines. A work claim still needs a realization. |
| [Model fidelity and security-boundary integrity](#model-fidelity-and-security-boundary-integrity) | [Contract and compare](#eligibility-and-exact-frontiers) | Paired contract cards and a scope statement. The author must justify the encoding. |
| [Composable proof architecture](#composable-proof-architecture) | [Guard and order lemmas](#what-the-kernel-checks) | A statement, its dependencies and an artifact link. The client must establish the premises. |
| [Multi-regime trade-off mastery](#multi-regime-trade-off-mastery) | [Chebyshev boxes](#consumer-budgets) | An exact frontier and declared budgets. Consumer preferences determine the box. |
| [Asymptotic-to-finite scaling coherence](#asymptotic-to-finite-scaling-coherence) | [Ordered panels and Δθ₀](#attribution-across-a-panel) | A bound and a finite panel with units. Sampling leaves unobserved sizes open. |
| [Systems and hardware realization craft](#systems-and-hardware-realization-craft) | [ΔI](#attribution-across-a-panel) | Matched runs and a resource breakdown. Changing machines needs new runs. |

### Eligibility and exact frontiers

Begin with an admission decision. An author supplies the executable, a correctness witness and the records needed to check the resource conditions. Someone checks them against the rules. Only then does it make sense to ask how this entry compares with another eligible entry. Here is a filled synthetic `Contract` for the evening instrument. Construct each nested tuple in lexicographic key order.

| Field | Contents in field order |
| --- | --- |
| task | lossless-pair |
| environments | inputs two unsigned 16-bit readings sharing a 32-bit time, lifetime one night, state reset per pair, users one receiver, workload equal-time pairs |
| guarantees | correctness exact ordered recovery, evidence decoder theorem and captured frames, resources at most 12 transmitted bytes, security `na` |
| conventions | cache cold, counter all frame bytes, hardware reference receiver, oracle none, sampling all valid pairs for the bound and 30 paired runs per size for timing, tariff one per byte |
| floor | `None` because the task declares security inapplicable |

When a claim has a ceiling $Q/F$ over a specified range, record the event, query convention and positive exact denominator. Check $F\ge F_{\text{min}}$ in that same experiment. Write down a nonlinear guarantee in full when a linear floor cannot describe it. A common word such as “reset” deserves a definition covering the precise instant when retained state disappears.

A claim can be reusable across different cards. A theorem on a larger domain covers a smaller one if its conclusion implies the requested guarantee there. The implication needs an argument. For example, extending a domain to two stations and tightening a byte cap at one station are independent improvements. Neither author has supplied the other guarantee by doing their own job well.

The executable guard is deliberately simple. `compare` returns `MODEL_SHIFT_CONFOUND` first for unequal contracts. With matching contracts, different ordered panels or axes raise `ValueError`. Give each axis its name, unit, direction and statistic. Omitted distinctions cannot protect a reader. If both authors call a warm cache “standard”, equal keys may hide incompatible experiments.

Use `Fraction` for every cell. Parsing `Fraction("1.249")` gives 1249/1000. Reading the text directly avoids routing a decimal through a floating approximation. Compare losses in the minimizing direction and benefits in the maximizing direction at every workload. Below, bytes are minimized and successful deliveries per second are maximized. Each ordered pair describes one row of a synthetic panel.

| Entry | Quiet evening | Busy evening | `compare(Entry, A)` |
| --- | --- | --- | --- |
| A | (8,20) | (8,12) | EQUIVALENT |
| B | (8,21) | (7,12) | DOMINATES |
| C | (9,20) | (8,11) | DOMINATED |
| D | (6,19) | (6,13) | INCOMPARABLE |

B improves one cell in each row with no loss. D gives up quiet throughput in exchange for space and busy throughput. Keep B and D. To build the exact frontier, retain each eligible entry with no strict dominator in its aligned group, including every copy of an equivalent efficient result. A new measurement axis can split a tie. Preserve the underlying entries so that question stays answerable.

Call `frontier(entries, ceilings=None)` with one nonempty cohort. Its full signature is `frontier(entries: Sequence[Entry], ceilings: Grid | None = None) -> tuple[Entry, ...]`. Every entry must share the same contract, panel order and axis definitions. A change of contract starts a separate comparison. Omit ceilings to see the whole frontier. To apply a budget, supply one rational bound per axis for every observation. MIN accepts values at or below the bound and MAX accepts values at or above it. Filter first, then keep every survivor without a strict dominator in input order, including ties. With ceilings in place, an empty tuple means nobody fits. By `box_mono`, a weak improvement of an entry that fits will also fit. Under the same contract, x weakly dominates y exactly when every receiver box that fits y also fits x. To see the reverse direction, set each limit to the corresponding cost of y.

When you issue a result, keep four layers of the record visible. The contract defines the population. The algorithm family describes work as the population changes. A vector gives each event a unit and a phase. A realization tells us what it costs on a particular device. A reader can walk back up from a surprising time to a work count and from that count to the definition that made the event chargeable.

| Layer | A useful matched comparison | Additional evidence needed |
| --- | --- | --- |
| Contract | Same input domain and obligations | Proof of coverage and explicit exceptions |
| Family | Same task and parameter policy over the panel | Graph and work bound with reuse conditions |
| Work | Same phase, statistic and units | Separate counts for reads, writes and arithmetic |
| Realization | Same tariff, machine and samples | Instruction trace, elapsed time and residual |

For disjoint event classes with counts $n_i$ and prices $p_i$, predict $\sum_i n_i p_i$ plus separately itemized overhead. Subtract the prediction from the measurement in the same unit. A large residual suggests a place to investigate. Amortizing setup over r uses requires $r>0$ and permission to retain state for that long. Keep worst cases, means, tails and individual observations in separate columns.

### Consumer budgets

Turn each coordinate into a loss first. A throughput requirement can become a shortfall relative to a declared reference. State the transformation and keep the original rates. An additive choice of origin matters especially for products. A change that creates zero or a negative base takes the vector outside the product’s domain.

Use `linear` for a sum with positive weights. A weight measured in cents per byte converts that term into cents so it can be added to another bill in cents. Use `product` with positive bases and positive integer powers. With powers one and two, doubling the second factor quadruples the score. That sensitivity is a choice the consumer can inspect.

For the buyer who wrote two limits, give `chebyshev` a loss vector x, a target t and an ideal z strictly below both on every axis. Divide each distance from the ideal by the distance to the target, then take the largest ratio.

$$\max_i \frac{x_i-z_i}{t_i-z_i}$$

For a MAX cell, subtract both the value and the bound from the same reference to obtain losses. Flatten the losses and targets in panel order. A maximum of at most one means every bound holds. Keep the original grid for dominance comparisons.

To check one cell by hand, clear rational denominators with a common positive factor and shift all three coordinates together into the nonnegative range if needed. With z below t and at most x, `chebyshev_fit_iff` says that comparing the natural distances x − z and t − z gives the same answer as comparing x and t. The theorem allows x = z. The Python routine requires z strictly below both x and t.

The denominators are positive. Each ratio is at most one precisely when its loss is at most its target. With ideal (0,0) and target (6,6), the three bids in order score 3/2, 1 and 3/2. For any efficient point in a finite set one can choose an ideal below all observed cells and set the target to that point. Only its equivalent copies can fit the box, since a strictly better fit in even one coordinate with the others inside would contradict efficiency.

For nonnegative cost c and positive budget B, `slack(cost,budget)` returns $(B-c)/B$. Spending 11 out of 10 leaves $-1/10$. Spending 8 leaves $1/5$, enough for two more units. Recompute the budget itself when a design changes the quantity on which the ceiling depends.

For a concrete additive replay, use one cent per cycle and two cents per byte on the two invented bids. A costs fourteen cents and B costs eleven. If the cycle price rises to five cents, A costs twenty-two and B costs twenty-three. The exchange rate explains the reversal completely.

### Attribution across a panel

A scientist has saved five units on the target and seven on a companion workload. The most revealing part of the notebook is the three runs between the endpoints. Here are the five states from the [checked examples](#what-the-kernel-checks), transposed so that each experiment occupies one row. Both columns use a common loss unit.

| State | Target loss | Companion loss | Earlier minus later |
| --- | --- | --- | --- |
| Baseline | 10 | 20 | Reference |
| Model | 9 | 19 | ΔM = (1,1) |
| Structure | 7 | 15 | ΔA = (2,4) |
| Target tuning | 6 | 15 | Δθ₀ = (1,0) |
| Realization | 5 | 13 | ΔI = (1,2) |

Give `attribute(states, target_index)` five aligned grids with at least two rows each. Here the index is zero and each workload has one axis. Hold every off-target cell equal between the third and fourth states. The companion loss of fifteen appears twice for a reason. If it moved to fourteen, the experiment would have lost its control for target-only tuning.

$$\Delta M+\Delta A+\Delta\theta_0+\Delta I=v_0-v_4$$

Every interior cell occurs once with each sign. The target savings sum to five, the companion savings to seven. A rise from five to seven contributes negative two. Keep the signs and the units separate. Adding seconds in one column to bytes in another would destroy the interpretation.

For the model transition document a bridge, such as a common observable measured on both input populations. That bridge explains the subtraction while the entries still belong in different comparison groups. For the structural transition supply matched baselines and the changed work expression. For tuning preserve the panel and parameter selection log. For realization supply the matched builds. A missing intermediate leaves the allocation unresolved.

Suppose a program performs ten operations at two cycles each. Reduce the count to five, then the price to one. The first contributor saves ten cycles and the second saves five. Reverse the order and the price change earns ten while the count change earns five. Each ledger balances. The interaction goes to a different step. A causal explanation requires controls and an explicit choice of order beyond this identity.

### Reading Yukon manifests

Begin at `/description`. In version 1 the root itself names the track. A reader of [Layr-Labs/ecdsafail-challenge](https://github.com/Layr-Labs/ecdsafail-challenge/tree/a47300a2c2b9618daa705750b71ee862a2ee2961) `a47300a2c2b9618daa705750b71ee862a2ee2961` captured 2026-12-27T11:52:46Z can ask the author, “Could you put both dimensions beside the product so I can check my width limit?” A `PRODUCT_SCALAR` finding gives that conversation an address.

Move to `/tracks/0/description` in version 2. Read each name, direction and ordered objective list in its own track. In version 3 visit `/indexedTracks/trackTemplate` and preserve the inclusive range and name template. A single symbolic description can represent a thousand distinct frontiers.

| Finding | Question to send with the pointer |
| --- | --- |
| SINGLE_POINT | Which adjacent workload would test the extrapolation? |
| UNSCORED_DIMENSION | Where can a reader find the missing resource? |
| PRECISION_RISK | Can we reconstruct the relation from exact fields? |
| INDEX_RANGE | Which indices does the guarantee cover? |
| HARDWARE_TIME | Which runs share hardware and sampling conditions? |

Use `how-to-rate audit -` with a saved JSON document on standard input. The parser reads declarations without executing manifest commands. A clean report still leaves the hosted evaluator, selection policy and actual promotion decisions to be checked independently.

For the signature description, `KEY_UNSCORED` invites the public-key column and `CLIFF_RISK` asks for margins. For a commitment, `VERIFIER_UNSCORED` asks who pays to check the opening. For recursive proofs, `REDUNDANT_IF_EXACT` asks for a product replay. For retrieval, `POLICY_CONTEXT` leads to the acceptance conditions. Each pointer describes a pattern in text. Use the [pinned records below](#seven-case-studies) to examine its scope.

### Seven case studies

Each source link identifies a repository revision followed by the UTC instant at which its text was captured. Issue snapshots have their own dates. These are readings of public contracts and reports. The proposed receipts describe what a reader would need for an independent experiment.

Cali steps outside for these seven plates so you can trace the paths through each apparatus from end to end.

#### shrincs.golf

A signing device dies. Can its replacement use yesterday’s backup? A stateful hash-based signer risks using a signing slot twice after a restore. A stateless signer avoids that bookkeeping. Check which promise the receiver relies on before comparing lengths.

Source · [Layr-Labs/shrincs.golf](https://github.com/Layr-Labs/shrincs.golf/tree/79e069af35c6cc7b8ed2ebdb166ee297db099754) `79e069af35c6cc7b8ed2ebdb166ee297db099754` captured 2026-12-27T10:14:16Z.

The pinned specification fixes a stateless 16-byte public key, then minimizes signature length S and breaks ties by total program bytes including data. The classical single-user strong unforgeability experiment permits up to $2^{40}$ signing requests and bounds success by $Q/2^{127}$. One valid HASH on n bytes invokes H once and costs $n/64$ compressions. The shared Q includes calls made by key generation, signing, adversary queries and final verification. For generation and signing, let B be 395263 and 3744996 compressions respectively. The exponential moment condition for each secret key gives a tail bound of $2^{-16(t-1)}$ for reaching at least $tB$ compressions when $t\ge 1$. The signer’s tail obligation and the verifier’s universal ceilings cover different populations.

The experimental [SHRINCS/shrincs-bip](https://github.com/SHRINCS/shrincs-bip/tree/f1af5a76edaec3dc7330bad2a237c08b0f78fc1b) `f1af5a76edaec3dc7330bad2a237c08b0f78fc1b` captured 2026-12-27T11:52:46Z gives [a different interface](#model-fidelity-and-security-boundary-integrity). Its random 48-byte generation seed splits into three 16-byte seeds. Its distinct 48-byte public key concatenates `pk_seed`, `sl_root` and `sf_root`. In `T_sl` the 16-byte public seed followed by 48 zero bytes fills the first SHA-256 block. Only identical prefixes support reuse of that midstate. Record whether the signer retains state, whether the cache lasts one call or a whole key lifetime, and the cost of constructing and discarding it. The benchmark gives no separate public seed field or repeated-block allowance. Keep each experiment’s Q, security statement and measured costs on its own card.

[Issue #630](https://github.com/Layr-Labs/shrincs.golf/issues/630) points to the seed question and [#861](https://github.com/Layr-Labs/shrincs.golf/issues/861) claims a soundness failure in a different revision and links a Lean proof. We have not replayed that proof here. Both were captured 2026-12-27T10:14:16Z. Treat those reports as leads pending independent checks. Publish both cards, including state, cache lifetime, full input charges, verification margins and separate signing tails.

#### commit.golf

A receiver wants to check 128 entries against one Merkle root. Paths from nearby leaves can share branches. How many bytes travel in the batch opening, and how much work does the receiver do?

Source · [Layr-Labs/commit.golf](https://github.com/Layr-Labs/commit.golf/tree/f86a4e12660e10b0256fd06587d6244048e03524) `f86a4e12660e10b0256fd06587d6244048e03524` captured 2026-12-27T10:14:16Z.

The pinned specification charges one complete commitment and one opening at 128 distinct positions among $2^{24}$ leaves of 2048 bits. Keep the 32-byte commitment and 120-bit binding and hiding goals on the card. Let C denote worst-case honest commitment plus opening cycles and B the opening-proof byte bound.

| Track pair | Compression input to output in bytes | Compression cycles | Permutation or inverse cycles | Scalar | Separate losses |
| --- | --- | --- | --- | --- | --- |
| Original product and Pareto | 64 to 32 | 8 | 8 | $C_1 B_1$ | $(C_1,B_1)$ |
| 64 to 32 variant | 64 to 32 | 8 | 30 | $C_2 B_2$ | $(C_2,B_2)$ |
| 96 to 32 variant | 96 to 32 | 8 | 30 | $C_3 B_3$ | $(C_3,B_3)$ |

Keep a separate frontier under each tariff. The last row changes what one compression accepts. A call vector valid in the first two rows may need a new implementation there. The launch checklist in [#72](https://github.com/Layr-Labs/commit.golf/issues/72), captured 2026-12-27T10:14:16Z, leaves actual promotion open. Publish checking cycles and storage with the factors and add matched opening counts before claiming a crossover. Return to [structural savings](#structural-and-algebraic-invention) to identify the reusable count.

#### recursion.fast

A proof can summarize a long history by folding each new event into the previous proof. A small final message helps the reader. Can the machine building it hold the largest intermediate proof?

Source · [Layr-Labs/recursion.fast](https://github.com/Layr-Labs/recursion.fast/tree/58c98d9ae4a8b44c6fe79f7a75d7cfe06b75bc13) `58c98d9ae4a8b44c6fe79f7a75d7cfe06b75bc13` captured 2026-12-27T10:14:16Z.

The pinned specification distinguishes the final proof from the maximum across the computation. A short final proof can follow a large intermediate one. Keep the intermediate verification caps visible and give the size field the meaning of its track.

Both tracks list the product and its two factors. At fixed units, if one positive pair is weakly smaller in both cells, multiplying the two inequalities gives the same order on the product. Projection back to the original pair recovers every original comparison. Recompute each product from the exact factors before dropping the extra column. A rounded or inconsistent product needs investigation.

The `alloc_zeroed` concern in [#362](https://github.com/Layr-Labs/recursion.fast/issues/362), captured 2026-12-27T10:14:16Z, leaves the diagnosis open. For a [realization experiment](#systems-and-hardware-realization-craft), retain the intermediate sizes and caps, output checks, verifier work and paired timing distributions on the stated Zen 4 `r7a.2xlarge` class.

#### hermite-svp

A safety margin based on the difficulty of finding a short lattice vector depends on which dimensions you cover. Does the guarantee hold at every smaller cutoff a client might choose?

Source · [Layr-Labs/hermite-svp](https://github.com/Layr-Labs/hermite-svp/tree/f07becf105b498dd398432d0f7c419c0ffa5da71) `f07becf105b498dd398432d0f7c419c0ffa5da71` captured 2026-12-27T10:14:16Z.

The pinned specification indexes cutoffs from 2 through 1024. At cutoff d the guarantee runs from dimension one through d with success at least 99 percent for every eligible basis. Align worst-case cycles W, space S in bits and length factor gamma at that same cutoff. A certificate through ten covers nine. A space bound measured only through nine may fail at ten.

The [projection examples](#quantization-and-summary-collapse) from [#148](https://github.com/Layr-Labs/hermite-svp/issues/148) and [#3741](https://github.com/Layr-Labs/hermite-svp/issues/3741), both captured 2026-12-27T10:14:16Z, concern a local fixture and a reported summary. Neither establishes a hosted ranking decision. Publish the exact strings, the projection procedure and comparisons before and after projection per cutoff. Include the statement and eligibility hypotheses so a client can [specialize the guarantee](#composable-proof-architecture).

#### doubly-efficient-pir

A light client wants one record without revealing which one to either of two independent servers. How much work do the servers save per request once they have built their index?

Source · [Layr-Labs/doubly-efficient-pir](https://github.com/Layr-Labs/doubly-efficient-pir/tree/f21931ad5a240929bf973f0102e9ad9b93a38e26) `f21931ad5a240929bf973f0102e9ad9b93a38e26` captured 2026-12-27T10:14:16Z.

The pinned specification asks two noncolluding servers to support a stateless client with perfect correctness, information-theoretic privacy against one server and quasilinear storage. The six claims T (probes), S (storage), C (communication), P (preprocessing), U (online work) and L (client computation) must hold together for one construction and one parameter choice. The manual frontier uses `probe_growth` under `pir-server-work-v1`. After acceptance of all six bounds and the correctness, privacy and resource obligations, the selected field is U at zero-based index four, total online bit-work across both servers. Keep probe count T distinct.

For a proved envelope $U(n)=O(B_U(n))$, take the limit superior as n tends to infinity of the following ratio. The maximum in the numerator keeps small positive bounds and even zero away from a logarithm of zero.

$$\frac{\log_2(\max(2,B_U(n)))}{\log_2 n}$$

A loose envelope can conceal an excellent program. Publish the full six bounds, parameter choices, admission evidence and provisional mathematical assessment beside the [finite panel](#asymptotic-to-finite-scaling-coherence). The index alone leaves the crossover unresolved.

#### ecdsafail-challenge

A published key may need to stay safe for decades. Cheaper reversible point addition can lower one component of the quantum resources needed to put exposed public keys at risk. How many qubits must be available at once?

Source · [Layr-Labs/ecdsafail-challenge](https://github.com/Layr-Labs/ecdsafail-challenge/tree/a47300a2c2b9618daa705750b71ee862a2ee2961) `a47300a2c2b9618daa705750b71ee862a2ee2961` captured 2026-12-27T11:52:46Z.

The root manifest names a qubit–Toffoli product for a reversible point-addition task.

The product alone does not display peak width and Toffoli count separately.

Retain both reported coordinates beside the score.

That gives the [budget holder](#multi-regime-trade-off-mastery) the fields needed to apply an independent limit.

#### consensus-fast-public

Seven replicas must agree even when two send conflicting messages. Which delay can the fixed committee promise, and which delay did a simulation measure?

Source · [Layr-Labs/consensus-fast-public](https://github.com/Layr-Labs/consensus-fast-public/tree/4324f3d69b5fc155594e0782e3b9340a6e58491a) `4324f3d69b5fc155594e0782e3b9340a6e58491a` captured 2026-12-27T11:52:46Z.

The pinned specification separates the obligation to prove `Consensus.Certificate submission` in `Solution.lean` against the fixed `Consensus/` definitions from the observations collected in the evaluator.

The full track uses synthetic one-shot agreement latency at seven nodes over all 21 faulty pairs with four behavior weights of 40/20/20/20.

Take the worst decoy per behavior. Weight honest-behaving by 40 percent and crash, withhold and split-brain by 20 percent each. Round up once to integer nanoseconds after aggregation. The modeled initialization charge contributes to the latency of the last required honest commit.

The frozen profile does not estimate production-network latency.

Report each behavior beside the aggregate and distinguish the certificate scope from the simulated panel. A second researcher can use the [scope card](#model-fidelity-and-security-boundary-integrity) to design a network experiment while retaining the original result.

### Two frontier decompositions in practice

**Untangling a ceiling-constrained signature frontier.** [The signature rules](https://github.com/Layr-Labs/shrincs.golf/blob/79e069af35c6cc7b8ed2ebdb166ee297db099754/RULES.md) captured 2026-12-27T10:14:16Z rank entries first by signature bytes S and then by total program-image bytes A. If you shave a byte from the signature, how much verification headroom do you lose? If you shrink the image, can another team reuse the proof? The score gives us a convenient starting point for both questions.

Compare that contract with the [experimental draft](https://github.com/SHRINCS/shrincs-bip/tree/f1af5a76edaec3dc7330bad2a237c08b0f78fc1b) captured 2026-12-27T11:52:46Z. Its README marks the design as experimental. The specification explains how to reuse a hash midstate, and the reference program shows the key layout and prefix. A reader can use the following evidence to credit each contribution once.

| Credit | Evidence to publish | Limit of inference |
| --- | --- | --- |
| ΔM, scope | For a single user, record the 16 B public key and charge every HASH invocation n/64 compressions, even with a shared prefix. The draft's 48 B public key joins `pk_seed` and two roots. Block 1 of `T_sl` contains 16 seed bytes and 48 zero bytes, permitting same-seed midstate reuse. | Separate cards for cold and reused state. Measure the saving under each policy. |
| ΔA, structure | For coding or shared tree merging, publish matched representations and abstract counts across sizes with tariff and realization fixed. | Attribute only a reproduced difference. |
| Composable proofs | Publish reusable lemmas, interface assumptions, certificate scope and peak Lean kernel memory under matched build conditions. | Proof reuse and checking resources deserve separate credit outside S and A. |
| Δθ₀, tuning | Record keygen and signing compression tail budgets 395,263 and 3,744,996 separately. Report universal verification margins `200S − C` and `4121S − 5024N` for cycles C and verification compressions N. | Zero margin fits. Recompute both at each S and show neighboring workloads. |
| ΔI, realization | Compare an RV64IM bytecode interpreter and direct realization at fixed abstract work. Count four bytes per instruction plus embedded bytes across all three images, including repeated data. | Report cycle changes alongside image size. Runtime memory and proofs are outside A. |

Try S = 5,024 bytes and N = 4,121 compressions. Both sides of the compression test equal 20,703,904. One extra compression takes the margin from zero to −5,024. The cycle limit is independently 1,004,800. A smaller S tightens both tests, so a helpful report gives the reader enough information to replay both.

[Discussion #630](https://github.com/Layr-Labs/shrincs.golf/issues/630) raises the key-scope comparison and [discussion #861](https://github.com/Layr-Labs/shrincs.golf/issues/861) claims a soundness failure at revision `248bc2094066e6566975fd8dfd486af571b9af6d` and links a Lean proof. Both were captured 2026-12-27T10:14:16Z. We have not replayed the linked proof here. [Community guide #929](https://github.com/Layr-Labs/shrincs.golf/issues/929), updated 2026-12-15T04:42:04Z and captured 2026-12-27T11:52:46Z, indexes lineage, coding, tree merging and bytecode VM work. These pointers help us find ideas to test. Performance and proof-memory savings still need matched measurements. Keep proof evidence alongside the four savings terms so that a reusable lemma earns credit once.

**Separating consumer regimes.** Take the three coordinates of the copy example, then try the total prover cycles and opening-proof bytes of [commit.golf](https://github.com/Layr-Labs/commit.golf/tree/f86a4e12660e10b0256fd06587d6244048e03524) captured 2026-12-27T10:14:16Z and the average Toffoli count and peak qubit width of [ecdsafail-challenge](https://github.com/Layr-Labs/ecdsafail-challenge/tree/a47300a2c2b9618daa705750b71ee862a2ee2961) captured 2026-12-27T11:52:46Z. We borrow only the axis definitions. Every number below is invented in positive resource units. Give each row its own contract and one observation with all axes set to MIN.

Within a row, parse the numbers with `exact` on strings. Call `frontier(entries)` and then `frontier(entries, ceilings=(target,))`. For each bid compute `chebyshev(x, target, ideal)` with a zero ideal on every axis. Read across one row at a time.

| Consumer and target (Work, Space, Gamma for the quality floor) | Inputs in order | Products in order | Maximum ratios | Unbounded then bounded |
| --- | --- | --- | --- | --- |
| Quality floor (6,6,3) | Copy (1,1,30), Service (6,5,3), Spare (5,6,2) | No product used | 10, 1, 1 | Copy Service Spare → Service Spare |
| Balanced delivery, prover cycles / opening-proof bytes (6,6) | Fast (2,9), Balanced (6,6), Small (9,2) | 18, 36, 18 | 3/2, 1, 3/2 | Fast Balanced Small → Balanced |
| Width cap, average Toffoli count / peak qubit width (10,4) | Wide (3,8), Narrow (8,4), Slow (10,4) | 24, 32, 40 | 2, 1, 1 | Wide Narrow → Narrow |

Only Copy exceeds the quality limit, so the first buyer still has a choice. Service saves a bit of space while Spare uses less work and gives a shorter result. The second buyer can use only Balanced, even though each extreme costs half as much by product. The third buyer rules out Wide on width. Narrow and Slow both reach a maximum ratio of one, yet Narrow uses 8 units of work to Slow’s 10 at the same width of 4. Use the ratio to check fit and the original cells to compare feasible choices.

### Designing benchmarks for humans and automated harnesses

Consider the [OpenRSI collection](https://github.com/Layr-Labs/openrsi-problems/blob/33b19531888a7360dffb4d46db6af6df943075a7/README.md) and its [authoring guide](https://github.com/Layr-Labs/openrsi-problems/blob/33b19531888a7360dffb4d46db6af6df943075a7/docs/authoring.md), both captured 2026-12-27T10:14:16Z. The `ecdsa-sprint` example allows 20 minutes and USD 20. A harness produces a candidate. Only the prepared regular submission file crosses to a fresh local trusted scorer, which writes `/output/result.json` inside the evaluator. Its evaluated score is finite and nonnegative. An invalid result carries a reason. The `optimization` chart groups verified best-so-far checkpoints by model. A final-only run supplies one point at total model cost. That point tells us how the run ended. Earlier progress remains unknown.

Here are four ways to extend that record so a colleague can replay a decision.

1. **Describe the contract.** Publish a contract card covering workload, users, lifetime, state, inputs, guarantees, proof scope, counters, cache, tariff, equipment and sampling. Check scope before ranking and distinguish evaluator acceptance from harness compliance.
2. **Choose the panel.** Start with two ordered scales, preferably three including an intermediate point. Freeze the panel before comparison. Publish every row, since one new coordinate can break an old comparison (`panel_extension_splits`).
3. **Connect work to cost.** Pair an abstract operation count with a physical cost in declared units. Hold implementation fixed for ΔA and abstract design fixed for ΔI. Report proof resources separately.
4. **Show who can use the result.** Name consumer boxes and publish targets, ideals, units, direction, verified checkpoint costs and original exact strings or fractions alongside the trusted result. Show the raw frontier, filtered choices and largest ratio for each regime.

### What the kernel checks

The kernel rechecks every proof step independently against the definitions and assumptions. The 28 theorems verify the comparison rules. The seven benchmark systems each need their own verification.

The Clear Optical Rock-Quartz Prism represents one unsplit claim. The archive separates the checked results into 14 Seafoam-Teal Hexagonal Beryl columns for Dominance, 8 Golden-Amber Tabular Rhombic Topaz specimens for Quantization and 6 Violet-Cobalt Stepped Bipyramids for Attribution. The three cabinets hold $14 + 8 + 6 = 28$ theorems.

The library checks 28 public results in Lean 4.33.1 using only Init and local modules. The four groups below connect each rating question to the statements you can inspect.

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

**Order and guards.** Can I chain these comparisons? A reflexive and transitive base relation gives pointwise order and mutual comparison classes. If one cell witnesses a strict improvement, a reverse weak comparison is impossible. `guard_mismatch` rules out a guarded comparison when the keys differ. The person choosing the key determines what the guard can detect. The abstract index type may be empty. An experiment needs actual observations. `box_mono` keeps a weak improvement inside a feasible box. `corner_uneliminated` separates a failed challenge to a corner from the corner’s own failed fit. `panel_extension_splits` shows how an added cell can break a comparison.

**Monotone extension and rational scaling.** Can I append a derived field? `append_iff` says a monotone addition preserves and reflects weak comparisons. For fractions with positive denominators, multiply both sides by their positive common product to compare $a/b$ and $c/d$ by $ad$ and $cb$. Multiplying numerator and denominator by the same positive factor preserves the test. This gives a route from exact fractions to natural comparisons without approximation. For natural distances with z below t and at most x, `chebyshev_fit_iff` equates the distance test with x ≤ t.

**Collisions and trade-offs.** Can I display fewer digits safely? Send one and two to zero in the first coordinate. The pairs (1,1) and (2,1) tie afterward. The pairs (1,2) and (2,1) originally split the honors. After projection the second is strictly better, the phenomenon captured by `false_strict`. A strictly increasing projection on observed values avoids the collision. Check every adjacent distinct pair after sorting to establish that property on the observed chain.

**Savings.** Can I check the total without trusting the story? `telescope_four` supplies the endpoint calculation. `off_target_zero` turns the unchanged-row hypothesis into zero target-tuning credit there. Clear rational denominators by one positive factor across the five states of each cell and restore the unit afterward. Different factors at different stages could invent a saving on an unchanged quantity.

Inspect every axiom report. The permitted set consists of `propext`, `Classical.choice` and `Quot.sound`, including the possibility of no dependencies. The abstract statements leave the Python parser, exported data, upstream images and physical measurements to separate verification. That boundary tells a reader precisely where a new proof could extend the chain.

### Author checklist and reproducibility receipt

Try publishing enough that a different lab can find the first place it disagrees with you. Start with a blank directory and make a receipt that another person can fill in as they go.

| Item | Supply | Independent check |
| --- | --- | --- |
| Identity | Immutable revision, UTC capture, rules, artifact digest and dependencies | Resolve the revision and hash the artifact |
| Meaning | Population, state, guarantees, units, counters and floors | Establish eligibility and rebuild the key |
| Observation | Exact rows, workload order, seeds, equipment, raw ticks, repetitions and dispersion | Recompute the statistic and compare every cell |
| Decision | Budgets, directions, excluded resources and display precision | Rebuild the frontier before formatting |
| Explanation | All five states, bridge, target and control runs | Check off-target equality and signed totals |
| Replay | Commands, versions, expected output and limits | Save independent output and the first disagreement |

For a tiny arithmetic receipt use Python 3.11 or later with the package revision recorded in your receipt. Run these commands from the source checkout. Record the actual interpreter version and the complete output of each command.

```sh
python --version
python -m how_to_rate self-check
python -m how_to_rate concepts
python -m how_to_rate cases
```

Expect `{"ok":true}`, six guide records and seven cases in that order. For an independent numerical check the target and companion in the example should save five and seven. Keep the raw states with that expectation. Replaying a library example checks the installation. Attach the workload-specific commands and proof checks to reproduce an empirical result.

When someone makes an algorithm faster, what can the next researcher build on? Return to the station at sea. The two laboratories may still disagree about whether eight bytes are worth an extra second of waiting. They can share the decoder theorem, the awkward pair of readings that taught them its limit and a table that tells each station when it can afford to send. Tomorrow a third laboratory can add a row. That is a generous result to leave behind.
