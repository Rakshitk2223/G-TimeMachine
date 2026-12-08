"""Paint text into the GitHub contribution graph with backdated commits.

Background days get 1 contribution (light green), letter days get LETTER
(darkest green). Real activity already on a day is subtracted, so every
painted day lands on an exact total.

Shade rule (inferred from live data, not documented by GitHub): a day's level
is ceil(count / (R/4)), where R is roughly the count of a "busy" day. With
letters at 100, any day up to 25 stays light green, including future real work.

The pattern repeats every PERIOD weeks from ANCHOR, so the daily job
(--today) keeps drawing it forward: the text scrolls left like a ticker and
lines up again in the same place every year.

Usage:  python3 paint.py            # dry run: prints the grid and commit count
        python3 paint.py --write    # backfills the visible window (fresh repo only)
        python3 paint.py --today    # commits today's pixel (run daily by keep-lit.yml)
"""
import datetime as dt
import re
import shutil
import subprocess
import sys
import urllib.request

GIT = shutil.which("git") or "/usr/bin/git"
USER = "Rakshitk2223"
TEXT = "BUILD AI"
LETTER = 100          # contributions on a letter day
BACKGROUND = 1        # contributions on every other day
LEFT = 7              # first week column of the text
CURSOR_COL = 51       # typing-cursor column (covers the 1-2 Dec 2026 busy days)
PERIOD = 52           # weeks before the pattern repeats (52 weeks = one year)
ANCHOR = dt.date(2025, 12, 7)  # Sunday of week column 0 when first painted

FONT = {  # 7 rows tall: Sunday..Saturday
    "B": ["#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "],
    "U": ["#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "I": ["###", " # ", " # ", " # ", " # ", " # ", "###"],
    "L": ["#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"],
    "D": ["#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "],
    "A": [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    " ": ["  "] * 7,
}


def real_counts():
    html = urllib.request.urlopen(f"https://github.com/users/{USER}/contributions").read().decode()
    cells = re.findall(r'data-date="(\d{4}-\d\d-\d\d)" id="(contribution-day-component-[\d-]+)"', html)
    tips = dict(re.findall(r'for="(contribution-day-component-[\d-]+)"[^>]*>(\d+) contribution', html))
    dates = sorted(d for d, _ in cells)
    return dates[0], dates[-1], {d: int(tips[i]) for d, i in cells if i in tips}


def grid():
    lit, x = set(), LEFT
    for ch in TEXT:
        glyph = FONT[ch]
        for r, row in enumerate(glyph):
            lit |= {(r, x + c) for c, p in enumerate(row) if p == "#"}
        x += len(glyph[0]) + 1
    lit |= {(r, CURSOR_COL) for r in range(7)}
    return lit


def is_lit(day, lit):
    i = (day - ANCHOR).days
    return (i % 7, (i // 7) % PERIOD) in lit


def today():
    """Commit today's (UTC) pixel. Real activity is not subtracted: it is not known yet."""
    day = dt.datetime.now(dt.timezone.utc).date()
    n = LETTER if is_lit(day, grid()) else BACKGROUND
    for k in range(n):
        with open("canvas.txt", "a") as f:
            f.write(f"{day} {k + 1}\n")
        subprocess.run([GIT, "commit", "-qam", f"pixel {day} #{k + 1}"], check=True)
    print(f"{day}: {n} commit(s)")


def main():
    if "--today" in sys.argv:
        return today()
    first, last, real = real_counts()
    start, end = dt.date.fromisoformat(first), dt.date.fromisoformat(last)
    if start.weekday() != 6:
        raise SystemExit(f"window should start on a Sunday, got {first}")
    lit = grid()
    plan, day = {}, start
    while day <= end:
        i = (day - start).days
        target = LETTER if (i % 7, i // 7) in lit else BACKGROUND
        plan[day] = max(0, target - real.get(day.isoformat(), 0))
        day += dt.timedelta(days=1)
    for r in range(7):
        print("".join("█" if (r, c) in lit else "·" for c in range(53)))
    print(f"window {first}..{last}  commits to add: {sum(plan.values())}")
    if "--write" not in sys.argv:
        return

    name = subprocess.check_output([GIT, "config", "user.name"], text=True).strip()
    email = subprocess.check_output([GIT, "config", "user.email"], text=True).strip()
    ref = subprocess.check_output([GIT, "symbolic-ref", "HEAD"], text=True).strip()
    has_head = subprocess.run([GIT, "rev-parse", "-q", "--verify", "HEAD"], capture_output=True).returncode == 0
    out, mark = [], 0
    for day, n in sorted(plan.items()):
        ts = int(dt.datetime(day.year, day.month, day.day, 12, tzinfo=dt.timezone.utc).timestamp())
        for k in range(n):
            mark += 1
            msg = f"pixel {day} #{k + 1}\n".encode()
            data = f"{day} {k + 1}\n".encode()
            out.append(f"commit {ref}\nmark :{mark}\n".encode())
            out.append(f"author {name} <{email}> {ts} +0000\ncommitter {name} <{email}> {ts} +0000\n".encode())
            out.append(b"data %d\n" % len(msg) + msg)
            if mark == 1 and has_head:
                out.append(f"from {ref}^0\n".encode())
            out.append(b"M 644 inline canvas.txt\ndata %d\n" % len(data) + data + b"\n")
    subprocess.run([GIT, "fast-import", "--quiet"], input=b"".join(out), check=True)
    subprocess.run([GIT, "reset", "--hard", "-q"], check=True)
    print(f"wrote {mark} commits")


if __name__ == "__main__":
    main()
