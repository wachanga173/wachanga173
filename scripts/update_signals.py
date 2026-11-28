#!/usr/bin/env python3
"""Recompute the live SIGNALS block in README.md.

Nothing in the output is kept by hand:

* the language table is tallied from the stack line of every project entry
  in README.md (``> `React` `Node.js` … — details``), counted once per project;
* the footer stamp is the date of the newest commit on the branch.

Run it locally with ``python3 scripts/update_signals.py``. In CI the workflow
.github/workflows/signals.yml runs it on every push and once a day, and commits
only when the numbers actually changed.
"""

from __future__ import annotations

import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"

# A project's stack line: a blockquote made only of backticked names, then the
# em-dash detail. Anchored at column 0 so indented examples are never counted.
STACK_LINE = re.compile(r"^>\s+((?:`[^`]+`\s*)+)", re.MULTILINE)
BACKTICK = re.compile(r"`([^`]+)`")

LANGS_START, LANGS_END = "<!-- LANGS:START -->", "<!-- LANGS:END -->"
UPDATED_START, UPDATED_END = "<!-- UPDATED:START -->", "<!-- UPDATED:END -->"

BAR_FULL, BAR_EMPTY, BAR_WIDTH = "\u2588", "\u2591", 10


def stacks(text: str) -> list[list[str]]:
    """Every project's named technologies, in the order they appear."""
    projects = []
    for match in STACK_LINE.finditer(text):
        names = [name.strip() for name in BACKTICK.findall(match.group(1))]
        names = [name for name in names if name]
        if names:
            projects.append(list(dict.fromkeys(names)))
    return projects


def tally(projects: list[list[str]]) -> list[tuple[str, int]]:
    counts: dict[str, int] = {}
    seen: dict[str, int] = {}
    for stack in projects:
        for tech in stack:
            counts[tech] = counts.get(tech, 0) + 1
            seen.setdefault(tech, len(seen))
    return sorted(counts.items(), key=lambda kv: (-kv[1], seen[kv[0]]))


def language_table(projects: list[list[str]]) -> str:
    rows = tally(projects)
    mentions = sum(count for _, count in rows)
    busiest = max((count for _, count in rows), default=1)

    out = [
        f"<sub>**{mentions} named mentions across {len(projects)} projects** "
        f"— recomputed from the stack line of every entry above, once per project.</sub>",
        "",
        "| Technology | Projects | Weight |",
        "|:--|:--:|:--|",
    ]
    for tech, count in rows:
        filled = max(1, round(BAR_WIDTH * count / busiest))
        bar = BAR_FULL * filled + BAR_EMPTY * (BAR_WIDTH - filled)
        share = round(count / mentions * 100)
        out.append(f"| {tech} | {count} | `{bar}` {share}% |")
    return "\n".join(out)


def last_commit_date() -> str:
    """The date the newest commit was made, straight from git."""
    try:
        iso = subprocess.check_output(
            ["git", "log", "-1", "--format=%cI"],
            cwd=ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        iso = ""
    when = datetime.fromisoformat(iso) if iso else datetime.now()
    return f"{when.day} {when.strftime('%B %Y')}"


def replace_block(text: str, start: str, end: str, body: str) -> str:
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
    if not pattern.search(text):
        sys.exit(f"README.md is missing the {start} … {end} markers")
    return pattern.sub(lambda _: f"{start}\n{body}\n{end}", text, count=1)


def replace_inline(text: str, start: str, end: str, body: str) -> str:
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
    if not pattern.search(text):
        sys.exit(f"README.md is missing the {start} … {end} markers")
    return pattern.sub(lambda _: f"{start}{body}{end}", text, count=1)


def main() -> None:
    original = README.read_text(encoding="utf-8")
    projects = stacks(original)
    if not projects:
        sys.exit("no project stack lines found in README.md")

    updated = replace_block(original, LANGS_START, LANGS_END, language_table(projects))
    updated = replace_inline(updated, UPDATED_START, UPDATED_END, last_commit_date())

    if updated == original:
        print("signals already current — nothing to write")
        return

    README.write_text(updated, encoding="utf-8")
    print(f"updated {README.name}: {len(projects)} projects, "
          f"{len(tally(projects))} technologies, dated {last_commit_date()}")


if __name__ == "__main__":
    main()
