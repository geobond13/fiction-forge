#!/usr/bin/env python3
"""
Two-pass chapter renumbering for fiction manuscripts.

Renumbers chapter files in the configured book directory to continuous
numbering (01, 02, ...), updating the "# Chapter NN:" header inside each
file. Front-matter files (number prefix 00, e.g. 00_Prologue.md or
00a_Foreword.md) keep their prefixes and are never renumbered.

Renaming happens in two passes (via temp names) so overlapping old/new
numbers never collide.

Order is the current numeric sort of filenames. After deleting or fusing
chapters, run this to close the gaps. To impose a custom order (e.g. after
reordering scenes), pass --order with a file listing one filename per line.

Usage:
    python tools/renumber.py               # Dry run (default): show the plan
    python tools/renumber.py --dry-run     # Same as above, explicit
    python tools/renumber.py --apply       # Rename files and update headers
    python tools/renumber.py --order order.txt --apply
"""

import argparse
import re
import sys
from pathlib import Path

from config import load_config, get_structure

# Ensure Unicode output on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

CONFIG = load_config()
STRUCTURE = get_structure(CONFIG)

BOOK_DIR = STRUCTURE["book_dir"]


def sort_key(name: str):
    """Sort by (number, letter-suffix), e.g. 00 < 00a < 01 < 02."""
    m = re.match(r'(\d+)([a-z]?)', name)
    if m:
        return (int(m.group(1)), m.group(2))
    return (999, name)


def get_number_prefix(filename: str) -> str | None:
    """Extract the number prefix from a filename like '07b_Title.md' -> '07b'."""
    m = re.match(r'^(\d+[a-z]?)_', filename)
    return m.group(1) if m else None


def get_title_part(filename: str) -> str | None:
    """Extract the title portion from a filename (after the number prefix)."""
    m = re.match(r'^\d+[a-z]?_(.+)\.md$', filename)
    return m.group(1) if m else None


def load_ordered_files(order_file: Path | None) -> list[str]:
    """Return chapter filenames in story order.

    Default: numeric sort of files in the book directory. With --order,
    the explicit list from the given file (one filename per line, # comments
    allowed) is used and verified against the directory contents.
    """
    actual = sorted(
        (p.name for p in BOOK_DIR.glob("*.md") if not p.name.startswith("Notes")),
        key=sort_key,
    )

    if order_file is None:
        return actual

    ordered = []
    for line in order_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            ordered.append(line)

    missing = [f for f in ordered if not (BOOK_DIR / f).exists()]
    if missing:
        print(f"ERROR: Files in order list not found in {BOOK_DIR}:")
        for f in missing:
            print(f"  {f}")
        sys.exit(1)

    unlisted = set(actual) - set(ordered)
    if unlisted:
        print(f"WARNING: Files in {BOOK_DIR} not in order list (will NOT be renumbered):")
        for f in sorted(unlisted):
            print(f"  {f}")

    return ordered


def update_chapter_header(filepath: Path, new_num_str: str) -> bool:
    """Update the chapter number in the file's '# Chapter NN:' header line."""
    content = filepath.read_text(encoding="utf-8")

    pattern = re.compile(r'^(# Chapter )\d+[a-z]?(:)', re.MULTILINE)
    new_content = pattern.sub(rf'\g<1>{new_num_str}\2', content, count=1)

    if new_content != content:
        filepath.write_text(new_content, encoding="utf-8")
        return True
    return False


def main():
    parser = argparse.ArgumentParser(
        description="Two-pass chapter renumbering for fiction manuscripts.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show the rename plan, modify nothing (this is the default)")
    parser.add_argument("--apply", action="store_true",
                        help="Rename files and update chapter headers")
    parser.add_argument("--order", metavar="FILE",
                        help="File listing chapter filenames in story order, one per line")
    args = parser.parse_args()

    apply = args.apply and not args.dry_run

    if not BOOK_DIR.exists():
        print(f"ERROR: Book directory not found: {BOOK_DIR}")
        sys.exit(1)

    ordered_files = load_ordered_files(Path(args.order) if args.order else None)
    if not ordered_files:
        print(f"No chapter files found in {BOOK_DIR}")
        sys.exit(1)

    # Split front matter (number prefix 00, 00a, ...) from numbered chapters.
    front_matter = [f for f in ordered_files
                    if (m := re.match(r'(\d+)', f)) and int(m.group(1)) == 0]
    chapters = [f for f in ordered_files if f not in front_matter]

    # Zero-pad width: at least 2 digits, more for 100+ chapter books
    width = max(2, len(str(len(chapters))))

    # Build rename map: (old_name, new_name, old_num, new_num)
    renames = []
    skipped = []
    for i, old_name in enumerate(chapters, start=1):
        title = get_title_part(old_name)
        old_num = get_number_prefix(old_name)
        if title is None or old_num is None:
            skipped.append(old_name)
            continue
        new_num = f"{i:0{width}d}"
        new_name = f"{new_num}_{title}.md"
        if old_name != new_name:
            renames.append((old_name, new_name, old_num, new_num))

    print(f"Total files: {len(ordered_files)} "
          f"({len(front_matter)} front matter + {len(chapters)} chapters)")
    if skipped:
        print(f"Skipped (no NN_Title.md pattern): {skipped}")
    print(f"Files to rename: {len(renames)}")
    if chapters:
        print(f"Final range: 01-{len(chapters):0{width}d}"
              + (f" (front matter unchanged: {', '.join(front_matter)})" if front_matter else ""))
    print()

    if not renames:
        print("Nothing to do — numbering is already continuous.")
        return

    if not apply:
        print("=== DRY RUN (use --apply to execute) ===")
        for old, new, old_num, new_num in renames:
            print(f"  {old} -> {new}  (Ch {old_num} -> Ch {new_num})")
        return

    # PASS 1: Rename all files to temp names to avoid collisions
    print("Pass 1: Renaming to temp names...")
    temp_map = {}
    for old, new, old_num, new_num in renames:
        temp_name = f"_TEMP_{old}"
        (BOOK_DIR / old).rename(BOOK_DIR / temp_name)
        temp_map[temp_name] = (new, old_num, new_num)
        print(f"  {old} -> {temp_name}")

    # PASS 2: Rename temp names to final names + update headers
    print("\nPass 2: Renaming to final names and updating headers...")
    for temp_name, (new_name, old_num, new_num) in temp_map.items():
        new_path = BOOK_DIR / new_name
        (BOOK_DIR / temp_name).rename(new_path)

        updated = update_chapter_header(new_path, new_num)
        status = "(header updated)" if updated else "(no header change)"
        print(f"  {temp_name} -> {new_name} {status}")

    print(f"\nDone! Renumbered {len(renames)} files.")


if __name__ == '__main__':
    main()
