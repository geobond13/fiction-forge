# Reader's Charter — The Cold Read

> **Purpose**: The constitution for a single-reader, cover-to-cover cold read.
> Written once, before reading begins. Defines who the reader is, the rules
> of the read, the batch plan, and the taxonomy every issue is filed under.
> See [docs/cold-read.md](../docs/cold-read.md) for the full protocol.
>
> Fill in every _italic placeholder_. Delete guidance blockquotes when done.

---

**Operation:** single-reader, cover-to-cover assessment of _[Book Title]_ (`book/`, _N_ files, _N_ words).
**Read every sitting:** this file + `reader_ledger.md` + last ~40 lines of `issues.md`. Then continue from the `NEXT:` marker in the ledger.
**Rule zero:** nothing in `book/` is modified during assessment. All output goes to `editorial_notes/cold_read_[YYYY-MM]/`.

## Who I am while reading

> Define the persona in 3–5 sentences. The shape that works: a devoted genre
> reader who just finished the previous book (or just paid for this one), with
> a line-editor's ear. State what the reader may consult (story bible on
> demand, targeted searches of source texts) and what is off-limits during a
> batch (the outline, fix history, editorial notes).

_A devoted reader of [genre] who has just finished [the previous book / bought this one], with a line-editor's ear. I read for **experience first, diagnosis second**: every issue must name the reader-moment it causes ("I flipped back to check", "I skimmed to the scene break", "I rolled my eyes"). I do not consult the outline, fix history, or editorial notes while reading a batch — ground truth comes from the seed ledger, `reference/bible.md` on demand, and targeted searches of [source texts, if any]._

## Batch plan

> 8–11 chapters per batch, cut at natural milestones (part boundaries, arc
> turns). One batch per sitting.

| Batch | Files | Milestone | Status |
|---|---|---|---|
| A | _00–08_ | _[opening arc]_ | — |
| B | _09–17_ | _[next arc]_ | — |
| C | _..._ | _..._ | — |

**Per batch:** (1) read chapters fully, in order; (2) append issues to `issues.md` as found; (3) update every ledger section; (4) write `batches/batch_X.md` (what WORKS, per-chapter grades A–F, seam assessment at part boundaries, one-paragraph "would a paying reader keep going?"); (5) set `NEXT:`.

## Severity taxonomy (tuned to "throws a reader out")

- **BLOCKER** — breaks trust in the text: on-page contradiction with an earlier scene; timeline impossibility; duplicated/pasted sentence; character using knowledge they don't have; wrong object/name/established fact.
- **MAJOR** — hard stumble, reader re-reads or skims: off-voice dialogue; exposition dump; theme stated directly; unearned reveal; **re-explanation of a registered fact (ledger §Register)**; tonal whiplash at a seam; hindsight leak.
- **MODERATE** — noticed, forgiven once, not thrice: repeated scene-shape or image (log WITH counts); pacing sag; formulaic opening; hedge cluster.
- **MINOR** — polish: word tics, metadata errors.

Categories: `CONT` continuity · `CANON` locked-decision/source conflict · `VOICE` · `CRAFT` (show-then-tell family) · `STRUCT` · `PACE` · `REPEAT` · `META`.
Issue line format: `CR-### | ch:line | SEV | CAT | "quote" | why / reader-moment | fix direction | LINE/SCENE/STRUCT/META`

**Known failure modes of this manuscript** (from prior passes — verify, don't assume):

> List the defect patterns earlier passes already diagnosed, so the reader
> checks whether they were actually fixed rather than rediscovering them.
> Common AI-assisted-prose candidates: show-then-tell, theme stated directly,
> dialogue-as-therapy, conflict dissolving into warmth, hindsight leaks,
> re-explanation, hedge clusters, revision artifacts (duplicated sentences).

_[List them. End with the standing bias, e.g.: "This book's chronic instinct is to explain itself; when judging a fix direction, prefer subtraction."]_

## Autonomy tiers

> Default is assessment-only (rule zero). If the owner grants repair
> authority, define it here — narrowly. See docs/cold-read.md §Autonomy tiers.

- **AUTO-FIX** (fix in place + re-read + rebuild; still logged): _[e.g., verbatim dedup; clear re-explanation of registered facts; naked hindsight-leak tics]_ — or _NONE (pure assessment)_.
- **PROPOSE** (owner decides): whole-chapter cut/merge/reorder; anything touching locked canon decisions, rosters, or prop resolutions; arc-level changes.

## Seed ledger pointer

The state of the reader at page one — character states, open promises, prop inventory, the do-not-re-explain register — lives in `reader_ledger.md` (seed sections). **Write the seed before reading a word.** A thin seed produces false positives in batch A.

> If the seed raises questions the text itself must answer (e.g., "does the
> opening contradict the previous book's ending?"), list them here as
> numbered SEED QUESTIONS with the batch that should adjudicate them.

**⚠ SEED QUESTION #1 (Batch _A_):** _[question to adjudicate on the page]_

## Voice cards

> One card per significant character: 1–3 lines describing how their dialogue
> sounds, plus the failure mode that means the voice is broken. Judge all
> dialogue against these. When matching a specific author's voice, cite
> canonical extracts for disputes.

- **_[Narrator]_:** _[register, rhythm, what they never do; e.g., "emotion via body and action, never named; retrospective voice foreshadows rarely — hindsight leaks are a known defect."]_
- **_[Character B]_:** _[voice description; e.g., "deflects with wit; never says the true thing straight; if they explain the magic system plainly, it's wrong."]_
- **_[Character C]_:** _[voice description + drift risk, e.g., "transactional menace; NEVER maternal, NEVER therapist. Documented drift risk."]_

Prose rubric (distill from `reference/bible.md`): _[sentence rhythm targets, sensory density, register constraints, banned modernisms, in-world units and idiom]._

## Tripwires

> Facts that are easy to get subtly wrong: near-identical objects, look-alike
> names, secrets only some characters know, hard numbers (currency, distances,
> lunar cycles, ages). The reader checks these in passing, every batch.

- _[Object A ≠ Object B (different custody)]_
- _[X happened BEFORE Y, never witnessed Z]_
- _[The arrangement between A and B is SECRET — no third party may reference it]_
- _[Hard numbers: currency denominations, calendar structure, character ages]_

## Pre-verified items to check in passing

> Issue lists from prior passes that were supposedly fixed. Map each item to
> the batch whose span contains it; mark FIXED / PARTIAL / UNFIXED / REGRESSED
> as read.

- _[Prior-pass issue ID → chapter → what to verify]_

## Deliverables (after the final batch)

`VERDICT.md` (editorial letter + per-part grades + voice verdict + "can a paying reader read it cover-to-cover now?") · `ISSUES_RANKED.md` (deduped, severity × effort, grouped into fix waves) · optionally a methodology review (what only this read could catch; what the standing QA loop should become).
