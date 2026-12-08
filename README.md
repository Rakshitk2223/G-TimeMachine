# G-TimeMachine

Contribution-graph art: backdated commits that spell **BUILD AI ▌** across the last year of my GitHub graph.

`paint.py` reads the live graph, then adds commits so every day lands on an exact count:
letters and cursor at 100, everything else at 1. Real activity is subtracted, so busy days blend in.

The graph is a rolling 365-day window, so the art drifts left one column a week.
To redraw it: delete this repo on GitHub, re-create it empty, then `git checkout --orphan main && python3 paint.py --write && git push -f`.
(Rewriting history with a force-push is not enough: GitHub may keep counting removed commits.)
