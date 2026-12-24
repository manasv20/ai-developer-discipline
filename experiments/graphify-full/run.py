"""Claude Haiku on Flask questions, with and without graphify-full's GRAPH_SUMMARY.md.

usage: run.py <clean_flask_dir> <flask_dir_with_summary> [trials]
"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = "claude-haiku-4-5-20251001"
DIRS = {"naive": Path(sys.argv[1]), "summary": Path(sys.argv[2])}
TRIALS = int(sys.argv[3]) if len(sys.argv) > 3 else 5
# Use the CLI's own login, not the parent session's settings or a local-model redirect.
ENV = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC"))}
RAW = HERE / "raw"


def trial(arm, q, n):
    cmd = [shutil.which("claude"), "-p", q["question"], "--output-format", "json", "--model", MODEL,
           "--setting-sources", "project", "--strict-mcp-config", "--tools", "Read,Grep,Glob"]
    if arm == "summary":
        summary = (DIRS[arm] / ".claude/GRAPH_SUMMARY.md").read_text()
        cmd += ["--append-system-prompt", "Codebase map generated from this repository:\n" + summary]
    p = subprocess.run(cmd, cwd=DIRS[arm], env=ENV, capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL)
    try:
        d = json.loads(p.stdout)
    except ValueError:
        d = {"is_error": True, "result": (p.stdout + p.stderr)[-500:]}
    (RAW / f"{arm}-{q['id']}-{n}.json").write_text(json.dumps(d, indent=1))
    u = d.get("usage", {})
    tokens = sum(u.get(k, 0) for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    answer = str(d.get("result", ""))
    found = [k for k in q["key"] if re.search(rf"(?<!\w){k}(?!\w)", answer)]
    return {"arm": arm, "q": q["id"], "n": n, "error": bool(d.get("is_error")) or not tokens,
            "cost": d.get("total_cost_usd"), "tokens": tokens, "turns": d.get("num_turns"),
            "seconds": (d.get("duration_ms") or 0) / 1000, "score": len(found) / len(q["key"])}


def main():
    RAW.mkdir(exist_ok=True)
    questions = json.loads((HERE / "questions.json").read_text())
    with open(HERE / "results.jsonl", "w") as log:
        for n in range(1, TRIALS + 1):
            for q in questions:
                for arm in (["naive", "summary"] if n % 2 else ["summary", "naive"]):
                    r = trial(arm, q, n)
                    log.write(json.dumps(r) + "\n")
                    log.flush()
                    print(r, flush=True)
                    if r["error"] and n == 1 and q is questions[0]:
                        sys.exit("first trial errored; stopping before spending more")


if __name__ == "__main__":
    main()
