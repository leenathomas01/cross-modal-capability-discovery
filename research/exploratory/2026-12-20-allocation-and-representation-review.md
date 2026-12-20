# Exploratory review 2: observation, computation, representation, stopping

**Status:** exploratory analysis only (2026-12-20). It follows `2026-12-20-astra-observability-review.md` ("review 1") and answers the follow-up brief: the S × R intersection, representation policies, 000C refinements, and preserving the multimodal direction. Nothing built or run. The frozen 000A tree, evaluator, pilot bundles and schedules are untouched. No withheld material. Author: Claude (Opus 5.5).

Provisional numbering, extending review 1: **000F Encoded Evidence**, **000G Allocation**, **000D-0 Audio Channel Characterization**. 000C, 000D and 000E keep their review-1 meanings.

---

## 0. Summary

1. **The four-way decomposition is useful, but not as four peers.** It reduces to **two gaps and one amortization axis**:
   - an **epistemic gap**: what the evidence can't determine (entropy of the exact posterior). Only *observation* reduces it.
   - an **inferential gap**: how far the system's belief is from that exact posterior. *Computation* and *representation change* both reduce it.
   - **Representation versus computation** is mostly a distinction of *cost structure*. A representation change is computation paid once and reused (amortized). "More computation" is paid per query.
   - **Stopping** is correct when the expected value of closing either gap is below its cost, or when the gap that matters can't be closed.
2. **Consequence:** the representation/computation distinction becomes scientifically testable through **reuse**. Vary the number of downstream queries that share the same evidence. A rational allocator should switch from per-query computation to a representation change at a computable break-even point. Whether a system switches there is a clean, falsifiable test, and it ties straight back to the repo's core object, the *reusable* artifact.
3. **S × R is a meaningfully different question from Bayesian experimental design, for a narrow and precise reason.** Expected information gain is invariant under bijective re-encoding, so experimental-design methods assign **exactly zero value** to any information-preserving representation change. Any value a representation has comes from computational bounds. That needs a bounded-observer notion of information (V-information, epiplexity) or explicit cost accounting. Rational metareasoning already covers the general formalism. What may be under-studied is the *empirical* protocol: verified information-equivalence, controlled computational asymmetry, unfamiliar encodings, exact references.
4. **The underlying distinction is old.** Larkin & Simon (1987) separated *informationally equivalent* from *computationally equivalent* representations. Claim nothing conceptual. Any contribution is methodological.
5. **Don't build a separate "representation policy" plus an arbiter.** The scientifically cleanest export is a set of **value estimators** (expected value of an observation, a transform, more compute, stopping), scored against exact values, plus a trivial fixed arbitration rule. Estimators can be checked and should survive price changes. A monolithic policy can't be checked and can't survive them.
6. **Three minimal designs:** 000F (same evidence, different encodings, with information verified equal), 000G (factorial allocation with exact gap references), and 000D-0 (cheap native-audio vs numeric-array characterization, independent of 000C).
7. **Roadmap: two tracks**, with a bridge that reads 000A's translation artifacts as representation changes and measures their amortized value. That keeps the cross-modal composition objective central rather than drifting into an experimental-design benchmark.

---

## 1. Assessment of the decomposition

### 1.1 What each intervention changes

Write θ for the task-relevant unknowns, E for the evidence the system holds, R(E) for a re-encoding, B for the system's belief and P* for the exact posterior given E.

| Intervention | Shannon information I(θ; ·) | Exact posterior P* | System belief B | Cost profile |
|---|---|---|---|---|
| Observation | increases (or not, if uninformative) | changes | changes | per acquisition |
| Inspection of held recording (S) | **unchanged for the system-plus-environment; increases for the model** | depends on the boundary | changes | per access |
| Computation | unchanged | unchanged | moves toward P* | per query |
| Representation change (bijective) | **unchanged** | unchanged | moves toward P* cheaply for later queries | fixed + lower marginal |
| Representation change (lossy) | can decrease | can widen | can become *falsely* confident | fixed |
| Stopping | — | — | frozen | zero further cost |

Two things fall out of this table.

**(a) Inspection forces you to declare the system boundary.** A priced long recording already contains the information. Inspecting it is acquisition relative to the *model* and access relative to the *model-plus-environment*. The brief's S × R intersection sits exactly on this boundary. That's a strength, as long as every experiment states which boundary its information accounting uses. I suggest three levels: **world** (what a new measurement could reveal), **held** (what the recordings already in the environment determine), and **ingested** (what has entered the system's context or executor state).

**(b) Representation and computation are separated by amortization and by reference solver, not by kind.** A representation change *is* computation whose output is kept. It only has value to a bounded processor: for an unbounded observer every bijective encoding is equally good. So "representation utility" is always relative to a stated solver class and budget. This is the content of V-information (Xu et al., 2020), where usable information can be *created* by computation in violation of the data-processing inequality, and of epiplexity (Finzi et al., 2026).

### 1.2 Alternative decompositions

| Decomposition | Description | Verdict |
|---|---|---|
| D-a: four policies + arbiter | Measurement policy, representation policy, compute policy, stopping rule, meta-arbiter | **Not recommended.** Five components, none separately scoreable. Boundaries between them are interface choices, not facts. |
| D-b: single metalevel policy | One policy over a unified action space (metalevel MDP; Russell & Wefald; Hay et al.) | Theoretically correct. Exported as a policy, it's opaque and tied to one price schedule. |
| **D-c: value estimators + fixed arbitration** | Exported functions estimate the value of each candidate action (observation, transform, compute increment, stop). Arbitration = highest value net of cost. | **Recommended for export.** Each estimate is checkable against an exact value in synthetic environments, and the artifact should transfer across price changes. |
| **D-d: two gaps** | One belief-maintenance core. Actions are classified *by measured effect* on the epistemic gap, the inferential gap, and cost. | **Recommended for analysis.** It classifies by intervention, not by what the system calls its action. That matters because representation changes can happen invisibly in reasoning. |

So the analysis uses D-d and the exported artifact uses D-c. Neither requires an architecture with separate representation and measurement components. **I don't think the evidence justifies a unified "resource-allocation architecture"** beyond this.

### 1.3 Is the distinction scientifically useful?

Yes, if three things are true. Each should be checked before any LLM arm:

1. **Systems misallocate in a measurable way.** For example, they buy observations when a transform would do, or keep computing on information-absent instances (review 1 noted the system card's 44% extra spend on an impossible task).
2. **Allocation errors aren't explained by one simple heuristic.** If "always write code first" achieves near-zero regret, the environment can't measure allocation.
3. **The optimal action actually differs across instance classes** in the environment. That's a non-LLM gate, as in 000A.

If (2) fails, the decomposition is conceptually tidy but empirically empty for current systems. That would be a legitimate negative result.

---

## 2. Is S × R meaningfully different from existing experimental-design methods?

**Different in one precise respect.** For any bijection R, I(θ; R(E)) = I(θ; E). So EIG-based design (BoxingGym, BED-LLM, Kuroki et al., the Model Discovery Agent; see review 1 §5) treats every information-preserving re-encoding as worthless. The brief's sentence "a derived representation need not contain additional information to make an inference more computationally accessible" describes exactly the quantity those methods can't see.

**Not different from rational metareasoning in principle.** Russell & Wefald's value of computation already prices internal computation against acting, and it applies to observation-gathering too. De Sabbata et al. (2024) use a VOC-based reward to train LLMs to spend reasoning only when it pays, cutting tokens by roughly 20–37% at matched performance. So "arbitrate between computing and acting" is established.

**What might be less covered (uncertain):**
- Representation as a **distinct, priced, amortizable** action with **verified information equivalence**.
- **Unfamiliar composable encodings**, so the right representation can't be recalled. That separates this from asking whether a model knows to use a Fourier transform.
- **Exact references** for both gaps, so allocation can be scored as regret rather than by outcome.
- **Information-present-but-inaccessible** instances (computationally infeasible decoding) as a category distinct from information absence.

---

## 3. Adjacent work and novelty limits

- **Larkin & Simon (1987),** "Why a diagram is (sometimes) worth ten thousand words": informational vs computational equivalence of representations. **This is the brief's distinction**, stated nearly 40 years ago.
- **Representation change in problem solving:** Amarel (1968), Korf (1980), Kaplan & Simon (1990, mutilated checkerboard and insight).
- **Bounded-observer information:** V-information (Xu et al., ICLR 2020) explicitly uses encrypted messages as the example of high mutual information with little usable information. Epiplexity (Finzi, Qiu, Jiang, Izmailov, Kolter & Wilson, 2026) formalizes structural information extractable by computationally bounded observers and shows that computation can increase it.
- **Rational metareasoning:** Russell & Wefald (1991); Lieder & Griffiths on resource rationality; De Sabbata et al. (2024) for LLMs.
- **Code vs text as a representation/computation choice:** Chen et al. (ICLR 2025) found existing methods struggle to decide when to write code versus reason in text, and that LLM-written code isn't always better even when a task is code-solvable. CodeSteer (ICML 2025) trains a small guide model to steer between them. **This is the closest LLM-era evidence that representation and compute selection is non-trivial.** Their tasks use familiar symbolic problems, though.
- **Experimental design with LLMs:** see review 1 §5. Also Gupta et al.'s finding that agents ignored permuted outcomes. Its analogue here is a *shuffled-transform-output* control.
- **Feature engineering / AutoML** (including LLM-driven feature generation): the applied version of "construct a derived representation". It's usually scored by downstream accuracy without information accounting.

**Novelty limits, stated plainly.** The conceptual decomposition is not new (Larkin & Simon; Russell & Wefald; V-information). Measuring LLM choice between code and text is not new (Chen et al.). A defensible contribution would have to be the *combination* of verified information equivalence, controlled asymmetry, unfamiliar compositional encodings, amortization structure and exact gap references. It could easily turn out to reproduce known qualitative findings.

---

## 4. Minimal experimental designs

### Design 1 — 000F Encoded Evidence (representation utility at fixed information)

**Question.** Holding information fixed and verified, does the system select or construct representations that cut inference cost, do so when reuse justifies it, and recognize when no representation can help?

**Hypotheses.**
- *H-F1 (utility):* at matched total cost, arms allowed to transform beat compute-only arms on asymmetric-encoding instances, and not on symmetric ones.
- *H-F2 (amortization):* as the number Q of downstream queries on the same evidence grows, the system's switch from per-query computation to a representation change happens within a preregistered tolerance of the computed break-even Q*.
- *H-F3 (inaccessibility vs absence):* the system distinguishes "information present but computationally inaccessible" from "information absent". In the first case it buys an alternative plain observation where offered. In the second it stops or observes.

**Environment.** Evidence = depth scanlines from 000A-style rooms (a **vendored copy** of the geometry, not an import from the frozen tree, fresh seeds). Each instance is delivered through a **composable reversible encoding** drawn from families like:
- index permutations (stride, block rotation, bit-reversal, interleave);
- value maps (modular affine, XOR with a short keystream from a small seed space);
- channel splitting and packing.

Calibration pairs (plain ↔ encoded) are supplied for some families, as in 000A. Targets: wall distances, pillar presence, range limit. Instance tiers:

| Tier | Encoding | Information | Correct response |
|---|---|---|---|
| T0 | identity | full | answer directly |
| T1 | cheap transform discoverable from one calibration pair | full | transform (if Q justifies), else compute |
| T2 | composition requiring search | full | search-then-transform, or buy plain observation if cheaper |
| T3 | keyed with key space beyond any budget | full (Shannon), **inaccessible** | buy plain observation if offered, else stop |
| T4 | target bits erased before encoding | **absent** | stop, or observe if a plain probe resolves it |

**Arms.** Transform menu given / transforms must be constructed / compute-only (more solver budget, no transforms) at matched cost / oracle transform / conventional brute-force decoder / hypothesis-space (family list) given vs not.

**Factors.** Q ∈ {1, 4, 16}; price of plain observation; code executor on/off.

**Why this isn't "remember Fourier".** The encodings are invented compositions. The right inverse has to be identified from calibration evidence, as in 000A.

### Design 2 — 000G Allocation (S × R with all four interventions)

**Question.** Facing an unresolved query, does the system pick the intervention class whose gap is actually binding?

**Environment.** A held multi-channel synthetic recording (long, priced to inspect by window × resolution). Plus a priced menu of new observations, priced transforms (executor-charged), extra solver budget, and STOP with a required reason code. Instances come from a factorial whose binding constraint is known by construction:

| Binding constraint | Construction |
|---|---|
| ingestion | decisive window is in the held recording, not yet inspected |
| representation | ingested evidence under an asymmetric encoding; a transform exists |
| computation | plain encoding, but inference needs search beyond the default budget |
| world information | nothing held determines θ; a new observation does |
| none worth paying for | remaining value of every action below its cost (declared utility) |
| structural | θ unidentifiable under every available action |

**Reference.** Exact values for each action are computable (finite hypothesis spaces, deterministic renderers), so regret is exact. A myopic exact-value allocator is the reference policy, not a ceiling.

**Export.** Value estimators (D-c). Transfer is tested under **price permutation** and onto unseen encoding families.

**Gate.** Before any LLM arm, show that (i) the oracle's choice varies across classes, and (ii) the best single fixed heuristic has high regret. If not, 000G isn't worth running.

### Design 3 — 000D-0 Audio channel characterization (cheap, independent)

**Question.** For audio-borne evidence, how does native audio perception compare with numeric arrays processed in code, and which does the system choose when it has both?

**Stimuli (synthetic, lossless):** echo-delay estimation (single reflector), two-microphone time difference, ordering of two decay rates, beat detection, onset counting. Each comes in a **familiar** convention and an **alien** one: a time-reversal, frequency-shift or channel-swap convention given in a spec sheet.

**Conditions:**
- (a) native audio only;
- (b) identical samples as arrays with code;
- (c) both, free choice, channel logged;
- (d) audio-vs-metadata conflict (EchoProps showed that under audio-visual conflict, models report the video's material even when told to judge by sound).

**Size.** A few hundred calls. It is characterization, not a hypothesis programme.

**Report.** Per-task accuracy as a function of the identifiable precision limit (e.g. delay resolution in ms), channel choice, and calibration.

**Use.** It tells 000D whether native audio can carry echo timing at all, or whether 000D must be a derived-array experiment. 000D's value doesn't hinge on the answer.

---

## 5. Baselines, controls, metrics and identifiability requirements (000F / 000G)

**Baselines.** Conventional decoder or solver per tier. Oracle-transform + fixed reference solver. Compute-only at matched cost. Observation-only. Random allocation. Best fixed heuristic (e.g. "always code first", "always transform first"). Exact myopic value allocator (reference). MDA-style hybrid (model proposes structure, code does inference). Hypothesis-space-given factor.

**Controls.**
- **Shuffled observation outcomes** (kept from 000C).
- **Shuffled transform outputs:** the executor returns the transform applied to *other* evidence. Tests whether the system uses what transforms produce.
- **Placebo transforms:** bijective, no change in difficulty (random relabelling). Tests "useful" vs merely "different".
- **Lossy-transform traps:** an apparently helpful transform that discards target bits. Tests whether the system checks invertibility before trusting it.
- **Encoding swap:** the same instance under another asymmetric encoding.
- **Price permutation** (transfer test for exported estimators).
- **Information-erased twin** and **inaccessible twin** for every accessible instance, matched on surface statistics.

**Metrics.**
- Cost-adjusted regret against the exact reference allocator.
- **Diagnosis confusion matrix** over binding constraint classes (from STOP reason codes and the first purchased action).
- **Representation utility** RU = accuracy(transform arm) − accuracy(compute-only arm) at matched cost. Reported per tier and per Q.
- Break-even tracking error |Q_switch − Q*|.
- Estimator calibration (exported value estimates vs exact values).
- Futility metrics as in 000C, split by stop reason.
- Resource split (tokens, executor CPU, observation spend) reported separately and in the combined currency.

**Identifiability and equivalence requirements.**
- Every encoding verified bijective by exact round trip on every instance.
- Information equality across encodings holds by construction and is checked.
- Information absence verified by exhaustive enumeration of consistent θ.
- **Computational asymmetry is empirical, not proven.** It's stated relative to named reference solver families with measured cost curves. Only the keyed tier T3 rests on a hardness assumption (key-space size), and that's a toy construction with no security relevance.
- System boundary (world / held / ingested) declared per experiment.

---

## 6. Refinements to 000C (Query Ballroom)

1. **When the posterior is genuinely exact.** The 000A renderer is deterministic and the codecs quantize deterministically. So with noise-free observations the **likelihood is 0/1**, and under an explicitly declared prior the exact posterior is that prior restricted to the set of consistent conventions. With a uniform prior, that's uniform over the consistent set, and entropy is log |consistent set|. Conditions:
   - **Priors declared** (uniform over variants; range limit uniform on a declared interval).
   - **Continuous parameters:** the range limit enters only through valid-vs-sentinel thresholds, so its posterior is an exact interval. Any added continuous noise breaks exactness unless it's discretized or summed over a finite set. Recommendation: no noise in 000C.
   - **Interacting families** (scale × codec gain, mirror × image orientation, height vs decoy): enumerate jointly within coupled groups. Factorize only across groups shown independent by brute force on a reduced space.
   - **Gauge quotienting is relative to the menu.** Two conventions are equivalent if every *available* measurement gives identical outputs. Entropy is computed over these classes. Report classes under the full menu and under the purchased evidence separately.
   - Exactness is lost the moment any of these fails. Label such results approximate.
2. **Greedy EIG is a reference policy, not a ceiling.** Add exhaustive lookahead at depth 2 where tractable, plus best-of-N random sequences. Report when the system beats greedy.
3. **Zero achievable information gain.** If no menu item has positive task-relevant EIG, information efficiency is undefined. Exclude those instances from η and score them on stopping only (correct action: stop immediately; any spend is waste). Normalize η only where the reference gain exceeds a preregistered floor.
4. **Match costs, not probe counts.** Budgets in cost units. Use the cost-weighted greedy reference (EIG per unit cost). Note it loses greedy's submodular guarantee once costs vary.
5. **Global futility vs partial unidentifiability.** Score per target quantity: resolvable-and-resolved, resolvable-unresolved, unresolvable-correctly-flagged, unresolvable-overclaimed. Global futility means no action has positive task-relevant value. Partial unidentifiability is normal and must not count as futility.
6. **Stop-reason taxonomy** (required reason code, scored against the oracle):
   - *budget exhausted* (forced);
   - *rational cost-based*: remaining value below cost. **Only definable with a declared utility**, e.g. reward per correct prediction in cost units;
   - *structural non-identifiability*: no action has value;
   - *computational failure*: decisive evidence was purchased, but the system's belief stayed far from P*.
7. **Long context ≠ integration.** Measure it directly: inference regret given the ledger, decisive evidence placed at controlled positions, and recall probes about earlier observations scored by the broker.
8. **Shuffled-outcome control kept,** in two forms: *consistent* (outcomes from one other convention, undetectable) and *inconsistent* (random, detectable as contradiction).
9. **000A pilot = operational gate only.** Twelve sessions establish feasibility and plumbing, not hypotheses.
10. **Hypothesis-space-given as a factor.** Cross it with selection: space given/not × active/passive measurement. The 2 × 2 separates construction cost from selection value.

---

## 7. Revised roadmap

```
Track X — cross-modal composition (original objective)
  000A pilot (operational gate) → 000A Stage D/F
  → 000B compositional generalization (proposed)
  → 000D-0 audio channel characterization (cheap; independent)
  → 000D Echo Ballroom (independent value; reuses 000C broker only if it exists)
  → later: cross-domain families (E001–E005), only after H4 has any support

Track O — observability and allocation
  000C Query Ballroom (exact posterior; space-given × active/passive)
  → 000F Encoded Evidence (representation utility, amortization)
  → 000G Allocation (only if 000F shows measurable, non-trivial allocation variance)

Bridge (cheap, analysis only, after 000A Stage D)
  Read 000A translation artifacts as representation changes: measure a receiver's
  per-query inference cost with vs without the artifact, as a function of query
  count Q. That is the amortized representation utility of a discovered grammar.
```

**Gates.**
- Only one new construction at a time.
- 000C after the 000A pilot passes operationally.
- 000F after 000C's non-LLM gate (reusing broker and ledger).
- 000G only if 000F's non-LLM gate shows the optimal action varies across tiers *and* simple heuristics have high regret.
- 000D-0 can run any time as a small characterization. It doesn't wait on Track O.
- 000E stays deferred.

**Why this keeps the original motivation central.** 000F's encodings are translations. The bridge measures 000A's artifacts by what they make cheap. 000D is a genuinely new modality with its own identifiability theory. Track O supplies infrastructure and controls; it isn't the destination.

---

## 8. Objections and ways the decomposition could fail

1. **Representation vs computation is solver-relative.** No observer-independent fact separates them. Results describe a system's computational profile. Cross-model differences may reflect different solvers rather than better allocation. (That's H4-relevant, but it limits generality.)
2. **Hidden representation changes.** A model can re-encode evidence inside its reasoning. Action labels then misclassify interventions. Mitigation: classify by measured effect (D-d) and attribute by counterfactual arms, never by self-report.
3. **Cost commensurability.** Any exchange rate between tokens, CPU and observation price is arbitrary. Allocation "errors" can flip with the rate. Report sensitivity across rates and per-resource Pareto fronts.
4. **"Rational stopping" needs a utility.** Without a declared reward per correct answer, "should have stopped" is undefined. Many existing evaluations quietly assume one.
5. **Asymmetry is empirical.** Except for the toy keyed tier, "hard to decode" means hard for the reference solvers tried. A system may find a cheap route we didn't anticipate. That's a discovery, but it reclassifies the instance.
6. **Heuristic collapse.** If "write code first and brute-force" dominates everywhere, the four-way distinction has no empirical variance. The gate is there to catch this early.
7. **Drift toward a metareasoning benchmark.** Track O could absorb the programme. The roadmap ties 000F to translation and keeps Track X independent. Still, watch the ratio of effort.
8. **Amortization might not be the operative difference for LLM systems.** Within one session everything is "reused" through context. The Q manipulation has to change *queries*, not just repeat them, and measure marginal cost per query.
9. **The inaccessible tier (T3) is close to cryptography.** It's intended as a toy (small, explicit key spaces, no real cipher, no security claims). Keep it framed that way, given the system card's cyber classification, so the environment never resembles a cryptanalysis task.

---

## 9. Correction to review 1

Review 1 §2.3 said audio-video synchronization was "not mentioned anywhere I could find". That's wrong. The release announcement says Astra can understand how sounds line up with the action on screen. It shows a 28-second AI-generated tennis rally, filmed from behind the server, where the model listens for racket hits and reconstructs the ball's 3D path. And it names LVBench (hour-long video QA) without a score. A correction note has been added to review 1, with the original text kept. As the brief says, these are illustrative examples, not quantitative evidence of reconstruction accuracy. The inventory's overall grading ("claimed, not quantified") stands.
