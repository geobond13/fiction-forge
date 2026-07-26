# The Cold-Read Verification Protocol

A single reader, reading cover to cover, carrying a ledger. That's the whole method — and it finds a class of defect that no scanner, no chapter reviewer, and no continuity query can see.

On a 290k-word fantasy continuation project, this protocol found **191 issues that five prior editorial passes had missed** — after a line-edit pass, three voice passes, a de-fingerprint pass, a precision cut, and standing regex linters had all run clean. The read cost roughly one week of sittings. That ratio settles the argument: run a cold read after every major editorial program, and before any release.

## Why scanners can't do this

Every conventional QA pass is **artifact-centric and memoryless**: a linter sees a line; a chapter reviewer sees a chapter; an MCP continuity check sees a query. None of them accumulate reader-state. The defect classes that survive all of them are precisely the *accumulating-memory* classes:

1. **Clock drift** (season / moon / age / timeline). Each chapter is locally plausible; only a reader carrying a calendar notices midwinter arriving inside autumn, or three different year-counts for the same span. On the case-study project: ~30 logged instances, zero caught before.
2. **Cross-chapter state contradictions.** A character is seventeen at the feast and fourteen-and-forbidden five chapters later. Agents drafting in parallel each held a *version* of the scene; nothing ever held both chapters at once.
3. **Prop custody.** The heirloom hidden under a floorboard nobody returns to; the artifact whose location the climax turns on; two objects filling one symbolic slot. Inventory is exactly the thing a ledger catches and a per-chapter reviewer can't.
4. **Promise bookkeeping at book scale.** Threads seeded and dropped; objects introduced with weight and never used. And the *good* news too — only a full read can certify that a payoff is **earned**, not merely present.
5. **Knowledge-state slips.** Characters knowing things they weren't in the room for. Small in count, but invisible to every tool that doesn't model "who knows what as of this page."
6. **Audit coverage bias.** Targeted passes concentrate on the chapters that looked worst. On the case-study project the deepest line-edit pass covered 20 of 111 chapters — those 20 became the cleanest in the book while equivalent flaws sat unexamined in the other 91. The tail didn't rot; it was simply never audited.

The prose scanner and repetition scanner (see [prose-patterns.md](prose-patterns.md)) remain essential — but as **regression fences, not discovery tools**. They catch tics; they will never catch a calendar.

## The document set

The protocol runs on four files, created from templates in `templates/`:

| File | Template | Role |
|---|---|---|
| `read_charter.md` | [`templates/read_charter.md`](../templates/read_charter.md) | Who the reader is, the rules, the batch plan, the seed state. Written once, before reading. |
| `reader_ledger.md` | [`templates/reader_ledger.md`](../templates/reader_ledger.md) | The reader's accumulated memory: position/clock table, promise register, knowledge map, prop custody, `NEXT:` resume marker. Updated every batch. |
| `issues.md` | [`templates/issues.md`](../templates/issues.md) | Append-only issue log, one line per issue, fixed format. |
| `batches/batch_X.md` | [`templates/batch_report.md`](../templates/batch_report.md) | Per-batch report: what works, grades, seam assessment, "would a paying reader keep going?" |

Put them all in one dated folder, e.g. `editorial_notes/cold_read_2026-08/`. The manuscript in `book/` is the input; this folder is the only output.

## The reader persona

The charter defines a persona and the read stays in it. The shape that works:

> A devoted reader of the genre who has just finished the previous book (or, for a standalone, a paying reader who just bought this one), with a line-editor's ear. Reads for **experience first, diagnosis second**.

Two rules follow from the persona:

- **Every issue must name the reader-moment it causes.** "I flipped back to check." "I skimmed to the scene break." "I rolled my eyes." An issue that can't name its reader-moment probably isn't one.
- **No peeking.** The reader does not consult the outline, fix history, or editorial notes while reading a batch. Ground truth comes from the seed ledger, the story bible on demand, and targeted searches of source texts — the same resources a very careful fan would have.

## Rule zero

**Nothing in `book/` is modified during assessment.** All output goes to the read folder. The read is a measurement; if the instrument edits the thing it measures, the measurement is worthless. (The one carve-out is the AUTO-FIX tier, below — and even that is opt-in, narrowly scoped, and logged.)

## Severity taxonomy

Tuned to one question: *how hard does this throw a reader out?*

- **BLOCKER** — breaks trust in the text: on-page contradiction with an earlier scene; timeline impossibility; duplicated/pasted sentence; a character using knowledge they don't have; wrong object, name, or established fact.
- **MAJOR** — hard stumble; the reader re-reads or skims: off-voice dialogue; exposition dump; theme stated directly; unearned reveal; re-explanation of a registered fact; tonal whiplash at a seam; retrospective narrator leaking hindsight.
- **MODERATE** — noticed, forgiven once, not thrice: repeated scene-shape or image (log with counts); pacing sag; formulaic chapter opening; hedge-word cluster.
- **MINOR** — polish: word tics, metadata errors.

Categories, orthogonal to severity:

`CONT` continuity · `CANON` conflict with locked decisions or source material · `VOICE` · `CRAFT` (show-then-tell family) · `STRUCT` · `PACE` · `REPEAT` · `META` (files, titles, front-matter).

Issue line format (fixed — tooling and later fix-waves depend on it):

```
CR-### | ch:line | SEV | CAT | "quote" | why / reader-moment | fix direction | LINE/SCENE/STRUCT/META
```

The final field is the *fix scope*: a LINE fix touches a sentence; SCENE touches one scene; STRUCT crosses chapters; META touches files or metadata, not prose.

## Batching

Divide the book into batches of roughly 8–11 chapters, cut at natural milestones (part boundaries, arc turns). List them in the charter with a status column. Per batch:

1. Read the chapters fully, in order.
2. Append issues to `issues.md` as found.
3. Update **every** ledger section — position/clock, promise register, knowledge map, prop custody, do-not-re-explain register.
4. Write `batches/batch_X.md` — what WORKS, per-chapter grades, seam assessment at part boundaries, and one paragraph answering "would a paying reader keep going?"
5. Set the `NEXT:` marker in the ledger.

One batch per sitting is the sustainable pace. A full novel is 10–13 sittings.

## The per-sitting context recipe

This is what makes the protocol work across sessions (and across context windows, if the reader is an AI agent). Every sitting begins the same way:

```
Read: the charter + reader_ledger.md + the last ~40 lines of issues.md.
Then continue from the NEXT: marker in the ledger.
```

That's the entire resume state. The ledger *is* the reader's memory; if it's updated honestly every batch, any sitting — human or agent, today or next month — picks up exactly where the last one left off, carrying everything a continuous reader would carry. This is also why ledger discipline is non-negotiable: a stale ledger is an amnesiac reader, and you're back to memoryless QA.

## Autonomy tiers: AUTO-FIX vs PROPOSE

By default the read is assessment-only (rule zero). If you choose to let the reader repair as it goes, split actions into two tiers and write the split into the charter:

- **AUTO-FIX** (fix in place, then re-read the passage and rebuild): mechanical, judgment-free defects — verbatim or near-verbatim duplicated sentences; clear re-explanation of a fact already on the do-not-re-explain register; narrator hindsight-leak tics ("I did not know it then...") that add nothing. Each auto-fix is still logged in `issues.md` with a FIXED note.
- **PROPOSE** (log it; the owner decides): everything regression-prone — whole-chapter cuts, merges, or reorders; anything touching locked canon decisions, character rosters, or prop resolutions; arc-level changes. These go into the final report as a ranked proposal list, ordered so each item is independently approvable.

The line between the tiers is *reversibility plus judgment*: if a fix could plausibly be wrong, or interacts with anything outside the sentence it touches, it's PROPOSE.

## When to run

- **After every major editorial program.** Any multi-chapter pass — especially parallel-agent waves (see [workflow.md](workflow.md)) — can introduce exactly the cross-chapter defects this read exists to catch. The read is the verification step the wave pattern otherwise lacks.
- **Before release.** A final cold read is the last gate before publishing. If it finds BLOCKERs, you weren't ready.
- **Not as a substitute for the scanners.** Run the prose and repetition scanners first and fix what they flag; don't spend cold-read attention on defects a regex can find.

## Practical tips

- **Seed the ledger before reading a word.** Write down everything the reader knows at page one: character states, open promises from the outline, prop inventory, the do-not-re-explain register. A thin seed produces false positives in batch A.
- **Register facts the first time they're explained.** From then on, re-explanation is a MAJOR. Novels written by agents over-explain; the register is the instrument that proves it.
- **Grade what works, not just what fails.** The batch report's "what WORKS" section and grades keep the read honest — a read that only logs defects drifts into fault-finding and loses calibration.
- **Protect deliberate design.** Keep a PROTECT list in the ledger for intentional ambiguities and unreliable-narrator devices, so the reader doesn't flag them as defects. But the device only covers what a storyteller would plausibly fudge — it never excuses mechanical errors in seasons, ages, or inventories.
- **Prefer subtraction in fix directions.** The most common failure mode of AI-assisted prose is over-explanation. When two fix directions exist, recommend the one that deletes.
- **A renumbering breaks every ch:line reference.** If you renumber chapters mid-project, regenerate the issue-list mappings immediately — half a day of the case-study read went to un-breaking old references.
- **Keep the ledger as a living artifact afterward.** The best version of this protocol updates the ledger *at write time*, per chapter, for minutes per chapter — converting every future edit into a checked edit. The cold read then becomes confirmation, not archaeology.
