# G-TimeMachine

Contribution-graph art: backdated commits that spell **BUILD AI ▌** across the last year of my GitHub graph.

`paint.py` reads the live graph, then adds commits so every day lands on an exact count:
letters and cursor at 100, everything else at 1. Real activity is subtracted, so busy days blend in.

A daily GitHub Action (`.github/workflows/keep-lit.yml`) runs `paint.py --today`, which keeps drawing
the pattern forward. The graph is a rolling year, so BUILD AI scrolls left one column a week like a ticker,
and lines up in the same place again every 52 weeks. It reads in full for about 14 weeks a year
(roughly November to February); the rest of the year you see it mid-scroll.

No repaint is needed. The steps below are only for starting over with a new design.

## Redraw

Rewriting history is not enough: GitHub may keep counting removed commits. Start from an empty repo instead.

1. On GitHub, delete `G-TimeMachine` and re-create it empty, with the same name.
2. In `paint.py`, set `LEFT` and `CURSOR_COL` for the new window (the dry run prints the grid).
3. From `~/Projects/personal`:

```powershell
git clone git@github.com:Rakshitk2223/G-TimeMachine.git G-TimeMachine-new
Copy-Item G-TimeMachine/paint.py, G-TimeMachine/README.md, G-TimeMachine/.gitignore G-TimeMachine-new/
Copy-Item -Recurse G-TimeMachine/.github G-TimeMachine-new/
cd G-TimeMachine-new
git config user.email "jrakshitk35@gmail.com"
git symbolic-ref HEAD refs/heads/main
python3 paint.py --write
git add .
git commit -m "Repaint contribution art"
git push -u origin main
```
