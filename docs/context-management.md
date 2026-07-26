# Context Management for Novel-Scale Work

A novel does not fit in a context window. A 300k-word manuscript plus its reference docs is far beyond what any single agent session can hold — and even if it fit, you wouldn't want an editing agent burning its attention on 95 chapters it isn't touching. Every technique in this guide exists to answer one question: **how does an agent (or a future you) get exactly the context it needs for the task at hand, and nothing else?**

The answer is a disciplined set of markdown memory files. Not a database, not a vector store — plain files, structured so they can be read *partially*, cited *stably*, and resumed *cold*. These patterns were developed on a ~290k-word continuation project matching an existing author's voice, across a dozen multi-week editorial programs, and they are the difference between an agent system that compounds knowledge and one that re-derives it every session.

## The Core Principle: Files Are the Memory

Agent sessions are ephemeral. Anything an agent learns that isn't written to a file is lost when the session ends. So the rule is:

- **Every finding gets a file.** A continuity error found mid-edit goes in the ledger, even if it's fixed immediately.
- **Every decision gets a line.** "We considered X and rejected it because Y" saves the next session from re-litigating X.
- **Every file is designed for partial reading.** Headers, tables, and stable IDs let an agent grep and read 40 lines instead of 4,000.

## Source-Corpus Distillation

If your project continues an existing body of work — a sequel to your own earlier books, a series continuation, anything where prior text is canon — you cannot have agents re-read the source corpus every time they need a fact. A two-book source corpus can easily run 600k+ words. You distill it once, into a synthesis an agent can actually use.

### The extraction pass

Split the source corpus into chunks (30–60k words each) and run one extraction agent per chunk with a structured prompt. Each agent produces notes under fixed headings:

1. **Plot summary by chapter** — events that change relationships, status, or knowledge; promises made; objects gained/lost; deaths and departures
2. **Character state tracker** — physical state, knowledge state, relationships, last-seen, for every major character
3. **Unresolved threads** — questions raised but not answered; narrator promises; foreshadowing not yet paid
4. **Worldbuilding anchors** — magic/technology rules, geography, politics, calendar, currency, naming conventions
5. **Voice & style reference** — the author's *actual* prose patterns and character-specific dialogue tics
6. **Continuity tripwires** — specific numbers, who-was-present lists, exact sequences, minor details referenced later

The reusable prompt is at [`templates/corpus_extraction_prompt.md`](../templates/corpus_extraction_prompt.md). Fill in the bracketed slots and hand it to each chunk agent verbatim.

### The synthesis pass

Merge the chunk notes into a small, permanent reference set — typically four files:

```
reference/synthesis/
  01_plot_summary.md            # arcs and chapter events, condensed
  02_character_encyclopedia.md  # one entry per character, full state history
  03_threads_and_tripwires.md   # everything the new work must pay or not break
  04_worldbuilding_and_voice.md # rules encyclopedia + voice/dialogue reference
```

This set becomes the canon layer under your story bible. Drafting and continuity agents read the relevant *sections* — the character encyclopedia entry for whoever is in the scene, the worldbuilding section for whatever system is in play — never the whole thing.

**Rule of thumb**: the synthesis should be 5–10% the length of the source corpus. Shorter and you'll lose tripwires; longer and agents will stop reading it.

## Category-Split Continuity Ledgers

One giant `continuity.md` fails at scale for the same reason one giant context window would: an agent checking a prop's location shouldn't wade through timeline notes. Split continuity auditing into **category ledgers**, one file per category:

- **Timeline & geography** (`continuity_timeline.md`) — a location map of every chapter, travel durations, day-of-week anchors, flagged sequence contradictions
- **Objects & props** (`continuity_objects.md`) — an appearance timeline for each significant object
- **Knowledge states** (`continuity_knowledge.md`) — who knows each secret, and when they learned it
- **Handoffs** (`continuity_handoffs.md`) — transitions between chapters, POV baton passes, entrances and exits

Each ledger uses the same internal shape: **an appearance timeline per tracked item, followed by an issues list with severity tags.** For example, an object entry:

```markdown
## 1. The Signet Ring

### Appearance Timeline
- **Ch 03** (line 179): Given to the protagonist by the steward. Described
  as "plain iron, pitted with age."
- **Ch 20** (line 271): Confirmed in his pocket "where I always kept it."
- **Ch 60** (line 159): Explicitly left behind with an ally for safekeeping.
- **Ch 82** (line 258): Produced from "the lining of my cloak."

### Issues Found
- **[MAJOR] Ch 60 vs Ch 82 — location contradiction**: he left it behind
  in Ch 60 but finds it in his own cloak in Ch 82. Needs a return scene
  or a revised Ch 82 line.
- **[MINOR] Ch 03 vs Ch 82 — description drift**: "plain iron" has become
  "ornate, leaf-shaped bow." Explainable but never explained on the page.
```

Knowledge ledgers are the highest-value category and the least intuitive. For each secret, record the **reveal point** (the first time any character learns it on the page), then audit every earlier reference (must be internal thought, frame narration, or independent knowledge — never treated as shared) and every later reference (must trace back to a plausible learning path). Knowledge-gate violations — a character acting on information they were never given — are the continuity errors readers catch most and authors catch least.

**Severity tags matter.** `[CRITICAL]` / `[MAJOR]` / `[MINOR]` lets a fix wave triage: criticals block release, minors can wait for a polish pass. An untagged issues list becomes an undifferentiated guilt pile nobody acts on.

## The Promise Register (and Why Flat Plant/Payoff Tables Die)

The obvious way to track foreshadowing is a flat table: *thread, plant chapter, payoff chapter, status*. It works — until the first renumbering.

Novel-scale projects renumber. Chapters get cut, fused, split, reordered; on the case-study project the manuscript was renumbered twice in one month. The first renumber makes every chapter reference in a flat table wrong. Nobody repairs 80 rows of stale numbers; the table silently rots, agents stop trusting it, and eventually it gets deleted. **A flat plant/payoff table keyed on chapter numbers has the lifespan of your current numbering scheme.**

The replacement is a **promise register**: one named entry per promise made to the reader, keyed on stable identity rather than position.

```markdown
## PROMISE: The interval grammar
- **Temperature**: HOT
- **Plant**: the mentor's throwaway line "seven intervals wrapped around
  a hole" (search: "wrapped around a hole")
- **Chain**: tablet scene (the grammar fits) → the failed counter-song
  (built on it, fails publicly) → the resonant-chords scene ("Not a
  correction. A seed.")
- **Payoff owed**: the grammar must work — once, at cost — before the
  final movement.
- **Status**: THREADED (chain live, final payoff unwritten)
```

Key properties:

- **Identity by name and searchable phrase, not chapter number.** "Search: 'wrapped around a hole'" survives every renumber; "Ch 12" survives none. Where you must reference a scene, use a scene ID (next section).
- **A chain, not a single plant/payoff pair.** Real promises escalate through multiple beats. The register records the whole chain so an editing agent can verify no link was cut.
- **Temperature: HOT / WARM / COLD.** This is the triage axis a flat table never had:
  - **HOT** — the reader is consciously waiting. Must pay on the page, in the current or next arc. Breaking a HOT promise is a contract violation.
  - **WARM** — open and owed, but the reader isn't counting days. Must resolve before the end; may resolve quietly.
  - **COLD** — thematic echo or background texture. May pay implicitly, may hand forward to a sequel, may stay deliberately open — but *record that it's open by design*, so no future agent "fixes" it.
- **Statuses that admit reality**: `PLANTED`, `THREADED`, `PAID`, `CLOSED`, `OPEN BY DESIGN`, `CUT`. The last two are the important ones — they distinguish intentional openness from forgotten debt.

Before drafting any climactic chapter, an agent reads only the HOT entries. That's the whole point: temperature turns a ledger into a reading recipe.

## The Do-Not-Re-Explain Register

AI drafting agents love to explain. Given any mystery, rule, or mechanic, an agent writing chapter 60 will happily restate what chapter 25 already established — usually as a lecture, usually flattening the mystery. Over a long manuscript this produces the signature failure of AI-assisted fiction: **everything important is explained four times and discovered zero times.**

The fix is a register of **canonical deliveries**: for each major revelation or system rule, exactly one list of the scenes where the text states it fully, in order of authority.

```markdown
## The binding system — canonical deliveries
The system is FULLY stated only via these four, in this order:
1. The found letter (document) — names given to hold the locks
2. The scholar's treatise (document) — the one clean three-layer statement
3. The knotted cord + its reading — "memory is the mortar"
4. The antagonist's confession — the bloodline-lock (the only NEW material)

Everything else must be partial, biased, contested, experienced, or
recognition. If an edit leaves a plot beat illegible, the fix is a
POINTER to one of these four — never a new lecture.
```

Every drafting and editing agent gets this register. The rule it enforces is the **legibility floor**: the reader must be *able* to assemble the truth from the canonical deliveries — and nothing else in the manuscript is allowed to assemble it for them. This pairs with the private answer key ([`templates/answer_key.md`](../templates/answer_key.md)), which records what is actually true so that partial statements stay mutually consistent.

## Scene IDs Over Chapter Numbers

Chapter numbers rot on every renumber; scene IDs don't. Any document that will outlive the current numbering — the promise register, a sequel concept doc, cross-program notes — should cite scenes by a stable ID, with a single regenerable mapping table:

```markdown
| Scene ID | What it is | Current chapter |
|---|---|---|
| `B1-MENTOR-DEATH` | The mentor dies; the debt is named | Ch 41 |
| `B1-FALSE-PATRON` | The false patron exposed | Ch 18 |
| `B1-TWO-ENDINGS` | "Two ways this story could end" | Ch 1 |
```

Conventions that make this work:

- **Prefix by book/volume** (`B1-`, `B2-`) so sequel docs can cite backward unambiguously.
- **Name the event, not the chapter title** — chapter titles change too.
- **Only the mapping table knows chapter numbers.** After a renumber, one agent regenerates one table (verifying against the actual chapter headers, not memory) and every citing document is correct again. Compare: repairing chapter numbers scattered across twenty documents, which is the failure mode that kills flat tables.

## The Control-Doc Pattern

Every substantial editorial program — a voice pass, a re-plot, a continuity audit, a cut pass — gets its own directory under `editorial_notes/` with a standard document set:

```
editorial_notes/voice_pass_2026-07/
  CHARTER.md    # why, goal, scope, exit criteria — written before work starts
  RULES.md      # the contract every agent works from, verbatim
  TRACKER.md    # baseline metrics, wave/batch checklists, per-batch results
  LEDGER.md     # per-fix records: what changed, where, verified how
  DECISIONS.md  # judgment calls made mid-program, with reasoning
```

What each is for:

- **CHARTER** — one page. The trigger (often a quoted piece of feedback), the goal in measurable terms, what's in and out of scope, and the exit criteria. If you can't write the exit criteria, you're not ready to launch agents.
- **RULES** — the single most valuable document. Numbered rules with worked before/after examples, explicit *keep* clauses (what not to touch), a preservation contract (canon, word-count bounds, formatting invariants), and a self-check the agent runs before declaring a chapter done. Every agent in the program receives this file and works from it verbatim — it is the program's prompt, versioned and shared.
- **TRACKER** — the master state. Baseline measurements taken *before* any edits, the batch plan (waves of non-overlapping chapters), checkboxes per batch, and metric deltas as batches complete. A status line at the top (`Status: Wave 2 running`) plus per-batch results tables. This is the file that lets a program survive being interrupted for a week.
- **LEDGER** — granular fix records for anything a later pass might need to verify or revert.
- **DECISIONS** — "we chose X over Y because Z." Cheap to write, priceless six weeks later.

Programs are **append-only history**. When a program ends, its directory stays. The next program's charter cites the previous ones ("the manuscript hit its subtraction ceiling two programs ago; this pass is word-count neutral" — see [voice-matching.md](voice-matching.md)). This is how a project accumulates institutional knowledge instead of institutional amnesia.

## Resume Markers and Reading Recipes

The final layer is designed for the coldest possible start: a fresh session, empty context, mid-program.

### NEXT: markers

Every tracker and working doc carries an explicit resume marker near the top:

```markdown
**NEXT:** Launch batch B07 (chapters 18–20) with RULES.md. B01–B06 done
and verified. Do NOT touch ch 21+ until Wave 1 metrics are re-measured.
```

The marker says what to do, what's already done, and what *not* to do. Update it every time you stop — the thirty seconds it takes is the cheapest context transfer you will ever perform. A tracker without a NEXT: marker forces the next session to reconstruct state by diffing git history and re-reading batch tables; a tracker with one is executable on arrival.

### Per-sitting reading recipes

No agent can read everything, so tell it exactly what to read for each task type. Keep a recipe block in the project `CLAUDE.md` or the program charter:

```markdown
## Reading recipes
- **Drafting a chapter**: outline entry for the chapter; character
  encyclopedia entries for everyone in the scene; HOT promises touching
  this arc; the previous chapter's last 40 lines.
- **Editing a chapter (voice pass)**: RULES.md; the chapter; nothing else.
- **Continuity check**: the relevant category ledgers' entries for the
  characters/objects/secrets in the chapter — not the whole ledgers.
- **Resuming a program**: TRACKER.md top-to-first-unchecked-box; the
  NEXT: marker; RULES.md.
```

A recipe is a contract about *bounded* context: each item is a section, not a file, wherever possible. If a task's recipe won't fit in a session's working budget alongside the actual work, the recipe is wrong — split the task.

## Practical Tips

- **Measure before you edit.** Every program's tracker starts with a baseline. You cannot verify a fix pass without a before-number.
- **Ledgers are written by auditors, consumed by fixers.** Separate the audit wave (read-only agents producing ledger entries) from the fix wave (agents consuming entries for their assigned chapters). Mixing them produces agents that "fix" things they misdiagnosed.
- **Grep-ability is a design constraint.** Consistent headers (`### Issues Found`), consistent tags (`[MAJOR]`), consistent key phrases — these exist so agents can extract the relevant 20 lines without reading the file.
- **Stale reference docs are worse than none.** An agent trusting a stale ledger will confidently re-introduce a fixed error. Update ledgers in the same commit as the fixes they describe.
- **When a doc dies, record the autopsy.** The flat foreshadowing table didn't just get replaced — the replacement's header says *why* ("chapter references rot on renumber; this register uses stable IDs"). Future maintainers repeat unrecorded mistakes.
