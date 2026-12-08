# G-TimeMachine

Contribution-graph art: backdated commits that spell **BUILD AI ▌** across the last year of my GitHub graph.

`paint.py` reads the live graph, then adds commits so every day lands on an exact count:
letters and cursor at 100, everything else at 1. Real activity is subtracted, so busy days blend in.

A daily GitHub Action (`.github/workflows/keep-lit.yml`) adds one commit, so new weeks on the right stay light green.

The graph is a rolling 365-day window, so the letters drift left one column a week;
"B" starts clipping around the end of January 2027.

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
