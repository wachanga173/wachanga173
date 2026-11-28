#!/usr/bin/env python3
"""Writes the contribution numbers into README.md, straight from GitHub.

The source is GitHub's own contribution calendar page for the account — the
same figures the profile shows, no token and no third-party badge. Each day
carries its exact count in the calendar markup, so totals and streaks are
computed rather than estimated. If that page is unavailable, the public
calendar mirror is used instead; if neither answers, the README is left alone
and the script still exits 0.

    python scripts/update_stats.py

Two things are written, and only when a number actually changed:

* the one-line caption between STATS:START and STATS:END, which is the exact
  figure straight from the calendar;
* a short ``v=`` stamp on the stats and streak cards. The cards cache for hours
  at the service and again at GitHub's image proxy, so the stamp — derived from
  the numbers themselves — is what makes them refetch, and it stays identical
  while nothing has moved.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
LOGIN = os.environ.get("GH_LOGIN") or "wachanga173"
START, END = "<!-- STATS:START -->", "<!-- STATS:END -->"
CARD_HOSTS = ("streak-stats.demolab.com", "github-readme-stats.vercel.app")

CALENDAR = "https://github.com/users/{login}/contributions"
MIRROR = "https://github-contributions-api.jogruber.de/v4/{login}?y=last"
USER_AGENT = "profile-signals (+https://github.com/{login})"

DAY_TAG = re.compile(r'<td[^>]*class="ContributionCalendar-day"[^>]*>')
TOOLTIP = re.compile(
    r'<tool-tip[^>]*for="contribution-day-component-([\d-]+)"[^>]*>([^<]*)</tool-tip>'
)


def _get(url: str) -> str:
    request = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT.format(login=LOGIN), "Accept": "text/html"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", "replace")


def days_from_calendar() -> dict[date, int]:
    """GitHub's own calendar: exact per-day counts for the last year."""
    page = _get(CALENDAR.format(login=LOGIN))

    counts: dict[str, int] = {}
    for component, label in TOOLTIP.findall(page):
        hit = re.match(r"(\d+) contribution", label)
        counts[component] = int(hit.group(1)) if hit else 0

    days: dict[date, int] = {}
    for tag in DAY_TAG.findall(page):
        component = re.search(r'id="contribution-day-component-([\d-]+)"', tag)
        stamp = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        if component and stamp:
            days[date.fromisoformat(stamp.group(1))] = counts.get(component.group(1), 0)

    if not days:
        raise RuntimeError("no days found in the contribution calendar")
    return days


def days_from_mirror() -> dict[date, int]:
    body = json.loads(_get(MIRROR.format(login=LOGIN)))
    days = {
        date.fromisoformat(row["date"]): int(row["count"])
        for row in body.get("contributions", [])
    }
    if not days:
        raise RuntimeError("mirror returned no days")
    return days


def summarise(days: dict[date, int], today: date) -> dict:
    past = {d: c for d, c in days.items() if d <= today}
    total = sum(past.values())
    active = sorted(d for d, c in past.items() if c > 0)

    # current streak: today if it already has activity, otherwise yesterday,
    # so a streak is not shown broken before the day is over.
    cursor = today if past.get(today, 0) else today - timedelta(days=1)
    current_end = cursor
    current = 0
    while past.get(cursor, 0) > 0:
        current += 1
        cursor -= timedelta(days=1)

    longest = 0
    best_start = best_end = None
    run = 0
    run_start = None
    previous = None
    for day in active:
        run = run + 1 if previous and (day - previous).days == 1 else 1
        if run == 1:
            run_start = day
        if run > longest:
            longest, best_start, best_end = run, run_start, day
        previous = day

    return {
        "total": total,
        "active": len(active),
        "first": active[0] if active else None,
        "current": current,
        "current_start": current_end - timedelta(days=current - 1) if current else None,
        "current_end": current_end if current else None,
        "longest": longest,
        "longest_start": best_start,
        "longest_end": best_end,
    }


def span(start: date | None, end: date | None) -> str:
    if not start or not end:
        return ""
    if start == end:
        return f"{start:%b} {start.day}"
    if (start.year, start.month) == (end.year, end.month):
        return f"{start:%b} {start.day} – {end.day}"
    return f"{start:%b} {start.day} – {end:%b} {end.day}"


def render(stats: dict) -> str:
    streak = f"<b>{stats['current']} day{'s' if stats['current'] != 1 else ''}</b>" \
        if stats["current"] else "<b>none</b>"
    longest = f"<b>{stats['longest']} days</b>" if stats["longest"] else "<b>none</b>"
    return (
        '<p align="center"><sub>'
        f"<b>{stats['total']:,}</b> contributions in the last year "
        f"&nbsp;·&nbsp; <b>{stats['active']:,}</b> active days "
        f"&nbsp;·&nbsp; current streak {streak} ({span(stats['current_start'], stats['current_end'])})"
        f"&nbsp;·&nbsp; longest {longest} ({span(stats['longest_start'], stats['longest_end'])})"
        "</sub></p>"
    )


def version(stats: dict) -> str:
    """Identical numbers give an identical stamp, so the cards are not re-fetched
    for nothing and no commit is produced."""
    seed = f"{stats['total']}:{stats['active']}:{stats['current']}:{stats['longest']}"
    return hashlib.sha1(seed.encode()).hexdigest()[:10]


def stamp_cards(text: str, mark: str) -> str:
    """Point the card URLs at a new cache key; the images then refetch."""
    lines = []
    for line in text.split("\n"):
        if any(host in line for host in CARD_HOSTS):
            if re.search(r"([?&])v=[0-9a-f]+", line):
                line = re.sub(r"([?&])v=[0-9a-f]+", rf"\1v={mark}", line, count=1)
            else:
                line = re.sub(r'("https://[^"]+?)"', rf'\1&v={mark}"', line, count=1)
        lines.append(line)
    return "\n".join(lines)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    days: dict[date, int] = {}
    source = ""
    try:
        days = days_from_calendar()
        source = "github.com contribution calendar"
    except Exception as error:  # noqa: BLE001 - any failure falls back
        print(f"calendar unavailable ({error}); trying the mirror")
        try:
            days = days_from_mirror()
            source = "calendar mirror"
        except Exception as mirror_error:  # noqa: BLE001
            print(f"no contribution data ({mirror_error}); leaving README alone")
            return 0

    stats = summarise(days, date.today())
    body = render(stats)
    mark = version(stats)

    original = README.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in original else "\n"
    text = original.replace("\r\n", "\n")

    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    if not pattern.search(text):
        print("README.md is missing the STATS markers")
        return 1

    updated = pattern.sub(lambda _: f"{START}\n{body}\n{END}", text, count=1)
    updated = stamp_cards(updated, mark)
    if updated == text:
        print(f"contributions already current ({source})")
        return 0

    README.write_bytes(updated.replace("\n", newline).encode("utf-8"))
    print(
        f"updated from {source}: {stats['total']} contributions, "
        f"{stats['active']} active days, streak {stats['current']}, "
        f"longest {stats['longest']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
