# Cold Read — Rolling Ledger

> **Purpose**: The reader's accumulated memory, persisted to disk. This file
> is what makes a multi-sitting read behave like one continuous reader: every
> sitting reloads it, every batch updates it. A stale ledger is an amnesiac
> reader. See [docs/cold-read.md](../docs/cold-read.md).
>
> Seed the marked sections BEFORE reading a word. Update EVERY section at the
> end of every batch. Delete guidance blockquotes when done.

*_[Book Title]_ — single-reader cover-to-cover cold read.*
*Assessment only. Nothing in `book/` is modified. All output → `editorial_notes/cold_read_[YYYY-MM]/`.*
*Every sitting begins: re-read the charter + this ledger + last ~40 lines of `issues.md`, then continue from `NEXT:`.*

---

## NEXT:

> The resume marker. Always current. State: the next batch and file range,
> plus a WATCH list — the specific promises, seams, and prior-issue
> verifications that fall inside the upcoming span.

**Batch _A_ — read files _00–08_.** WATCH: _[promises expected to advance; seams to assess; tripwires and prior-pass fixes that fall in this span; any doom-tics or dedup candidates flagged for in-context evaluation]._

## Autonomy tier (mirror of charter)

- **AUTO-FIX** (fix + re-read + rebuild; log in issues.md): _[list, or NONE]_
- **PROPOSE** (owner decides): whole-chapter cut/merge/reorder · locked-decision/roster/prop resolutions · arc-level changes.

---

## Position / Clock table

> One row per span read (seed rows first). This table is the instrument that
> catches clock drift — season, calendar, ages, and (for frame narratives)
> the frame-day, cross-checked every batch.

| Chapters | Thread | Story-day | Season | Notes |
|---|---|---|---|---|
| _(seed) book start_ | _[main / frame]_ | _[day/date]_ | _[season]_ | _[protagonist age, location, situation at page one]_ |
| _00–08_ | _..._ | _..._ | _..._ | _[one dense line per chapter: what happened, when, key state changes]_ |

## Promise register (open promises — HOT / WARM / COLD)

> Number every promise (P1, P2...) and sort by heat. HOT = the reader is
> actively leaning forward; WARM = remembered when prompted; COLD = long-fuse.
> Promises move between tiers as the book works them. A promise that never
> pays is a finding; a payoff that arrives unearned is a finding too.

**HOT:** _P1 [promise] · P2 [promise] · P3 [promise]_
**WARM:** _P10 [promise] · P11 [promise]_
**COLD (long-fuse):** _P20 [promise] · P21 [promise]_

## Character knowledge-map (who knows what)

> Only track knowledge that could be misused: secrets, things learned
> off-page, things the reader knows but a character doesn't. Update when a
> character learns something. A character acting on unheld knowledge is a
> BLOCKER.

- _[Character A knows X as of Ch NN; does NOT yet know Y.]_
- _[Reader knows Z; protagonist has not connected it aloud.]_
- _[Secret S is held by A and B only — no third party may reference it.]_

## Prop custody

> Where every significant object is, who holds it, and its state. Seed the
> full inventory; append NEW props per batch with the chapter that introduced
> them. Flag collisions (two objects filling one slot) as issues.

_[Object] — [location/holder, state, chapter last confirmed]_ · _[Object] — ..._

- **NEW props (Batch _A_):** _[object (ch NN, role/plant)]_
- **Money/resources:** _[amounts, debts, deadlines]_

## Do-not-re-explain register

> A fact goes on this register the first time the book explains it.
> Re-explaining any registered fact = MAJOR. This is the instrument that
> catches the over-explanation habit. Seed with everything the previous book
> or the opening chapters established; append per batch.

_[Magic-system basics] · [the central backstory fact] · [the frame rules] · [world mechanics the reader has already been taught]_

- **ADDED thru Ch _NN_:** _[fact (established ch NN — do not re-run)]_

## PROTECT (deliberate design — do NOT flag as defects)

> Intentional ambiguities, unreliable-narrator devices, deliberately open
> threads. The device only covers what a storyteller would plausibly fudge —
> it never excuses mechanical errors (seasons, ages, inventories).

- _[Deliberate ambiguity or device, and its boundary]_

## High-risk tripwires (mirror of charter, grows during read)

_[Object A ≠ Object B] · [secret arrangement] · [hard numbers] · ..._

## Open threads by batch (watch for payoff)

> Per batch, list the new threads opened in that span so later batches check
> for their payoff. Promote to the promise register if they carry real heat.

**Batch _A_:** _[thread (ch NN) — what payoff it demands]_

---

## Grades table (running verdict data)

> Filled per batch. Letter grades A–F. At part boundaries, add a part grade
> and a seam assessment. Keep a one-line running thesis — the verdict
> document assembles from here.

| Batch | Files | Grade | One-line verdict |
|---|---|---|---|
| _A_ | _00–08_ | _—_ | _..._ |

**Part grades:** _I: — · II: — · ..._
**Running thesis:** _[what the book is doing well; the one or two persistent weaknesses; whether they're fixable by subtraction]_

---
*Batches completed: _[A (files, n issues, grade) · B (...)]_. Issues logged: _CR-001…NNN_.*
