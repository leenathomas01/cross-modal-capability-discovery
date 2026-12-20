# Exploratory research index

**Status (2026-12-20):** the exploratory phase is closed and paused. The next practical step is the **existing 000A feasibility pilot** (`experiments/000a-alien-ballroom/PILOT_RUN_SHEET.md`). Nothing in this index is built, preregistered or run, except 000A. The frozen 000A tree, evaluator, pilot bundles, schedules and seeds are untouched.

Source documents. Both are preserved unchanged, apart from one correction note in review 1:

- `2026-12-20-astra-observability-review.md` (**review 1**): architecture assessment, GPT-6.3 Astra inventory, directions, 000C design.
- `2026-12-20-allocation-and-representation-review.md` (**review 2**): two-gap decomposition, 000F / 000G / 000D-0, 000C refinements, two-track roadmap.

Accepted: the two-track roadmap, the two-gap decomposition and amortization-based analysis, and the numbering below. Where this index and a review differ, this index records the later decision. The review text stays as the record of how the decision was reached.

---

## 1. Experiments

| ID | Track | Purpose | Depends on | Operational gate before LLM arms | Status |
|---|---|---|---|---|---|
| 000 Ballroom | X | Original physical CAD / depth / imagery design | Qualified physical dataset | Dataset qualification (`experiments/000-ballroom/datasets.md`) | Design only; no dataset qualified |
| **000A Alien Ballroom** | X | Can frozen models recover unfamiliar composable conventions and export transplantable translation artifacts? | — | 12-session pilot (operational go/no-go only; not hypothesis testing) | **Frozen (eval 1.2); pilot pending** |
| 000B Compositional generalization | X | Unseen combinations of 000A components from minimal calibration (option F-b, E002-R) | 000A Stage D closed; own secret seed | Preregistration; same sandboxed evaluator | Proposed |
| 000D-0 Audio channel characterization | X | Native audio vs identical numeric arrays (familiar and alien conventions); which channel the system picks | None (independent) | Lossless stimulus equivalence verified; audio input available on the account | Proposed; small characterization, not a hypothesis programme |
| 000D Echo Ballroom | X | Room geometry from echoes / impulse responses; identifiability grounded in published theory | 000D-0 informative (not required to be positive); may reuse 000C broker | Identifiability classes verified for the room family used; classical echo-geometry baseline running | Proposed; **scientific value independent of 000C** |
| 000E Occluded collision (AV) | X | Dynamic hidden events constrained by audio + video | 000C/000D outcomes | Enumerable event space; alien sensor conventions | **Deferred** (too many simultaneous variables; prior-knowledge confound) |
| E001–E005 cross-domain | X | Electronics, mechanisms, symbolic dynamics, music, software (`research/next-experiments.md`) | Some support for H4 | Per-family pairing and baseline qualification | Candidate families only |
| **000C Query Ballroom** | O | Active observability: priced impoverished menu, exact posterior, futility vs partial unidentifiability, exported value estimators | 000A pilot passes operationally | Non-LLM gate: exact posterior validated against brute force; greedy EIG beats random at low cost budgets; passive needs ≥ 2× cost to match | Proposed (review 1 §7, refined in review 2 §6) |
| 000F Encoded Evidence | O | Representation utility at verified fixed information; instance- and mechanism-level amortization (§2) | 000C non-LLM gate (reuses broker / ledger) | Non-LLM gate: optimal action varies across tiers; strong caching / batching / conventional baselines don't already dominate | Proposed (review 2 §4, amended in §2 here) |
| 000G Allocation | O | Which binding gap (ingestion, representation, computation, world information, value, structure) a system addresses | 000F shows measurable allocation variance | Non-LLM gate: oracle choice varies across classes; best fixed heuristic has high regret | Conditional proposal |
| **Bridge analysis** | X ↔ O | Measure 000A translation artifacts as reusable representation changes (§2) | 000A Stage D artifacts exist | Analysis only; no new sessions; baselines in §2.4 | Proposed |

**Order and gates.** One new construction at a time. 000D-0 may run whenever convenient and doesn't wait for Track O. 000C/000F/000G each require a passing non-LLM gate. A failed gate is recorded as a negative finding, not quietly redesigned.

---

## 2. Amendment to 000F and the bridge: instance- vs mechanism-level amortization

### 2.1 Two kinds of reuse

- **Instance-level amortization:** transform one dataset once, then answer Q queries about it.
- **Mechanism-level amortization:** discover a transformation once, freeze it, and apply it to N unseen instances of varying diversity. **This is the axis closest to the repository's original objective.**

### 2.2 Cost accounting (reported separately, never only as a total)

For a frozen operator T applied to instances i = 1…N with Q_i queries each:

C_total = C_disc + Σᵢ [ C_xform(i) + Σ_q C_inf(i, q) ]

| Term | Meaning |
|---|---|
| C_disc | One-time cost to discover and freeze T (session tokens, calibration, search, executor time) |
| C_xform(i) | Per-instance cost of applying frozen T |
| C_inf(i, q) | Marginal inference cost per query on the transformed evidence |

Break-even points, computed per arm against the strongest baseline:
- **Q\*** (instance level): smallest Q where C_xform + Q·C_inf(T) < Q·C_inf(raw).
- **N\*** (mechanism level): smallest N where C_disc + N·(C_xform + Q·C_inf(T)) beats (i) per-instance rediscovery and (ii) the best conventional preprocessing + solver.

### 2.3 Experimental axes (kept distinct)

1. **Q**, queries per instance.
2. **N**, the number of unseen instances.
3. **Diversity D** of those instances, in increasing order:
   - D1: same convention, new rooms (000A T4a);
   - D2: unseen combinations of known components (000A T4b / 000B);
   - D3: shifted instance distribution (room size, sensor layout) within the operator's declared domain;
   - D4: outside the declared domain (expected failure; tests whether the operator flags it).

Q and N aren't interchangeable. Mechanism-level claims require N > 1 *and* at least D2.

### 2.4 Baselines that must not be confused with mechanism reuse

- **Caching / memoization** of raw-solver results within an instance (instance-level reuse without any representation).
- **Batching** all Q queries into one pass.
- **Conventional preprocessing** applied fresh per instance (generic decoders, index rebuilding, standard search).
- **Conventional solver with its own amortized index or precomputation.**
- **Per-instance rediscovery** (the 000A "scratch" arm generalized).
- **Monolithic operator** (whole-artifact reuse without decomposition) and **wrong-convention operator** (negative control).

A mechanism-level reuse claim needs the frozen operator to beat per-instance rediscovery *and* the best conventional preprocessing at matched **total** cost including C_disc, on held-out instances at D ≥ D2.

### 2.5 Qualifications retained

1. **Representation utility can exist for a single query** (Q = 1, N = 1): a transform can make one inference cheaper than direct computation. Amortization is an experimental axis, not the definition of representation utility.
2. **Information equivalence includes uncertainty about the encoding convention itself.** If the convention is unknown, the evidence is informative about θ only once marginalized over the convention prior. Identifying the convention belongs to the **epistemic gap** (calibration pairs are evidence about it), not to representation utility. "Equivalent encodings" means same evidence *under the same convention uncertainty*.
3. **Prefer non-security reversible mathematical and geometric transformations** (index permutations, coordinate changes, rotations and reflections, projection models, modular / affine re-indexing, packing and interleaving) with **empirically measured** computational asymmetry. **This supersedes review 2's keystream (XOR) family and keyed tier T3.** The "information present but inaccessible" tier is redefined as a combinatorial composition space whose *measured* search cost for the named reference solvers exceeds the budget. That's an empirical claim, not a hardness or security claim.
4. **Exact environment references vs estimated values.**
   - *Exact:* consistent hypothesis sets, posteriors under declared priors, Shannon quantities, observation EIG in finite deterministic environments.
   - *Estimated:* the value of additional computation or representation for a particular bounded solver, from measured cost/accuracy curves. Always report which kind each number is.
5. **Bounded-observer information measures** (V-information, epiplexity) are distinct from classical Shannon information. They're relative to a stated solver family and estimated, not exact. Shannon equality across encodings doesn't imply equal usable information, and the analysis must keep the two vocabularies separate.

---

## 3. Preserved disagreements, objections and negative findings

Not resolved by acceptance of the roadmap. Kept here so they're visible:

- **Premise challenge (review 1):** strengths-first framing points to perception, but Astra's documented strengths are coding, agentic work and persistence. Perception should be an ablation, not a foundation. Astra is one arm in a cross-model design, not the subject. H5 is unreachable with Astra (no fine-tuning).
- **The observability idea may be strongest when less multimodal at first** (review 1). Recorded as disagreement with the original brief; Track X keeps the multimodal line alive.
- **Policies may not transfer across menus:** an "observability grammar" may be a property of instruments, not phenomena (review 1 §9).
- **Representation vs computation is solver-relative;** hidden re-encoding in reasoning makes action labels unreliable; cost exchange rates are arbitrary; "rational stopping" is undefined without a declared utility; heuristic collapse could empty the four-way distinction (review 2 §8).
- **Novelty limits:** active experiment selection by LLMs is established (BoxingGym, DiscoveryWorld, Kuroki et al., Model Discovery Agent, BED-LLM). The informational-vs-computational distinction dates to Larkin & Simon (1987). Value of computation dates to Russell & Wefald. Code-vs-text choice by LLMs was studied by Chen et al. (ICLR 2025) and CodeSteer. Any contribution is methodological and uncertain.
- **Feedback insensitivity** (Gupta et al.): shuffled-outcome and shuffled-transform-output controls are mandatory.
- **000A negative-results register N1–N8 and errata E001–E004** stand as recorded in `experiments/000a-alien-ballroom/RESULTS.md` and `audit/errata.md`.
- **Review 1 correction:** audiovisual timing *is* described in the Astra announcement (illustrative examples, no quantitative accuracy). Original line kept with the correction note.
- **The system card was only partially readable** during review 1. The multimodal capability tables weren't extracted. Re-verify the inventory before any Astra-specific protocol.

---

## 4. Pause

No further exploratory expansion until the 000A pilot has run and its operational go/no-go is recorded. The next documents to change should be the 000A pilot records, not this index.
