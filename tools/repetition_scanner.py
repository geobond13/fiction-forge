#!/usr/bin/env python3
"""
Cross-chapter repetition scanner for fiction manuscripts.

Detects duplicated phrases, contradictory details, and repeated dialogue
beats across chapters. Three detection layers:

  Layer 1: N-gram phrase matching (4/5/6-word phrases across chapters)
  Layer 2: Concrete detail tracking (food, objects, gestures) with conflict detection
  Layer 3: Dialogue beat fingerprinting (same beat types in nearby chapters)

Project-specific lexicons (signature phrases, intentional motifs, extra detail
trackers) live in project.yaml under the `repetition:` section.

Usage:
    python tools/repetition_scanner.py                    # Full scan
    python tools/repetition_scanner.py --chapters 1-5     # Range
    python tools/repetition_scanner.py --window 10        # Wider comparison window
    python tools/repetition_scanner.py --layer 1          # Phrase matching only
    python tools/repetition_scanner.py --summary          # Console only, no JSON
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from difflib import SequenceMatcher

from config import load_config, get_structure, get_repetition_config

# Ensure Unicode output on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

CONFIG = load_config()
STRUCTURE = get_structure(CONFIG)
REP_CONFIG = get_repetition_config(CONFIG)

BOOK_DIR = STRUCTURE["book_dir"]
OUTPUT_DIR = STRUCTURE["output_dir"]

# Default comparison window (chapters)
DEFAULT_WINDOW = REP_CONFIG["window"]

# N-gram sizes to extract
NGRAM_SIZES = REP_CONFIG["ngram_sizes"]

# Phrases appearing in this many+ chapters are considered common and skipped
STOPGRAM_THRESHOLD = REP_CONFIG["stopgram_threshold"]

# Fuzzy match threshold for dialogue lines
FUZZY_THRESHOLD = REP_CONFIG["fuzzy_threshold"]

# Minimum dialogue line length (words) for fuzzy matching
MIN_DIALOGUE_WORDS = REP_CONFIG["min_dialogue_words"]

# Distinctive short phrases (2-3 words) — always tracked across chapters.
# These are project-specific: configure in project.yaml (repetition.distinctive_phrases).
DISTINCTIVE_PHRASES = REP_CONFIG["distinctive_phrases"]

# Intentional motif allowlist — downgrades matches to INFO.
# Project-specific: configure in project.yaml (repetition.motif_allowlist).
MOTIF_ALLOWLIST = REP_CONFIG["motif_allowlist"]

# ---------------------------------------------------------------------------
# Stopgrams — common English narrative phrases to always skip.
# Extend per-project via project.yaml (repetition.extra_stopgrams).
# ---------------------------------------------------------------------------

BUILTIN_STOPGRAMS = {
    "the end of the",
    "the rest of the",
    "the back of the",
    "the edge of the",
    "the side of the",
    "the top of the",
    "the kind of thing",
    "the sort of thing",
    "at the end of",
    "at the edge of",
    "on the other side",
    "in the middle of",
    "out of the way",
    "the other side of",
    "the middle of the",
    "for a long time",
    "for the first time",
    "a long time ago",
    "the first time i",
    "the bottom of the",
    "the front of the",
    "in front of the",
    "the back of his",
    "the back of my",
    "i didn't know what",
    "i didn't want to",
    "he didn't say anything",
    "one of the most",
    "it was the first",
    "it was the kind",
    "as if it were",
    "as if he were",
    "as if she were",
    "i could feel the",
    "i could see the",
    "he looked at me",
    "she looked at me",
    "i looked at him",
    "i looked at her",
    "i shook my head",
    "he shook his head",
    "she shook her head",
    "i took a deep",
    "a deep breath and",
    "i didn't know how",
    "he didn't know what",
    "there was nothing i",
    "there was something about",
    "it was hard to",
    "it was as if",
    "it was not the",
    "it was the sort",
    "the sound of the",
    "on the edge of",
    "the palm of his",
    "the tip of his",
    "it would have been",
    "what do you mean",
    "what are you doing",
    "do you want to",
    "i want you to",
    "he turned to look",
    "she turned to look",
    "i could not help",
    # Common narrative phrases
    "he said his voice",
    "she said her voice",
    "i said my voice",
    "his voice was quiet",
    "his voice was flat",
    "his voice was soft",
    "for a long moment",
    "a long moment before",
    "after a long moment",
    "he looked at her",
    "she looked at him",
    "he was quiet for",
    "she was quiet for",
    "the way a man",
    "the way you might",
    "the kind of quiet",
    "the kind of man",
    "his eyes were dark",
    "and for a moment",
    "and for just a",
    "but for a moment",
    "for just a moment",
    "a moment before he",
    "he picked up a",
    "she picked up a",
    "i picked up the",
    "of a man who",
    "of a man who has",
    "the eyes of a",
    "i opened my mouth",
    "he opened his mouth",
    "she opened her mouth",
    "in a long time",
    "something that was not",
    "he did not look",
    "she did not look",
    "i did not look",
    "was the first time",
    "might have been a",
    "that might have been",
    "would have been a",
    "could have been a",
    "in the back of",
    "in the center of",
    "i want you to know",
    "looked down at the",
    "she moved through the",
    "looked at his hands",
    "looked at my hands",
    "the weight of the",
    "the grain of the",
}

STOPGRAMS = BUILTIN_STOPGRAMS | set(REP_CONFIG["extra_stopgrams"])

# ---------------------------------------------------------------------------
# Layer 2: Concrete detail categories
# ---------------------------------------------------------------------------

# (category, subcategory, regex_pattern)
# Regex should capture the qualifying adjective/descriptor in group 1 if possible.
# These defaults cover common concrete details in prose fiction; add
# project-specific trackers via project.yaml (repetition.extra_detail_categories).
BUILTIN_DETAIL_CATEGORIES = [
    # Food & drink
    ("food", "bread", r"\b(stale|fresh|dense|yesterday'?s|golden|warm|hard|dark|thick)\s+bread\b|\bbread\s+(?:was|were)\s+(stale|fresh|dense|hard|warm|yesterday'?s)\b"),
    ("food", "cheese", r"\b(sharp|mild|soft|hard|white|yellow|crumbling|old)\s+cheese\b|\bcheese\s+(?:was|were)\s+(sharp|mild|soft|hard)\b"),
    ("food", "wine", r"\b(dark|red|white|sweet|sour|warm|cheap|good|fine|old)\s+wine\b|\bwine\s+(?:was|were)\s+(dark|red|sweet|sour|warm)\b"),
    ("food", "ale", r"\b(dark|pale|warm|flat|cold|cheap|thin|bitter|good)\s+ale\b|\bale\s+(?:was|were)\s+(dark|warm|flat|cold)\b"),
    ("food", "stew", r"\b(thin|thick|hot|warm|cold|hearty|watery)\s+stew\b|\bstew\s+(?:was|were)\s+(thin|thick|hot|warm|cold)\b"),
    ("food", "coffee_tea", r"\b(black|strong|weak|cold|hot|bitter|sweet|lukewarm)\s+(?:coffee|tea)\b"),

    # Appearance
    ("appearance", "hair_color", r"\b(?:his|her|the)\s+(red|dark|black|brown|blonde|golden|grey|gray|white|copper|auburn)\s+hair\b"),
    ("appearance", "eye_color", r"\b(?:his|her|those|the)\s+(dark|bright|green|blue|grey|gray|brown|black|hazel)\s+eyes\b"),

    # Objects
    ("object", "coat_cloak", r"\b(?:his|her|my|the|a)\s+(dark|green|grey|gray|black|brown|heavy|hooded|tattered|worn|long)\s+(?:cloak|coat|jacket)\b"),
    ("object", "key", r"\b(iron|copper|brass|silver|skeleton|old|small|heavy)\s+key\b"),

    # Gestures & actions
    ("gesture", "fire_building", r"\b(?:built?\s+(?:up\s+)?the\s+fire|building\s+the\s+fire|coax(?:ed|ing)\s+(?:a\s+)?flame|struck\s+the\s+flint|tended?\s+(?:the\s+)?(?:fire|flames?))\b"),
    ("gesture", "deep_breath", r"\b(?:took|drew|let\s+out)\s+a\s+(deep|long|slow|shaky|steadying)\s+breath\b"),

    # Atmosphere
    ("atmosphere", "no_wind", r"\bno\s+wind\b|\bperfectly\s+still\b|\bthe\s+air\s+(?:was|hung)\s+still\b"),
]

DETAIL_CATEGORIES = BUILTIN_DETAIL_CATEGORIES + list(REP_CONFIG["extra_detail_categories"])

# ---------------------------------------------------------------------------
# Layer 3: Dialogue beat types
# ---------------------------------------------------------------------------

# (beat_type, regex, is_generic)
# is_generic=True means it won't be flagged for cross-chapter matches.
# Add project-specific beats via project.yaml (repetition.extra_dialogue_beats).
BUILTIN_DIALOGUE_BEATS = [
    ("offers_food", r'"[^"]*(?:bread|cheese|stew|ale|wine|eat|drink|hungry)[^"]*"', False),
    ("weather_comment", r'"[^"]*(?:rain|wind|cold|storm|weather|sky|clouds|grey|gray)[^"]*"', False),
    ("farewell", r'"[^"]*(?:goodbye|farewell|safe\s+travels|take\s+care|be\s+well|go\s+now)[^"]*"', False),
    ("threat", r'"[^"]*(?:kill\s+you|hurt\s+you|destroy|make\s+you\s+pay|regret|suffer)[^"]*"', False),
    ("confession", r'"[^"]*(?:truth\s+is|i\s+should\s+tell|have\s+to\s+tell|admit|confess|secret)[^"]*"', False),
    ("reassurance", r'"[^"]*(?:it\'?s?\s+(?:going\s+to\s+be|all\s+right|okay|fine)|don\'?t\s+worry|you\'?ll\s+be)[^"]*"', False),
    ("asks_question", r'"[^"]*\?"', True),
    ("gives_name", r'"[^"]*(?:my\s+name\s+is|call\s+me|they\s+called?\s+me|i\'?m\s+called)[^"]*"', True),
]

DIALOGUE_BEATS = BUILTIN_DIALOGUE_BEATS + [
    (beat_type, regex, False) for beat_type, regex in REP_CONFIG["extra_dialogue_beats"]
]

# ---------------------------------------------------------------------------
# Severity scoring by chapter distance
# ---------------------------------------------------------------------------

# type -> {distance_bucket: severity}
SEVERITY_MATRIX = {
    "phrase_match": {1: "CRITICAL", 3: "HIGH", 5: "MEDIUM", 999: "LOW"},
    "fuzzy_dialogue": {1: "CRITICAL", 3: "HIGH", 5: "MEDIUM", 999: "LOW"},
    "detail_conflict": {1: "CRITICAL", 3: "HIGH", 5: "MEDIUM", 999: "LOW"},
    "detail_cluster": {1: "HIGH", 3: "MEDIUM", 5: "LOW", 999: None},
    "dialogue_beat": {1: "HIGH", 3: "MEDIUM", 5: "LOW", 999: None},
}

SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFO": 4}


def get_severity(match_type, distance):
    """Get severity based on match type and chapter distance."""
    matrix = SEVERITY_MATRIX.get(match_type, {})
    for threshold in sorted(matrix.keys()):
        if distance <= threshold:
            return matrix[threshold]
    return None


def is_motif(text):
    """Check if text matches an intentional motif (downgraded to INFO)."""
    text_lower = text.lower()
    for motif in MOTIF_ALLOWLIST:
        if motif in text_lower:
            return True
    return False


# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def get_chapters():
    """Return sorted list of chapter files."""
    if not BOOK_DIR.exists():
        return []
    chapters = [c for c in BOOK_DIR.glob("*.md") if not c.name.startswith("Notes")]

    def sort_key(p):
        m = re.match(r'(\d+)', p.name)
        num = int(m.group(1)) if m else 999
        suffix_m = re.match(r'\d+([a-z]?)', p.name)
        suffix = suffix_m.group(1) if suffix_m else ''
        return (num, suffix)

    return sorted(chapters, key=sort_key)


def strip_comments(text):
    """Remove HTML comments."""
    lines = text.split('\n')
    filtered = []
    in_comment = False
    for line in lines:
        if line.strip().startswith('<!--'):
            if '-->' in line:
                continue
            in_comment = True
            continue
        if in_comment and '-->' in line:
            in_comment = False
            continue
        if not in_comment:
            filtered.append(line)
    return '\n'.join(filtered)


def get_chapter_number(filename):
    m = re.match(r'(\d+)', filename)
    return int(m.group(1)) if m else -1


# ---------------------------------------------------------------------------
# Chapter data loading
# ---------------------------------------------------------------------------

def load_chapter_data(chapter_files):
    """Load and preprocess all chapters. Returns list of chapter dicts."""
    chapters = []
    for i, filepath in enumerate(chapter_files):
        text = strip_comments(filepath.read_text(encoding="utf-8"))
        ch_num = get_chapter_number(filepath.name)
        lines = text.split('\n')

        # Extract dialogue lines (text between quotes)
        dialogue_lines = []
        for line_num, line in enumerate(lines, 1):
            for m in re.finditer(r'"([^"]+)"', line):
                dtext = m.group(1).strip()
                if len(dtext.split()) >= 3:
                    dialogue_lines.append({
                        "text": dtext,
                        "line": line_num,
                    })

        chapters.append({
            "file": filepath.name,
            "path": filepath,
            "chapter_num": ch_num,
            "sort_index": i,
            "text": text,
            "lines": lines,
            "dialogue": dialogue_lines,
            "word_count": len(text.split()),
        })

    return chapters


# ---------------------------------------------------------------------------
# Layer 1: N-gram phrase matching
# ---------------------------------------------------------------------------

def extract_ngrams(text, sizes):
    """Extract n-grams of given sizes from text. Returns {phrase: [(line_num, raw_text)]}."""
    lines = text.split('\n')
    ngrams = defaultdict(list)

    for line_num, line in enumerate(lines, 1):
        # Skip headings and scene breaks
        stripped = line.strip()
        if stripped.startswith('#') or stripped == '---' or not stripped:
            continue

        # Tokenize: split on whitespace, strip punctuation from edges
        raw_words = stripped.split()
        words = []
        for w in raw_words:
            cleaned = re.sub(r'^[^a-zA-Z0-9]+|[^a-zA-Z0-9]+$', '', w).lower()
            if cleaned:
                words.append(cleaned)

        for size in sizes:
            for j in range(len(words) - size + 1):
                chunk = words[j:j + size]
                phrase = " ".join(chunk)

                # Skip if in stopgrams
                if phrase in STOPGRAMS:
                    continue

                # Skip if no word has 4+ chars (too generic)
                if not any(len(w) >= 4 for w in chunk):
                    continue

                # Also check 4-gram substrings against stopgrams
                if size > 4:
                    skip = False
                    for k in range(len(chunk) - 3):
                        sub = " ".join(chunk[k:k + 4])
                        if sub in STOPGRAMS:
                            skip = True
                            break
                    if skip:
                        continue

                ngrams[phrase].append((line_num, stripped))

    return ngrams


def find_phrase_matches(chapters, window):
    """Layer 1: Find phrases that appear in multiple chapters."""
    findings = []

    # Build global inverted index: phrase -> {chapter_idx: (line_num, raw_text)}
    # Only store FIRST occurrence per chapter to avoid O(n²) pair explosion
    global_index = defaultdict(dict)
    for ch in chapters:
        ch_ngrams = extract_ngrams(ch["text"], NGRAM_SIZES)
        for phrase, locations in ch_ngrams.items():
            idx = ch["sort_index"]
            if idx not in global_index[phrase]:
                global_index[phrase][idx] = locations[0]  # first occurrence

    # Find phrases appearing in 2+ chapters
    for phrase, ch_locs in global_index.items():
        if len(ch_locs) < 2:
            continue
        if len(ch_locs) >= STOPGRAM_THRESHOLD:
            continue

        # Generate findings for each pair of chapters within window
        sorted_indices = sorted(ch_locs.keys())
        for a_pos in range(len(sorted_indices)):
            for b_pos in range(a_pos + 1, len(sorted_indices)):
                ch_a = sorted_indices[a_pos]
                ch_b = sorted_indices[b_pos]

                distance = ch_b - ch_a
                if distance > window:
                    break  # sorted, so all further will be > window too

                severity = get_severity("phrase_match", distance)
                if severity is None:
                    continue

                if is_motif(phrase):
                    severity = "INFO"

                line_a, text_a = ch_locs[ch_a]
                line_b, text_b = ch_locs[ch_b]

                findings.append({
                    "type": "phrase_match",
                    "phrase": phrase,
                    "ngram_size": len(phrase.split()),
                    "chapter_a": chapters[ch_a]["file"],
                    "chapter_a_num": chapters[ch_a]["chapter_num"],
                    "line_a": line_a,
                    "text_a": text_a[:200],
                    "chapter_b": chapters[ch_b]["file"],
                    "chapter_b_num": chapters[ch_b]["chapter_num"],
                    "line_b": line_b,
                    "text_b": text_b[:200],
                    "distance": distance,
                    "severity": severity,
                })

    # Distinctive short phrases (2-3 words too short for n-gram extraction)
    for phrase in DISTINCTIVE_PHRASES:
        phrase_lower = phrase.lower()
        # First occurrence per chapter only
        ch_locs = {}
        for ch in chapters:
            idx = ch["sort_index"]
            for line_num, line in enumerate(ch["lines"], 1):
                if phrase_lower in line.lower():
                    ch_locs[idx] = (line_num, line.strip()[:200])
                    break

        if len(ch_locs) < 2:
            continue

        sorted_indices = sorted(ch_locs.keys())
        for a_pos in range(len(sorted_indices)):
            for b_pos in range(a_pos + 1, len(sorted_indices)):
                ch_a = sorted_indices[a_pos]
                ch_b = sorted_indices[b_pos]

                distance = ch_b - ch_a
                if distance > window:
                    break

                severity = get_severity("phrase_match", distance)
                if severity is None:
                    continue
                if is_motif(phrase_lower):
                    severity = "INFO"

                line_a, text_a = ch_locs[ch_a]
                line_b, text_b = ch_locs[ch_b]

                findings.append({
                    "type": "phrase_match",
                    "phrase": phrase_lower,
                    "ngram_size": len(phrase_lower.split()),
                    "chapter_a": chapters[ch_a]["file"],
                    "chapter_a_num": chapters[ch_a]["chapter_num"],
                    "line_a": line_a,
                    "text_a": text_a,
                    "chapter_b": chapters[ch_b]["file"],
                    "chapter_b_num": chapters[ch_b]["chapter_num"],
                    "line_b": line_b,
                    "text_b": text_b,
                    "distance": distance,
                    "severity": severity,
                })

    # Deduplication: longer phrases subsume shorter ones at the same location
    findings.sort(key=lambda f: -f["ngram_size"])
    deduped = []
    seen_locations = set()
    for f in findings:
        # Check if a longer phrase already covers this location
        is_subsumed = False
        for seen in seen_locations:
            if (seen[0] == f["chapter_a"] and seen[2] == f["chapter_b"]
                    and abs(seen[1] - f["line_a"]) <= 1
                    and abs(seen[3] - f["line_b"]) <= 1
                    and f["phrase"] in seen[4]):
                is_subsumed = True
                break
        if not is_subsumed:
            deduped.append(f)
            seen_locations.add((f["chapter_a"], f["line_a"],
                                f["chapter_b"], f["line_b"], f["phrase"]))

    return deduped


def find_fuzzy_dialogue_matches(chapters, window):
    """Layer 1b: Find near-duplicate dialogue lines across nearby chapters."""
    findings = []

    # Pre-compute lowered dialogue and word sets for fast pre-filtering
    for ch in chapters:
        for d in ch["dialogue"]:
            d["_lower"] = d["text"].lower()
            d["_words"] = set(d["_lower"].split())
            d["_wcount"] = len(d["text"].split())

    for i, ch_a in enumerate(chapters):
        for j in range(i + 1, min(i + window + 1, len(chapters))):
            ch_b = chapters[j]
            distance = j - i

            for da in ch_a["dialogue"]:
                if da["_wcount"] < MIN_DIALOGUE_WORDS:
                    continue
                for db in ch_b["dialogue"]:
                    if db["_wcount"] < MIN_DIALOGUE_WORDS:
                        continue

                    # Length pre-filter: skip if lengths differ by >40%
                    len_ratio = min(da["_wcount"], db["_wcount"]) / max(da["_wcount"], db["_wcount"])
                    if len_ratio < 0.6:
                        continue

                    # Word overlap pre-filter: need >40% shared words
                    overlap = len(da["_words"] & db["_words"])
                    union = len(da["_words"] | db["_words"])
                    if union > 0 and overlap / union < 0.4:
                        continue

                    ratio = SequenceMatcher(None, da["_lower"], db["_lower"]).ratio()
                    if ratio >= FUZZY_THRESHOLD:
                        severity = get_severity("fuzzy_dialogue", distance)
                        if severity is None:
                            continue
                        if is_motif(da["text"]) or is_motif(db["text"]):
                            severity = "INFO"

                        findings.append({
                            "type": "fuzzy_dialogue",
                            "similarity": round(ratio, 3),
                            "chapter_a": ch_a["file"],
                            "chapter_a_num": ch_a["chapter_num"],
                            "line_a": da["line"],
                            "text_a": da["text"][:200],
                            "chapter_b": ch_b["file"],
                            "chapter_b_num": ch_b["chapter_num"],
                            "line_b": db["line"],
                            "text_b": db["text"][:200],
                            "distance": distance,
                            "severity": severity,
                        })

    return findings


# ---------------------------------------------------------------------------
# Layer 2: Concrete detail tracking
# ---------------------------------------------------------------------------

def find_detail_matches(chapters, window):
    """Layer 2: Track concrete details and find conflicts/clusters."""
    findings = []

    # Extract all detail occurrences per chapter
    detail_index = []
    for ch in chapters:
        for category, subcategory, regex in DETAIL_CATEGORIES:
            for line_num, line in enumerate(ch["lines"], 1):
                for m in re.finditer(regex, line, re.IGNORECASE):
                    # Try to extract the qualifying adjective
                    adjective = None
                    for g in range(1, len(m.groups()) + 1):
                        if m.group(g):
                            adjective = m.group(g).lower()
                            break

                    detail_index.append({
                        "chapter_idx": ch["sort_index"],
                        "category": category,
                        "subcategory": subcategory,
                        "adjective": adjective,
                        "line": line_num,
                        "text": line.strip()[:200],
                        "file": ch["file"],
                        "chapter_num": ch["chapter_num"],
                    })

    # Group by (category, subcategory)
    by_detail = defaultdict(list)
    for d in detail_index:
        by_detail[(d["category"], d["subcategory"])].append(d)

    for (category, subcategory), occurrences in by_detail.items():
        if len(occurrences) < 2:
            continue

        # Sort by chapter position
        occurrences.sort(key=lambda x: (x["chapter_idx"], x["line"]))

        # Deduplicate: one finding per chapter pair per subcategory per type
        seen_conflict_pairs = set()
        seen_cluster_pairs = set()

        # Check for conflicts (same detail, different adjective in nearby chapters)
        for i in range(len(occurrences)):
            for j in range(i + 1, len(occurrences)):
                a = occurrences[i]
                b = occurrences[j]
                if a["chapter_idx"] == b["chapter_idx"]:
                    continue

                distance = abs(b["chapter_idx"] - a["chapter_idx"])
                if distance > window:
                    continue

                pair_key = (a["chapter_idx"], b["chapter_idx"])

                # Conflict: different adjectives
                if (a["adjective"] and b["adjective"]
                        and a["adjective"] != b["adjective"]):
                    if pair_key in seen_conflict_pairs:
                        continue
                    seen_conflict_pairs.add(pair_key)

                    severity = get_severity("detail_conflict", distance)
                    if severity is None:
                        continue

                    findings.append({
                        "type": "detail_conflict",
                        "category": category,
                        "subcategory": subcategory,
                        "adjective_a": a["adjective"],
                        "adjective_b": b["adjective"],
                        "chapter_a": a["file"],
                        "chapter_a_num": a["chapter_num"],
                        "line_a": a["line"],
                        "text_a": a["text"],
                        "chapter_b": b["file"],
                        "chapter_b_num": b["chapter_num"],
                        "line_b": b["line"],
                        "text_b": b["text"],
                        "distance": distance,
                        "severity": severity,
                    })

                # Cluster: same detail echoed (same or no adjective)
                elif a["adjective"] == b["adjective"] or not a["adjective"] or not b["adjective"]:
                    if pair_key in seen_cluster_pairs:
                        continue
                    seen_cluster_pairs.add(pair_key)

                    severity = get_severity("detail_cluster", distance)
                    if severity is None:
                        continue

                    if is_motif(a["text"]) or is_motif(b["text"]):
                        severity = "INFO"

                    findings.append({
                        "type": "detail_cluster",
                        "category": category,
                        "subcategory": subcategory,
                        "adjective": a["adjective"] or b["adjective"],
                        "chapter_a": a["file"],
                        "chapter_a_num": a["chapter_num"],
                        "line_a": a["line"],
                        "text_a": a["text"],
                        "chapter_b": b["file"],
                        "chapter_b_num": b["chapter_num"],
                        "line_b": b["line"],
                        "text_b": b["text"],
                        "distance": distance,
                        "severity": severity,
                    })

    return findings


# ---------------------------------------------------------------------------
# Layer 3: Dialogue beat fingerprinting
# ---------------------------------------------------------------------------

def find_dialogue_beat_matches(chapters, window):
    """Layer 3: Flag same dialogue beat types in consecutive/nearby chapters."""
    findings = []

    # Classify dialogue beats per chapter
    chapter_beats = []
    for ch in chapters:
        beats = defaultdict(list)
        for line_num, line in enumerate(ch["lines"], 1):
            for beat_type, regex, is_generic in DIALOGUE_BEATS:
                if is_generic:
                    continue
                if re.search(regex, line, re.IGNORECASE):
                    beats[beat_type].append({
                        "line": line_num,
                        "text": line.strip()[:200],
                    })
        chapter_beats.append(beats)

    # Compare nearby chapters
    for i in range(len(chapters)):
        for j in range(i + 1, min(i + window + 1, len(chapters))):
            distance = j - i
            beats_a = chapter_beats[i]
            beats_b = chapter_beats[j]

            for beat_type in beats_a:
                if beat_type in beats_b:
                    severity = get_severity("dialogue_beat", distance)
                    if severity is None:
                        continue

                    # Use first occurrence from each chapter
                    a = beats_a[beat_type][0]
                    b = beats_b[beat_type][0]

                    findings.append({
                        "type": "dialogue_beat",
                        "beat_type": beat_type,
                        "chapter_a": chapters[i]["file"],
                        "chapter_a_num": chapters[i]["chapter_num"],
                        "line_a": a["line"],
                        "text_a": a["text"],
                        "chapter_b": chapters[j]["file"],
                        "chapter_b_num": chapters[j]["chapter_num"],
                        "line_b": b["line"],
                        "text_b": b["text"],
                        "distance": distance,
                        "severity": severity,
                    })

    return findings


# ---------------------------------------------------------------------------
# Output formatting
# ---------------------------------------------------------------------------

def print_summary(all_findings, chapters):
    """Print console summary table."""
    tier_counts = defaultdict(int)
    for f in all_findings:
        tier_counts[f["severity"]] += 1

    type_counts = defaultdict(int)
    for f in all_findings:
        type_counts[f["type"]] += 1

    print(f"\n{'=' * 80}")
    print(f"  Cross-Chapter Repetition Scan — {len(chapters)} chapters")
    print(f"{'=' * 80}")

    print(f"\n  Severities: CRITICAL={tier_counts.get('CRITICAL', 0)}  "
          f"HIGH={tier_counts.get('HIGH', 0)}  "
          f"MEDIUM={tier_counts.get('MEDIUM', 0)}  "
          f"LOW={tier_counts.get('LOW', 0)}  "
          f"INFO={tier_counts.get('INFO', 0)}")

    print(f"\n  Detection layers:")
    print(f"    phrase_match:    {type_counts.get('phrase_match', 0):>4} findings")
    print(f"    fuzzy_dialogue:  {type_counts.get('fuzzy_dialogue', 0):>4} findings")
    print(f"    detail_conflict: {type_counts.get('detail_conflict', 0):>4} findings")
    print(f"    detail_cluster:  {type_counts.get('detail_cluster', 0):>4} findings")
    print(f"    dialogue_beat:   {type_counts.get('dialogue_beat', 0):>4} findings")
    print(f"    {'':>17} ────")
    print(f"    total:           {len(all_findings):>4}")

    # CRITICAL and HIGH findings
    critical_high = [f for f in all_findings
                     if f["severity"] in ("CRITICAL", "HIGH")]
    if critical_high:
        critical_high.sort(key=lambda f: (SEVERITY_ORDER.get(f["severity"], 9),
                                          f.get("distance", 0)))
        print(f"\n  {'─' * 76}")
        print(f"  CRITICAL & HIGH findings:")
        print(f"  {'─' * 76}")
        for f in critical_high:
            sev = f["severity"]
            ftype = f["type"]
            ch_a = f.get("chapter_a_num", "?")
            ch_b = f.get("chapter_b_num", "?")

            if ftype == "phrase_match":
                print(f"\n  [{sev}] {ftype}: Ch {ch_a} ↔ Ch {ch_b} (dist={f['distance']})")
                print(f"    phrase: \"{f['phrase']}\"")
                print(f"    Ch {ch_a} L{f['line_a']}: {f['text_a'][:100]}")
                print(f"    Ch {ch_b} L{f['line_b']}: {f['text_b'][:100]}")
            elif ftype == "fuzzy_dialogue":
                print(f"\n  [{sev}] {ftype}: Ch {ch_a} ↔ Ch {ch_b} (sim={f['similarity']}, dist={f['distance']})")
                print(f"    Ch {ch_a} L{f['line_a']}: \"{f['text_a'][:100]}\"")
                print(f"    Ch {ch_b} L{f['line_b']}: \"{f['text_b'][:100]}\"")
            elif ftype == "detail_conflict":
                print(f"\n  [{sev}] {ftype}: {f['subcategory']} — Ch {ch_a} ↔ Ch {ch_b} (dist={f['distance']})")
                print(f"    Ch {ch_a}: {f['adjective_a']} → {f['text_a'][:100]}")
                print(f"    Ch {ch_b}: {f['adjective_b']} → {f['text_b'][:100]}")
            elif ftype == "detail_cluster":
                print(f"\n  [{sev}] {ftype}: {f['subcategory']} — Ch {ch_a} ↔ Ch {ch_b} (dist={f['distance']})")
                print(f"    Ch {ch_a} L{f['line_a']}: {f['text_a'][:100]}")
                print(f"    Ch {ch_b} L{f['line_b']}: {f['text_b'][:100]}")
            elif ftype == "dialogue_beat":
                print(f"\n  [{sev}] {ftype}: {f['beat_type']} — Ch {ch_a} ↔ Ch {ch_b} (dist={f['distance']})")
                print(f"    Ch {ch_a} L{f['line_a']}: {f['text_a'][:100]}")
                print(f"    Ch {ch_b} L{f['line_b']}: {f['text_b'][:100]}")

    # Chapter hotspot ranking
    hotspot = defaultdict(lambda: defaultdict(int))
    for f in all_findings:
        if f["severity"] in ("CRITICAL", "HIGH", "MEDIUM"):
            sev = f["severity"]
            for key in ("chapter_a", "chapter_b"):
                ch = f.get(key, "")
                if ch:
                    hotspot[ch][sev] += 1

    if hotspot:
        print(f"\n  {'─' * 76}")
        print(f"  Chapter hotspots (CRITICAL/HIGH/MEDIUM findings):")
        print(f"  {'─' * 76}")
        print(f"  {'Chapter':<40} {'CRIT':>5} {'HIGH':>5} {'MED':>5} {'Total':>6}")

        ranked = sorted(hotspot.items(),
                        key=lambda x: (x[1].get("CRITICAL", 0) * 10
                                       + x[1].get("HIGH", 0) * 3
                                       + x[1].get("MEDIUM", 0)),
                        reverse=True)
        for ch_file, counts in ranked[:20]:
            c = counts.get("CRITICAL", 0)
            h = counts.get("HIGH", 0)
            m = counts.get("MEDIUM", 0)
            total = c + h + m
            print(f"  {ch_file:<40} {c:>5} {h:>5} {m:>5} {total:>6}")

    print(f"\n{'=' * 80}\n")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Cross-chapter repetition scanner for fiction manuscripts.")
    parser.add_argument("--chapters", metavar="RANGE",
                        help="Chapter range to scan, e.g. 1-5 or 12")
    parser.add_argument("--window", type=int, default=DEFAULT_WINDOW,
                        help=f"Comparison window in chapters (default: {DEFAULT_WINDOW})")
    parser.add_argument("--layer", type=int, choices=[1, 2, 3],
                        help="Run a single detection layer only")
    parser.add_argument("--summary", action="store_true",
                        help="Console output only, skip JSON report")
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(exist_ok=True)

    # Load chapters
    all_chapters = get_chapters()

    if args.chapters:
        # Parse range like "1-5" or "10-20"
        if "-" in args.chapters:
            start, end = args.chapters.split("-", 1)
            start, end = int(start), int(end)
        else:
            start = end = int(args.chapters)

        # Filter to chapters in range (by chapter number)
        all_chapters = [c for c in all_chapters
                        if start <= get_chapter_number(c.name) <= end]

    if not all_chapters:
        print("No chapters found in the specified range.")
        sys.exit(1)

    print(f"\n  Loading {len(all_chapters)} chapters...")
    chapters = load_chapter_data(all_chapters)

    # Run detection layers
    all_findings = []

    if args.layer is None or args.layer == 1:
        print("  Layer 1: Phrase matching...", end="", flush=True)
        phrase_findings = find_phrase_matches(chapters, args.window)
        all_findings.extend(phrase_findings)
        print(f" {len(phrase_findings)} findings")

        print("  Layer 1b: Fuzzy dialogue matching...", end="", flush=True)
        fuzzy_findings = find_fuzzy_dialogue_matches(chapters, args.window)
        all_findings.extend(fuzzy_findings)
        print(f" {len(fuzzy_findings)} findings")

    if args.layer is None or args.layer == 2:
        print("  Layer 2: Detail tracking...", end="", flush=True)
        detail_findings = find_detail_matches(chapters, args.window)
        all_findings.extend(detail_findings)
        print(f" {len(detail_findings)} findings")

    if args.layer is None or args.layer == 3:
        print("  Layer 3: Dialogue beats...", end="", flush=True)
        beat_findings = find_dialogue_beat_matches(chapters, args.window)
        all_findings.extend(beat_findings)
        print(f" {len(beat_findings)} findings")

    # Sort by severity
    all_findings.sort(key=lambda f: (SEVERITY_ORDER.get(f["severity"], 9),
                                     f.get("distance", 0),
                                     f.get("chapter_a", "")))

    # Print summary
    print_summary(all_findings, chapters)

    # Save JSON report
    if not args.summary:
        report = {
            "total_chapters": len(chapters),
            "total_findings": len(all_findings),
            "window": args.window,
            "tiers": {
                sev: len([f for f in all_findings if f["severity"] == sev])
                for sev in ("CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO")
            },
            "findings": all_findings,
        }

        report_path = OUTPUT_DIR / "repetition_report.json"
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"  Report saved: {report_path}")


if __name__ == "__main__":
    main()
