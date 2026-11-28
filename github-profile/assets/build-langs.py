#!/usr/bin/env python3
"""
Builds assets/languages.svg — the "named in the work" language chart.

Every technology you list in a project entry in README.md belongs here too.
Change PROJECTS below, run this file, and the artwork rebuilds:

    cd assets && python3 build-langs.py

The output is a standalone SVG (no external files, no web fonts), because
GitHub refuses to render an <img> SVG that loads anything from outside.
"""

from pathlib import Path
from xml.sax.saxutils import escape

# ── the source of truth ─────────────────────────────────────────────────
# Count each project's own stack line. Kenya-Books' two come from the
# repository's own language breakdown.
PROJECTS = {
    "Mavuno Bora": ["JavaScript", "HTML", "CSS", "MySQL"],
    "Kenya-Books": ["TypeScript", "JavaScript"],
    "Trusted Online Pharmacy": ["React", "Node.js", "Express", "MySQL", "Tailwind CSS", "Docker"],
    "Cafeteria": ["React", "Node.js", "Express", "Tailwind CSS", "MongoDB"],
    "Devil's Trial": ["HTML", "JavaScript", "CSS"],
}

# ── palette, straight from the logo ─────────────────────────────────────
BG = "#0D1117"
TRACK = "#161B22"
TEXT = "#C9D1D9"
MUTED = "#6E7681"
TEAL = "#03ABA1"
DEEP = "#066C7B"
DARK = "#0E4B54"
RULE = "#1F262E"

W = 1200
ROW_H = 34
TOP = 132
PAD = 8
LABEL_W = 172
COUNT_W = 150


def tally():
    counts = {}
    seen = {}
    for stack in PROJECTS.values():
        for tech in stack:
            counts[tech] = counts.get(tech, 0) + 1
            seen.setdefault(tech, len(seen))
    # most used first; ties fall back to the order they first appear
    return sorted(counts.items(), key=lambda kv: (-kv[1], seen[kv[0]]))


def build():
    rows = tally()
    mentions = sum(c for _, c in rows)
    height = TOP + len(rows) * ROW_H + 44
    busiest = max(c for _, c in rows) if rows else 1
    bar_max = W - LABEL_W - COUNT_W - PAD * 2

    shade = [TEAL, TEAL, TEAL, DEEP, DEEP, DEEP, DARK, DARK, DARK]

    out = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" '
        f'viewBox="0 0 {W} {height}" role="img" '
        f'aria-label="Technologies named across the projects">'
    )
    out.append(f'<rect width="{W}" height="{height}" fill="{BG}"/>')

    # heading
    out.append(
        f'<text x="{PAD}" y="52" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" '
        f'font-size="15" letter-spacing="4" fill="{TEAL}">NAMED IN THE WORK</text>'
    )
    out.append(
        f'<text x="{W - PAD}" y="52" text-anchor="end" '
        f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12" '
        f'letter-spacing="2" fill="{MUTED}">{mentions} NAMED ACROSS {len(PROJECTS)} PROJECTS</text>'
    )
    out.append(f'<line x1="{PAD}" y1="72" x2="{W - PAD}" y2="72" stroke="{RULE}" stroke-width="1"/>')
    out.append(
        f'<text x="{PAD}" y="98" font-family="ui-sans-serif, Helvetica, Arial, sans-serif" '
        f'font-size="12" fill="{MUTED}">every technology a project names, counted once per project</text>'
    )

    for i, (tech, count) in enumerate(rows):
        y = TOP + i * ROW_H
        width = max(6, round(bar_max * count / busiest))
        pct = count / mentions * 100
        out.append(
            f'<text x="{PAD}" y="{y + 14}" font-family="ui-sans-serif, Helvetica, Arial, sans-serif" '
            f'font-size="14" fill="{TEXT}">{escape(tech)}</text>'
        )
        out.append(
            f'<rect x="{LABEL_W}" y="{y + 3}" width="{bar_max}" height="12" rx="3" fill="{TRACK}"/>'
        )
        out.append(
            f'<rect x="{LABEL_W}" y="{y + 3}" width="{width}" height="12" rx="3" '
            f'fill="{shade[i] if i < len(shade) else DARK}"/>'
        )
        out.append(
            f'<text x="{W - PAD}" y="{y + 14}" text-anchor="end" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12" '
            f'fill="{MUTED}">{count} · {pct:.0f}%</text>'
        )

    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    path = Path(__file__).with_name("languages.svg")
    path.write_text(build() + "\n", encoding="utf-8")
    print(f"wrote {path} ({path.stat().st_size:,} bytes)")
