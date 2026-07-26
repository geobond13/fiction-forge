#!/usr/bin/env python3
"""
Rule-based em-dash reduction for fiction manuscripts.

Many drafts (especially AI-assisted ones) over-use em-dashes. This tool
rewrites the most mechanical uses while preserving the one dramatic use
most authors keep: the dialogue interruption (word—").

The target density comes from project.yaml (voice.emdash_per_1k). Measure
your target author's or your own established rate first — sparse styles run
around 0.5/1k words with most of those inside dialogue.

Rules:
1. KEEP: Dialogue interruption (em-dash immediately before closing quote)
2. REPLACE: "— and/but/or/yet/so" connector patterns → comma + conjunction
3. REPLACE: Paired em-dashes (parenthetical) → commas
4. REPLACE: Remaining em-dashes → period or comma based on context

Usage:
    python tools/emdash_reduce.py              # Dry run (default): report only
    python tools/emdash_reduce.py --dry-run    # Same as above, explicit
    python tools/emdash_reduce.py --apply      # Rewrite files in place
"""

import argparse
import re
import sys

from config import load_config, get_structure, get_voice_config

# Ensure Unicode output on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

CONFIG = load_config()
STRUCTURE = get_structure(CONFIG)
VOICE_CONFIG = get_voice_config(CONFIG)

BOOK_DIR = STRUCTURE["book_dir"]

# Target em-dash density (per 1,000 words) from project.yaml
TARGET_PER_1K = VOICE_CONFIG["emdash_per_1k"]

EM_DASH = '—'


def normalize_triple_hyphens(content):
    """Convert --- to em-dash except horizontal rules."""
    lines = content.split('\n')
    result = []
    for line in lines:
        stripped = line.strip()
        if stripped == '---':
            result.append(line)  # Keep horizontal rule
        else:
            result.append(line.replace('---', EM_DASH))
    return '\n'.join(result)


def process_text(content):
    """Apply em-dash reduction rules to text. Returns (new_content, kept, replaced)."""
    # Normalize triple hyphens to Unicode em-dash
    content = normalize_triple_hyphens(content)

    if EM_DASH not in content:
        return content, 0, 0

    # ── Phase 1: Connector patterns → comma + conjunction ──
    # [ \t]* before the em-dash handles spaced style ("word — and") too.
    for conj in ("and", "but", "or", "yet", "so", "then", "just", "only"):
        content = re.sub(rf'[ \t]*{EM_DASH}\s*{conj}\s', f', {conj} ', content)

    # ── Phase 2: Paired em-dashes (parenthetical) → commas ──
    # Match: word—short phrase—word where inner text has no sentence-enders
    def replace_pair(m):
        before = m.group(1)
        inner = m.group(2).strip()
        after = m.group(3)
        return f'{before}, {inner},{after}'

    # Run multiple times to catch nested pairs
    for _ in range(3):
        prev = content
        content = re.sub(
            rf'(\w){EM_DASH}([^{EM_DASH}\n.!?"]{{2,80}}?){EM_DASH}(\s?\w)',
            replace_pair,
            content
        )
        if content == prev:
            break

    # ── Phase 3: Remaining em-dashes ──
    result = []
    i = 0
    n = len(content)
    kept = 0
    replaced = 0

    while i < n:
        if content[i] == EM_DASH:
            keep = False

            # ── KEEP rule: dialogue interruption — em-dash immediately
            #    before a closing quote (word—") ──
            if i + 1 < n and content[i + 1] == '"':
                if i > 0 and content[i - 1].isalpha():
                    keep = True

            if keep:
                result.append(EM_DASH)
                kept += 1
            else:
                # Spaced em-dash style ("word — word"): drop the space before
                # the replacement punctuation so we don't produce "word , word".
                while result and result[-1] in (' ', '\t'):
                    result.pop()
                # Choose replacement based on context
                after_text = content[i + 1:i + 30].lstrip()
                has_space_after = (i + 1 < n and content[i + 1] == ' ')

                if not after_text:
                    # End of content - keep
                    result.append(EM_DASH)
                    kept += 1
                elif after_text[0] == '"':
                    # Before new dialogue → period
                    result.append('.' if has_space_after else '. ')
                    replaced += 1
                elif after_text[0].isupper():
                    # New sentence → period
                    result.append('.' if has_space_after else '. ')
                    replaced += 1
                elif after_text[0] == '*':
                    # Italic text - check if upper inside
                    inner = after_text[1:2] if len(after_text) > 1 else ''
                    if inner and inner.isupper():
                        result.append('.' if has_space_after else '. ')
                    else:
                        result.append(',' if has_space_after else ', ')
                    replaced += 1
                elif after_text[0] == '\n':
                    # Before newline → period
                    result.append('.')
                    replaced += 1
                else:
                    # Lowercase continuation → comma
                    result.append(',' if has_space_after else ', ')
                    replaced += 1

            i += 1
        else:
            result.append(content[i])
            i += 1

    content = ''.join(result)

    # ── Cleanup: fix double punctuation artifacts ──
    content = re.sub(r',\s*,', ',', content)
    content = re.sub(r'\.\s*\.', '.', content)
    content = re.sub(r',\s*\.', '.', content)
    content = re.sub(r'\.\s*,', '.', content)
    content = re.sub(r':\s*,', ':', content)
    content = re.sub(r',\s*:', ':', content)
    content = re.sub(r',\s+,', ',', content)
    # Fix double spaces (preserve leading indentation)
    content = re.sub(r'(?<=\S)  +', ' ', content)
    # Fix period after comma: "word,. Next" → "word. Next"
    content = re.sub(r',\.\s', '. ', content)

    return content, kept, replaced


def process_file(filepath, apply=False):
    """Process a single file. Returns (name, original_count, new_count, word_count)."""
    content = filepath.read_text(encoding='utf-8')
    original_count = normalize_triple_hyphens(content).count(EM_DASH)

    new_content, _kept, _replaced = process_text(content)
    new_count = new_content.count(EM_DASH)
    word_count = len(new_content.split())

    if apply and new_content != content:
        filepath.write_text(new_content, encoding='utf-8')

    return filepath.name, original_count, new_count, word_count


def main():
    parser = argparse.ArgumentParser(
        description="Rule-based em-dash reduction for fiction manuscripts.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Report only, modify nothing (this is the default)")
    parser.add_argument("--apply", action="store_true",
                        help="Rewrite chapter files in place")
    args = parser.parse_args()

    apply = args.apply and not args.dry_run

    if not BOOK_DIR.exists():
        print(f"  Error: Book directory not found: {BOOK_DIR}")
        sys.exit(1)

    files = sorted(BOOK_DIR.glob('*.md'))
    if not files:
        print(f"  No chapter files found in {BOOK_DIR}")
        sys.exit(1)

    total_orig = 0
    total_new = 0
    total_words = 0

    print(f"{'File':<50} {'Before':>6} {'After':>5} {'Cut':>5}")
    print('-' * 70)

    for f in files:
        name, orig, new, words = process_file(f, apply=apply)
        total_orig += orig
        total_new += new
        total_words += words

        if orig > 0:
            print(f"{name:<50} {orig:>6} {new:>5} {orig - new:>5}")

    print('-' * 70)
    print(f"{'TOTAL':<50} {total_orig:>6} {total_new:>5} {total_orig - total_new:>5}")

    if total_words > 0:
        print(f"\nDensity: {total_orig / total_words * 1000:.2f} → "
              f"{total_new / total_words * 1000:.2f} per 1k words")
        print(f"Reduction: {total_orig} → {total_new} "
              f"({(1 - total_new / max(1, total_orig)) * 100:.1f}% cut)")
        print(f"Target: ~{int(total_words * TARGET_PER_1K / 1000)} "
              f"({TARGET_PER_1K:.2f}/1k, from project.yaml voice.emdash_per_1k)")

    if apply:
        print("\n[FILES MODIFIED]")
    else:
        print("\n[DRY RUN - no files modified. Use --apply to rewrite.]")


if __name__ == '__main__':
    main()
