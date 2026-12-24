# Does GRAPH_SUMMARY.md reduce token use?

Flask at 49943b5, claude-haiku-4-5-20251001, tools Read/Grep/Glob, user settings excluded.
3 questions x 5 trials x 2 arms = 30 runs, 0 errors (2026-12-23). Run: `run.py`; data: `results.jsonl`, `raw/`.

| Mean per question | Without | With summary |
|---|---|---|
| Cost | $0.0686 | $0.0431 (-37%) |
| Total tokens | 187,595 | 98,772 (-47%) |
| Seconds | 27.6 | 19.7 (-29%) |
| Expected function names found | 97.5% | 100% |

Summary was cheaper in 14 of 15 paired runs. On the CLI question total tokens rose 15% while cost fell 27%.

Limits: one repository, one model, 3 questions. The score checks that names appear, not their order or
the accuracy of the explanation. The summary was passed with `--append-system-prompt`.

Script speed on the same graph (2,341 nodes): previous version killed at 480 s; this version 0.05 s.
