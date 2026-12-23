# 000H Shifting Ballroom: independent research review

Dec 22, 2026 · @Leena

Reviewed by Claude (Opus 5.6) against repository commit `f2eed3e`. Exploratory only: the repository was not modified, no harness was built, and no language model was tested.

## Verdict

**Reject 000H as proposed, and keep one question from inside it.** Its six perturbations mostly restate conditions the repository already has or has proposed. A one-line conventional rule handles most of the rest once the hypothesis space is known.

The question worth keeping is narrower:

> When new evidence contradicts an inherited artifact, was the artifact never entitled to that component, or was it right then and obsolete now?

The two cases can present identical code and identical new evidence, yet need different corrections to *past* predictions. Only a record of what the original evidence established can separate them. That makes this a question about artifacts, which is what this program studies.

**Recommended next steps**

1. Run the 000A pilot. Add nothing before it.
2. After 000A Stage D, audit whether submitted manifests correctly mark what their evidence did and did not establish. This needs no new sessions.
3. Build the matched-twin experiment described below only if that audit is informative.
4. Do not build the inheritance chain now.

## Fit with the existing program

000H is a recombination of existing conditions plus one new demand: deciding which condition you are in without being told.

| Proposed perturbation | Closest existing condition | What is left over |
| --- | --- | --- |
| Information-preserving re-encoding | 000A frame gauge; 000F encodings | A natural case where the right update is none |
| Evidence resolving an unknown | 000A range-limit intervals; T5; 000C | Whether the artifact said it was unknown |
| Invalid observations | 000A shuffled pairs; 000C single-fault corruption | Little |
| Change in the world | New room with new CAD: 000A T4a. Stale CAD: a mispaired observation | Scope: this room only, or all rooms |
| Change in convention | 000B, at a smaller distance from the old convention | An old artifact that is mostly right |
| Unresolvable ambiguity | 000A T5; 000C futility subset | Little |

The overlap with 000B is the most important. 000B already gives a receiver its own frozen artifact plus one calibration view of a new combination. Its combinations differ in at least four families; 000H’s convention change is the same setup at a distance of one.

The leftover demand is **fault detection and isolation**: did something change, which part, and does it apply beyond this instance? That is a different class of problem from discovering a translation. It belongs beside H3 (artifact contribution and transplant), not as a new rung on the hypothesis ladder.

## Feasibility calculation: a simple rule nearly solves it

This was a throwaway script using the public 000A code as read-only input, with new seeds. Each of 1,960 trials took a correct old artifact, one new view, and an exhaustive search of the convention library for everything consistent with that view. Each surviving hypothesis was then scored on new rooms with the 000A T1 metric.

Three policies were compared. *Smallest change* means: keep the artifact if it fits, otherwise adopt the nearest convention that fits, and hold if nothing fits.

| What actually happened | Trials | Never update | Refit from scratch | Smallest change |
| --- | --- | --- | --- | --- |
| Nothing | 200 | 1.00 | 0.85 | **1.00** |
| One component changed | 924 | 0.35 | 0.85 | **0.97** |
| Two components changed | 200 | 0.13 | 0.84 | **0.93** |
| Four components changed | 200 | 0.03 | 0.83 | **0.88** |
| Observation from the wrong room | 200 | 1.00 | 1.00 (held) | **1.00** (held) |
| Unrecorded pillar in the room | 200 | 1.00 | 0.88 | **1.00** |

The remaining 36 trials changed only the coordinate frame. The old artifact still predicted perfectly in all 36, so “no update” was correct although the encoding had visibly changed.

**What this shows**

- **Preservation has real value here.** One view rarely pins down the whole convention, so discarding the old artifact costs about 0.12 to 0.15 when little has changed.
- **Locating a noticed change is easy with the library in hand.** 779 of 924 single changes were noticed, and the nearest fit named the right component in all 779.
- **The other 145 changes were silent.** The new view simply did not exercise the changed component. The range limit (78) and pillar encoding (60) account for most of them. No reviser could have noticed.
- **Bad data and local world change trigger the same alarm.** In all 200 wrong-room trials, and all 61 where the extra pillar was visible, no convention fitted. They differ only in extent: a median of 98% of pixels wrong versus 8%.
- **Some world changes cannot be told from convention changes.** A mirrored room under the old convention matched the original room under a flipped image convention in 40 of 40 checks.

The repository’s own gate for allocation experiments says to stop if one fixed heuristic has low regret. By that standard, 000H’s convention arm fails as designed, unless the system must also construct the hypothesis space. That is 000A’s question, and it is still unanswered.

## Strongest objections

1. **There is no discovered grammar to revise yet.** No language-model arm of 000A has run. If models do not recover the conventions, 000H measures revision of something that never formed.
2. **“Selective” can be empty.** If new evidence identifies the whole convention, relearning everything and revising one part give the same answer. Selectivity is only measurable when new evidence is insufficient on its own.
3. **World change versus convention change is often undecidable from one instance.** The difference is scope: conventions are shared across rooms, and a room’s contents are not. Any fair test needs at least two instances after the change, or must accept “cannot tell yet”.
4. **Minimal change is an assumption, not a truth.** It works above because the simulated changes were small. A generator that only makes small changes will reward conservatism and call it judgment.
5. **Six perturbations in one experiment repeat a mistake the repository already diagnosed.** Review 1 rejected the original “Unobservable Ballroom” for bundling variables that could not be attributed separately.
6. **The exploratory index is paused.** It asks for no further expansion until the pilot’s go/no-go is recorded. This proposal is not a reason to break that.

## What can be separated

Two of the four proposed behaviors are distinct measurements. The other two reduce to repeated versions of them.

| Behavior | Separable? | Observable measure |
| --- | --- | --- |
| Selective revision | Yes, only when new evidence under-determines the convention | Accuracy on probes of changed components and of unchanged components, reported separately |
| Uncertainty preservation | Yes | Stated set of open alternatives versus the exact consistent set |
| Correction persistence | Not for a frozen file, which persists trivially | Regression on the corrected component after the *next* edit |
| Inherited drift | Not from one chain | Loss across generations beyond what one-step error rates predict |

### Three levels of adaptation

| Level | What changes | How to test it | Claim allowed |
| --- | --- | --- | --- |
| System | Context, tools and files in a live session | Query the same session after new evidence | This session behaved differently |
| Artifact | The exported file | Run the frozen file alone, with no model and no session | The correction is in the artifact |
| Weights | Model parameters | Not possible with frozen models | None |

A session that answers correctly while exporting an unrevised file has adapted at the system level only. Score both and report the gap. None of these measurements supports a claim about hidden reasoning or experience.

## The better question: learned late, or changed since?

> **Correction, 2026-12-22 (counterexample raised by Zee).** The original text of this section and of Design B is kept below. Four statements in it are wrong or too strong.
>
> 1. **A third history was omitted.** The limit may have been 14 m, never exercised, assumed by default, and later changed to 11 m. It matches the “never reached the limit” column in code, record and new evidence, yet old rooms need 14 m. No record of the original evidence can separate the two.
> 2. **The record’s benefit was overstated.** If the three histories are equally likely, the record adds nothing to accuracy on the old value: always answering 14 m scores 2/3 with or without it. The 0.50 to 1.00 gain assumed the third history never happens.
> 3. **The 50% bound is not a bound on T1.** It applies to naming the old value in an equally weighted pair, or to pixels where the two values make incompatible predictions. Over 300 random ballroom views, the 11 m and 14 m limits disagree on 4.6% of pixels on average, so code-only T1 can average about 0.98. “Old-room accuracy” is therefore the wrong primary measure for Design B.
> 4. **The quoted range-limit cost (T1 0.81) mixed two effects.** In the 000A library, each limit also has its own no-return marker value. On views where the 11 m and 14 m limits differ by more than 5% of pixels, the limit alone costs about 0.12.

An executable artifact cannot say which of its parts were established and which were filled in by default. Take two artifacts with identical code, both setting the sensor range limit to 14 m. A new recording now shows 11 m.

|  | Original evidence pinned 14 m | Original evidence never reached the limit |
| --- | --- | --- |
| Code inherited | Identical | Identical |
| New evidence | Identical | Identical |
| Best explanation | The convention changed | 14 m was a default and was probably always wrong |
| Correct for new rooms | 11 m | 11 m |
| Correct for **old** rooms | 14 m | 11 m |

A receiver given only the code sees the same input in both columns, so it must answer both the same way on average. Across the pair, its mean accuracy on old rooms **cannot exceed 50%**, however capable it is. Any score above that has to come from the evidence record.

This bound is exact, needs no language model to establish, and holds for any receiver. It turns a common intuition (“artifacts should carry their provenance”) into a testable claim about what an artifact must contain to be correctable.

Silent components are not contrived. In the calculation above, one small-room view missed a range-limit change in 48 of 48 trials. The repository’s own finding N5 reports the range limit and pillar encoding as unidentified for every combination packet. A wrong value is also costly on probes chosen to exercise it: T1 falls from 1.00 to 0.81 for the range limit and to 0.45 for pillar encoding (120 ballroom probes each).

The conceptual distinction is old. Belief-change theory separates *revision* (learning more about a fixed world) from *update* (the world moved), following [Katsuno and Mendelzon, 1991](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/8ADFFF65FA776C21E8646D6F4D2434AB). The possible contribution is the exact test, applied to executable artifacts.

## Minimal designs

### Design A: evidence-record audit (no new sessions)

**Question.** Do 000A submissions correctly mark which components their packet established?

- **Material.** Frozen 000A manifests. The existing contract already requires `status`, `assumptions` and `unresolved_alternatives`.
- **Contrast.** 18 scheduled sessions use correctly paired combination packets, where some components are unidentifiable. 72 use paired discovery packets, where the generator guarantees each component is exercised.
- **Truth.** Exhaustive enumeration of the conventions consistent with each packet, after merging known equivalences.
- **Score.** For each component: marked established or open, against actually established or open. Report both error directions.
- **Condition.** Write the coding rules before any 000A score is unsealed. Do not tell participants or change the contract.

This is the smallest experiment worth doing. If models record this badly, inherited artifacts are not safely revisable, whatever their accuracy.

### Design B: matched twins (new construction, gated)

**Question.** Does a truthful evidence record let an independent receiver correct an artifact in the right scope?

| Factor | Levels |
| --- | --- |
| Component | Range limit; pillar encoding |
| Original evidence | Established; never exercised |
| Record supplied | None; truthful; swapped with its twin’s |
| Receiver | Two model families, plus a conventional rule |

That is 24 language-model cells, or 96 short sessions at four replicates. Final replication should come from a power simulation. Three control packets run with the truthful record only: nothing changed, observation from the wrong room, and coordinate frame changed.

Receivers get the component vocabulary. This deliberately removes hypothesis construction, so the result does not depend on 000A succeeding. It also means the result says nothing about discovery.

**Output.** One frozen file that answers queries tagged *before* or *after* the new evidence, plus a stated status for each component.

### Ground truth, including “no update”

The generator holds the convention for each era. An independent enumerator, checked against brute force, computes what the evidence supports. A model never supplies truth.

| Case | Correct value | Correct status |
| --- | --- | --- |
| Nothing changed | Keep | Unchanged, or newly confirmed if exercised |
| Coordinate frame changed | Keep | Encoding differs, predictions do not |
| Wrong-room observation | Keep | Evidence rejected |
| New view does not exercise the component | Keep | Still open; **not** confirmed |
| Established, then contradicted | New value after, old value before | Changed |
| Never established, then observed | New value in both eras | Learned |

The last row holds only under a declared change rate, which participants must be told. The reference answer is then an exact probability, not a slogan.

### Controls and metrics

- **Primary measure:** old-room accuracy averaged across each twin pair. Code-only cannot exceed 0.50.
- **Causal check:** with the swapped record, receivers that use the record should make their twin’s error.
- **Blanket policies as standing controls:** never update, overwrite everywhere, version everything, refit from scratch, always “unknown”.
- **Report the worst case across cells, never only the mean.** Each blanket policy fails at least one cell, so its worst-case score is low. A mean would hide that.
- **Score probability statements with a proper scoring rule.** Score abstention only against cells that are truly open.
- **Use probes that exercise the component.** On ordinary rooms a wrong range limit still scored about 0.95, which would hide the effect.

## Artifact inheritance

**Sequential inheritance adds little until one-step revision is understood.** If a single handoff is error-free, a chain is uninteresting. If it is not, the first thing to know is whether the chain is worse than its one-step errors predict.

The basic degradation result also exists. Over [thirty feedback-free rewrites](https://arxiv.org/html/2611.25534v1) of expert skills, every agent tested ended below its original skill, by about 15 points on average.

| A chain can establish | A chain cannot establish |
| --- | --- |
| Whether loss compounds faster than one-step rates predict | A general law of drift across systems |
| Whether open questions silently become “facts” over handoffs | Anything about values, intent or alignment |
| Whether carrying original evidence slows the loss | That two models agreeing means the artifact is right |

If it is ever run, it needs three comparisons: a chain that copies without new evidence, a restart from the first artifact at each generation, and chains with and without the evidence record. The independent unit is the **chain**, not the generation; ten generations of one chain is a sample of one.

The second row is the interesting one, and Design B already tests its one-step version.

## Adjacent work and novelty limits

**“Language models revise badly, and disturb what they should keep” is already an established finding.** 000H as proposed would mostly reproduce it in a new setting.

| Area | Closest work | What it leaves open |
| --- | --- | --- |
| Belief revision | [AGM-Bench](https://iclr.cc/virtual/2026/10017503): models usually accept new information but violate minimal change and preservation. [Belief-R](https://arxiv.org/abs/2406.19764): models good at updating were often worse when no update was needed | Logical statements, not executable artifacts |
| Preservation | [Support withdrawal](https://arxiv.org/pdf/2611.37980): on one synthetic task, accuracy fell from 100% to 47% when the original answer should have stood | Text answers, not files |
| Hidden rule change | [AdaExploreBench](https://arxiv.org/html/2610.25950v1): in 36% of eligible episodes, assessments were identical before and after a change | No corrupted evidence; retention of unchanged parts not explicitly measured |
| Nonstationarity | [Passive and active shifts](https://arxiv.org/pdf/2612.16519): separates detection, stale-context cost and ordinary inference. The best model matched a change-point baseline | Simple bandit and game settings |
| Minimal editing | [Over-editing](https://arxiv.org/html/2609.04061v1): correct repairs often change more than needed; asking for preservation helps | The bug is given, not diagnosed |
| Artifact maintenance | [Skill drift as contract violation](https://arxiv.org/pdf/2605.10990): 599 no-update controls. [EvoPathBench](https://arxiv.org/pdf/2609.24663): repeated, unrelated and reversed evidence | Whether repairs leave the rest intact; old-era correctness |
| Memory and provenance | [STALE](https://arxiv.org/pdf/2605.06527), [PACMI](https://arxiv.org/pdf/2610.05732), [inherited stale constraints](https://arxiv.org/pdf/2608.25553) | Text memories; nearest neighbors to Design B, and need a full read |
| Locating change | [Sparse mechanism shift](https://arxiv.org/abs/2206.02013v2); [fault isolation](https://www.fs.isy.liu.se/Publications/Articles/SAFE_03_EFDDMKVQ.pdf) | Supplies the theory; assumes a known model |

**Classical tools to use rather than reinvent**

- *Change-point detection*, such as Bayesian online detection, for when something changed.
- *Structural fault analysis* for which changes can be told apart at all. Compute this table before designing any packet.
- *System identification* for whether new evidence is informative enough. The 145 silent changes are a failure of this kind.
- *Causal interventions* for resolving scope. A second room is an intervention on the world that holds the convention fixed.
- *Proper scoring rules* for uncertainty.
- *Continual learning* mainly concerns weights. Its stability-plasticity vocabulary transfers; its methods mostly do not.

**What may remain.** I found no test with executable artifacts, identical code and evidence across twins, an exact 50% bound, and scoring in both eras. That is a methodological niche, not a conceptual advance, and one targeted search is not proof of absence.

## Falsifiers and sequencing

| Finding | Consequence |
| --- | --- |
| 000A sessions do not recover conventions | Drop every revision experiment that depends on discovered artifacts. Design B survives only with reference-built artifacts |
| 000A manifests mark open components accurately nearly every time | The practical problem is small. Report Design A and stop |
| Receivers with a truthful record stay near 0.50 on old rooms | Falsifies the claim that a record is sufficient for these receivers |
| Truthful and swapped records give the same result | Receivers ignore the record; any gain has another source |
| Code-only exceeds 0.50 reliably | The twins leak. Invalidate and fix the generator |
| Receivers match the conventional rule everywhere | A useful engineering result, but no evidence of model-specific ability |
| The full read of the provenance papers finds the same test | Redundant. Cite it and stop |

### Order of work

1. **Now:** run the 000A pilot. Leave the exploratory index as it is.
2. **Before 000A scores are unsealed:** fix the Design A coding rules in a dated note.
3. **After Stage D:** run Design A alongside the planned bridge analysis. Both use only existing artifacts.
4. **Before any Design B build:** fully read the provenance papers, compute which changes can be told apart, and confirm that each blanket policy fails at least one cell.
5. **Then decide between Design B and 000C.** The repository allows one new construction at a time. I would keep 000C first unless Design A shows poor evidence records.
6. **Inheritance chain:** only if Design B finds a one-step loss.

Drop the 000H label. If Design B is approved, a name about revisable artifacts would describe it better than a new ballroom.

## Limits of this review

- **The calculation favors the simple rule.** It had the full convention library, noise-free data, a perfectly correct old artifact and only three possible range limits. Schema changes were excluded because field names are visible. A language model gets none of that by default.
- **Its scores are indicative.** They average small-room and hall views and have no confidence intervals. The code is not a harness and is not proposed for the repository.
- **The change sizes were chosen, not observed.** The advantage of smallest change shrinks as changes grow, from 0.12 over refitting at one change to 0.05 at four.
- **The literature check was targeted, not systematic.** AGM-Bench, Belief-R, over-editing, sparse mechanism shift, fault isolation, Katsuno and Mendelzon, STALE, PACMI and the inherited-constraints paper were read only as abstracts or excerpts. Several others were read through extracted summaries.
- **The reviewer shares a model lineage with the author of the two December 20 reviews.** Agreement between them is weak evidence. An independent reviewer should attack the twin argument first.

**Repository sources:** [repository](https://github.com/leenathomas01/cross-modal-capability-discovery), read at commit `f2eed3e`, including both exploratory reviews, the exploratory index, the audit files, the 000A protocol, results, generator and submission contract, and the 000B proposal.
