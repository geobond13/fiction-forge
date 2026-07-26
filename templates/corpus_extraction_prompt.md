# Source-Corpus Extraction Prompt

> **Purpose**: When your project continues an existing body of work (a sequel
> to your own books, a series continuation), agents need a distilled canon
> reference — they cannot re-read a 500k+ word source corpus per task. Split
> the source into chunks (30–60k words), give one extraction agent per chunk
> this prompt with the bracketed slots filled in, then synthesize the chunk
> notes into a permanent `reference/synthesis/` set. See
> [docs/context-management.md](../docs/context-management.md) for the full
> workflow.

---

## Instructions

You are reading a section of `[SOURCE WORK(S) / AUTHOR]`. Your job is to extract **continuity-critical information** — the facts, states, promises, and rules that `[NEW WORK]` must not contradict.

For the chapters assigned to you (`[CHUNK RANGE]`), produce notes under the following headings. Be **specific and factual** — cite chapter numbers, quote key phrases where useful, and avoid interpretation or speculation.

---

### 1. Plot Summary by Chapter

For each chapter in your assigned range:

- **Chapter number and title**
- **Location(s):** where the action takes place
- **Key events:** what happens, in 2–5 sentences. Focus on:
  - Actions that change character relationships or status
  - Revelations or new information learned
  - Promises made (by characters to each other, or by the narrator to the reader)
  - Objects acquired, lost, or destroyed
  - Deaths, injuries, arrivals, departures

Group chapters into **narrative arcs** where natural (e.g., "the apprenticeship years," "the first campaign," "the exile").

---

### 2. Character State Tracker

For each **major character** who appears in your chapters, note:

- **Physical state:** location, injuries, possessions, appearance changes
- **Knowledge state:** what do they know now that they didn't before? What secrets are they keeping?
- **Relationship to the protagonist:** how has it changed? Any debts, promises, grudges?
- **Last seen:** where/when do they last appear in your chunk?

**Characters to always track** (if they appear):

`[LIST EVERY NAMED CHARACTER WHO COULD PLAUSIBLY MATTER IN THE NEW WORK — err on the side of too many; a minor character the source mentions twice may be a tripwire later]`

---

### 3. Unresolved Threads

Note any **questions raised but not answered** within your chapters:

- Mysteries introduced (e.g., "what is behind the locked door?")
- Foreshadowing that hasn't paid off yet (e.g., the narrator says they will explain something later)
- Promises characters make that remain unfulfilled
- Narrator hints about future events ("If I had known then what I know now...")

---

### 4. Worldbuilding Anchors

Record any **rules, facts, or structures** established:

- **Magic / technology systems:** rules, limits, costs, known practitioners
- **Locations:** physical descriptions, distances, travel times, layout details
- **Political/social structures:** hierarchies, institutions, customs, factions
- **Calendar & time:** how dates work, how long events take, character ages
- **Currency & economy:** denominations, conversion rates, typical prices
- **Naming conventions:** how names, titles, and forms of address work

---

### 5. Voice & Style Reference

Note **the author's actual prose patterns** (not what generic writing advice assumes):

- Recurring phrases or formulations used deliberately
- Character-specific dialogue tics (verbal habits, dialects, oaths, catchphrases — quote examples)
- Structural mechanics (frame devices, POV conventions, how transitions are handled, chapter opening/closing conventions)
- Specific metaphors or images that recur

---

### 6. Continuity Tripwires

Flag anything **easy to get wrong:**

- Specific numbers (ages, prices, dates, distances)
- Who was present at key events (and who was NOT)
- The exact sequence of events when order matters
- Details that seem minor but are referenced later
- Any apparent contradictions within the source text itself

---

## Output Format

Use Markdown headers and bullet points. Be concise but complete. Aim for thoroughness over brevity — it's easier to cut during synthesis than to go back and re-read.

**Example entry for Chapter Summary:**

```
### Chapter 36: "The Reckoning" (the Academy — tribunal hall)
- **Location:** the Academy, tribunal hall
- **Events:** The protagonist's disciplinary hearing for the library
  incident. Her sponsor speaks in her defense. Her stipend is cut to
  half (she notes internally this is survivable but humiliating). Her
  rival smirks through the proceedings and is seen afterward speaking
  with the proctor.
- **Arc:** Second Year at the Academy
```

**Example entry for Character Tracker:**

```
### [Supporting character]
- **Physical:** Healthy; wearing the gray traveling cloak; carrying
  the instrument case.
- **Knowledge:** Knows the protagonist has returned to the city. Does
  NOT know about the letters.
- **Relationship:** Friendly but evasive; deflects questions about
  her employer.
- **Last seen:** Leaving the tavern after their meeting (Ch 38).
```

---

## Synthesis Note (for the merge agent)

Merge all chunk notes into four permanent files:

```
reference/synthesis/
  01_plot_summary.md            # arcs and chapter events, condensed
  02_character_encyclopedia.md  # one entry per character, full state history
  03_threads_and_tripwires.md   # everything the new work must pay or not break
  04_worldbuilding_and_voice.md # rules encyclopedia + voice/dialogue reference
```

Resolve conflicts between chunks by re-checking the source text, not by
majority vote. Target total synthesis length: 5–10% of the source corpus.
