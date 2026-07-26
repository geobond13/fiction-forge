# Voice Matching: The Measured Method

This guide describes how to make a manuscript sound like a specific target voice — an author you're continuing, or your own earlier books — using measured evidence instead of taste. It was developed on a ~290k-word continuation project matching an existing author's voice, where it produced the single most important finding in the whole project:

> **Generic "de-AI" writing advice had made the prose *less* like the target author, not more.**

The manuscript had been through multiple passes of standard prose hygiene — kill adverbs, cut similes, show don't tell, tighten everything. The result still read as machine-generated to a sensitive ear. When the manuscript was finally *measured* against the target author's actual text, the numbers showed why: the target author uses adverbs at **twice** the manuscript's rate and `as if` similes at **four times** the rate. The generic advice had been applied to a writer who does neither. Every "kill your adverbs" pass moved the prose further from the target.

The lesson: **you cannot edit toward a voice you haven't measured.** "Good writing" is not a direction; the target profile is.

## Step 1: Build the Target Profile

You need the target corpus as plain text — your own earlier books, or (for private study) the author whose voice the project matches. The bigger the better; two full novels (500k+ words) gives stable per-1k rates.

Compute a **per-1,000-word metric profile**. The metrics that matter fall into four groups:

**Syntactic tics** (the AI-signature candidates):
- Sentence-initial negation fragments (`Not a door. A wound.`)
- Em-dash rate
- `not X but Y` constructions
- Abstraction crutches: `the shape of`, `the weight of`, `the sound of`, `the kind of X that`, `for a moment`, `in a way that`, `There was a...` openings

**Texture rates** (the ones generic advice tells you to minimize):
- `-ly` adverb rate
- `as if` / `as though` simile rate

**Sentence rhythm:**
- Mean and median sentence length
- Share of sentences ≤4 words (staccato share)
- Share of sentences >25 words (long-flow share)

**Vocabulary register:**
- Frequency of your most-used abstract/Latinate nouns vs the target's
- Body-language beat vocabulary (see the gesture audit below)

Most of these are one-liners:

```bash
# per-1k rate = count / (total words / 1000)
grep -oE '(^|[.!?"] )Not [A-Za-z]' corpus.txt | wc -l   # negation fragments
grep -o '—' corpus.txt | wc -l                          # em-dashes
grep -oiE 'as if|as though' corpus.txt | wc -l          # similes
grep -oE '\b[a-z]+ly\b' corpus.txt | wc -l              # -ly adverbs
wc -w corpus.txt
```

Sentence rhythm needs a short script (split on sentence-ending punctuation, count words per sentence, report mean/median/distribution). The prose scanner's pattern list ([prose-patterns.md](prose-patterns.md)) is a good starting inventory of tics to measure.

Run the identical measurements on the target corpus and on your manuscript.

## Step 2: Diff Your Manuscript Against the Profile

Put the two profiles side by side. Here is the (real, anonymized) diff table from the case-study project:

| Metric (per 1,000 words) | Target author | Manuscript | Ratio |
|---|---|---|---|
| Sentence-initial `Not ...` | 0.47 | 2.38 | **5.1× over** |
| Em-dash | 0.49 | 2.30 | **4.7× over** |
| `not X but Y` | 0.03 | 0.18 | 6× over |
| `the kind/sort of X that` | 0.025 | 0.16 | 6.3× over |
| `the shape of` | 0.03 | 0.25 | 8.3× over |
| `-ly` adverbs | 16.5 | 8.22 | **HALF — under** |
| `as if` / `as though` | 1.02 | 0.27 | **QUARTER — under** |
| Mean sentence length | 13.0 | 10.2 | short |
| Sentences ≤4 words | 12.6% | 27.4% | **2× over** |

Three findings drove the whole repair pass, and they generalize:

1. **One tic is usually the loudest tell.** Here it was the negation fragment — one every 420 words, five times the target's rate. Find yours; it anchors the rules sheet.
2. **You are probably *under* on something.** This is the counter-intuitive half of the method. A profile diff has two directions, and the fixes for "under" are restorations, not cuts. No amount of subtractive editing can fix an under-target metric.
3. **Chopped rhythm reads as machine.** Stacked 3-word declaratives feel "punchy" in isolation and metronomic at scale. If your staccato share is double the target's, the rhythm itself is the fingerprint.

## Step 3: Fix Toward the Profile — Both Directions

Write the diff into a rules sheet (see the control-doc pattern in [context-management.md](context-management.md)): one numbered rule per out-of-profile metric, each with a numeric target, worked before/after examples, and an explicit *keep* clause. Every editing agent works from that sheet verbatim.

The crucial framing: **this is substitution, not deletion.** Each over-target tic you dissolve is an opportunity to spend an under-target habit. On the case-study project, the standing trade was: every dissolved negation fragment becomes either a plain declarative or an `as if` simile — the target author's actual engine for the same job.

Repair moves for a negation-fragment tic, in order of preference:

**(a) Declare it plainly.** Most negation fragments exist to avoid committing to an image. Commit.

> ✗ `Not a fine mirror. Just cheap silvered glass.`
> ✓ `It was a cheap thing, a rectangle of silvered glass with bubbles trapped under the surface, and everything it showed looked faintly drowned.`

**(b) Convert to a simile** — if your target is simile-rich and you're under quota:

> ✗ `The square at night was a different place. Not a room gone dark. A word when you learn its other meaning.`
> ✓ `The square at night was a different place, different the way a word is different after you learn its second meaning. The stones were the same and the grass was the same, but the arrangement of everything had shifted while my back was turned.`

**(c) Give it to a character.** Negation-as-precision is natural in *dialogue* — people correct each other. Moved into speech, it stops reading as a narration tic.

**(d) Cut it.** Often the negation adds nothing the next sentence doesn't carry.

**And keep a budget, not a ban.** The target author uses the construction too — at 0.47/1k. Keep roughly one per chapter, the one that genuinely earns its turn. A voice profile is a *rate* to hit, not a pattern to exterminate; hitting zero on a tic the target uses is just a new mismatch.

For under-target metrics, the fixes are restorations:

- **Adverbs**: where a sentence was contorted to avoid one, un-contort it. `She said it with a flatness that carried no feeling` → `she said flatly`. Attach them to dialogue tags and small gestures without embarrassment, if that's what the target does.
- **Similes**: spend them where you dissolve abstractions and negations.
- **Sentence length**: when you dissolve a short fragment, **fuse — don't replace it with another short sentence.** Learn the target's default sentence shape (e.g., main clause → comma → expansion → trailing subordinate clause) and build toward it. Reserve short sentences for beats and blows — a death, a door closing — not for weather and feelings.

## The Gesture and Idiom Audits

Two vocabulary-level audits catch what the syntactic metrics miss.

### Gesture vocabulary: plain beats vs "literary" beats

Count your body-language beats against the target's, scaled to manuscript length. The case-study numbers:

| Beat | Target (scaled) | Manuscript | Verdict |
|---|---|---|---|
| `jaw tightened` | 0 | 23 | target **never** writes this |
| `went still` | 0 | 23 | never |
| `flinched` | 1 | 28 | 28× over |
| `swallowed` | 19 | 48 | 2.5× over |
| `nodded` | 342 | 82 | **4× UNDER** |

The pattern: **the manuscript avoided the plain beat and reached for the significant one.** The target author lets characters simply nod, shrug, look away, say nothing — hundreds of times, without embarrassment. The manuscript wrote `his jaw tightened` because it feels more literary. That reaching *is* the machine sound. The fix: replace most charged beats with plain ones, and reserve the charged beat for the two or three moments per chapter that earn it.

### Idiom vocabulary: does the dialogue swear in-world?

If the target corpus has an invented idiom — oaths, expletives, dialect tags, catchphrases assigned to specific characters — audit whether it survived into your manuscript. On the case-study project it hadn't: the source books' character-specific oaths appeared 50+ times in the target corpus and **zero** times in the manuscript, which swore in generic fantasy stock instead — words that belong to no world.

The repair rule: **swap, don't sprinkle.** Replace existing generic oaths one-for-one with the oath that belongs to that speaker. And dose it — the target's idiom is seasoning, roughly one restoration every few chapters. A character who deploys their signature oath three times in one chapter reads as parody, which is worse than the generic version.

## Word-Count-Neutral Passes and the Subtraction Ceiling

Early editorial passes on any AI-assisted manuscript are rightly subtractive — the first 10–20% of cuts is nearly all gain. But subtraction has a ceiling, and you will hit it: the point where independent read-throughs converge on the same grade and further cutting removes voice instead of fat. On the case-study project, three full passes and five cold reads established the ceiling empirically — the grade stopped moving no matter what was cut.

Past the ceiling, **voice work must be word-count neutral** (±5% per chapter, enforced in the rules sheet). This is a hard guard against the default failure mode: an agent told to "fix the prose" will cut, because cutting is easy and always looks like progress. The rules sheet should say so explicitly:

> This pass is word-count neutral to slightly positive. You will fuse fragments into flowing sentences and restore adverbs and similes. **If a chapter comes back 15% shorter, you did it wrong.**

Word-count bounds are also your cheapest per-chapter verification — a chapter outside the band gets rejected before anyone reads a line.

## Verification

### Per-chapter self-checks

The rules sheet ends with a command block every agent runs before declaring a chapter done — the same greps used for the baseline, with expected directions:

```bash
grep -oE '(^|[.!?"] )Not [A-Za-z]' ch.md | wc -l   # target ≤ profile rate
grep -o '—' ch.md | wc -l                          # target ≤ profile rate
grep -oiE 'as if|as though' ch.md | wc -l          # should GO UP
grep -oE '\b[a-z]+ly\b' ch.md | wc -l              # should GO UP
grep -oiE 'jaw tightened|went still|flinched' ch.md | wc -l   # down hard
grep -oiE '\bnodded\b|\bshrugged\b' ch.md | wc -l  # should GO UP
wc -w ch.md                                        # within ±5% of original
```

Note that half the checks must go **up**. A checklist where every number goes down is a cut pass wearing a voice pass's clothes.

### Batch metric deltas

Re-measure the full profile after each batch of chapters and log the deltas in the program tracker. Run a pilot batch on the two or three worst-offending chapters first, inspect the diffs by hand, and confirm the agents are substituting rather than deleting — *then* scale to parallel waves. A quality gate on the pilot is much cheaper than discovering after thirty chapters that the pass was quietly shrinking the book.

### Blind tag-removal testing

Metrics verify rates; they don't verify that the prose *reads* right. The end-stage test is blind discrimination:

1. Pull short passages (150–300 words) — some from the target corpus, some from your edited manuscript. Strip all identifying context: names, places, invented terms.
2. Give the shuffled, unlabeled set to a reader (or a fresh agent session with no project context) and ask them to sort: which are the target author, which are the imitation, and why.
3. Score it. Perfect discrimination means your voice is still distinguishable — and the *why* answers are your next rules sheet. Near-chance performance is the goal.

On the case-study project, a blind tester distinguished 5 of 6 passages before the measured pass — and the stated tells (staccato negations, dash density) mapped exactly onto the largest profile deviations. That's the loop closing: the blind test finds the tells, the profile quantifies them, the pass repairs them, the next blind test confirms.

### The final check is your ear

After the numbers pass, read the chapter aloud in your head. The question is not "is this clean?" — clean, chopped, epigrammatic prose may be exactly the failure mode you're correcting. The question is: **does this sound like the target voice?** If the target's narration is warm, digressive, and spoken, then warmth, digression, and self-interruption are correctness.

## Practical Tips

- **Measure before the first fix, not after.** The baseline is unrecoverable once editing starts.
- **Exclude out-of-voice matter.** Author's notes, forewords, and afterwords in a deliberate modern voice should be excluded from both measurement and editing — "fixing" them toward the narrator's register is a bug.
- **Never touch dialogue-interruption punctuation** (`"It's the—" She stopped.`) in a dash-reduction pass. List formatting invariants (scene breaks, metadata blocks, headers, emphasis) in the rules sheet's preservation contract.
- **Watch for pass-on-pass damage.** An earlier pass's fix vocabulary becomes the next pass's over-target tic — on the case-study project, a transition pass had converted other constructions *into* em-dash asides, making its chapters the worst dash offenders in the book. Re-measure after every program.
- **Per-file heat maps direct the effort.** Rank chapters by tic density; the worst offenders are usually the high-abstraction chapters (visions, magic, grief), where the tic is the machine's crutch for the ineffable. Those chapters need the concrete-sensory trade (one real sensory detail + one simile per dissolved abstraction), not just substitution.
- **Small numbers are noise.** A single em-dash in a 500-word chapter is 2.0/1k — technically over target, actually fine. Rates need volume; use judgment at chapter scale, rigor at book scale.
