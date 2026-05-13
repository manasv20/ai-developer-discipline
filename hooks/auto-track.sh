#!/bin/bash
# Reads token counts from ~/.claude/projects/*.jsonl, computes actual dollar cost,
# estimates baseline cost from file sizes, and logs the comparison.
# Usage: bash ~/.claude/tracking/auto-track.sh [--today] [--project-dir <path>]

PROJECTS_DIR="$HOME/.claude/projects"
LOG_FILE="$HOME/.claude/tracking/auto-savings.log"
FILTER_DATE=""
PROJECT_DIR="$PWD"

while [[ $# -gt 0 ]]; do
    case "$1" in
        --today) FILTER_DATE=$(date '+%Y-%m-%d'); shift ;;
        --project-dir) [[ -n "$2" ]] || { echo "Error: --project-dir requires a path"; exit 1; }; PROJECT_DIR="$2"; shift 2 ;;
        *) shift ;;
    esac
done

command -v python3 >/dev/null 2>&1 || { echo "python3 is required but not installed"; exit 1; }

if [ ! -d "$PROJECTS_DIR" ]; then
    echo "No projects directory found at $PROJECTS_DIR"
    exit 1
fi

# Collect actual token counts from .jsonl
total_input=0
total_output=0
total_cache_read=0
session_count=0

while IFS= read -r line; do
    [ -z "$line" ] && continue
    ts=$(echo "$line" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('timestamp','')[:10])" 2>/dev/null)
    [ -n "$FILTER_DATE" ] && [ "$ts" != "$FILTER_DATE" ] && continue
    read input output cache_read <<< "$(printf '%s\n' "$line" | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    u = d.get('usage', {})
    print(u.get('input_tokens', 0), u.get('output_tokens', 0), u.get('cache_read_input_tokens', 0))
except Exception:
    print(0, 0, 0)
" 2>/dev/null)"
    total_input=$((total_input + ${input:-0}))
    total_output=$((total_output + ${output:-0}))
    total_cache_read=$((total_cache_read + ${cache_read:-0}))
    session_count=$((session_count + 1))
done < <(find "$PROJECTS_DIR" -name "*.jsonl" -exec cat {} \;)

# Compute actual dollar cost (Sonnet 4.6 pricing)
actual_cost=$(python3 -c "
cost = ($total_input * 3.0 + $total_output * 15.0 + $total_cache_read * 0.30) / 1_000_000
print(f'{cost:.4f}')
")
[[ "$actual_cost" =~ ^[0-9]+\.[0-9]+$ ]] || actual_cost="0.0000"

# Compute baseline from file sizes
baseline_tokens=$(PROJECT_DIR="$PROJECT_DIR" python3 -c "
import os, subprocess, re

project_dir = os.environ['PROJECT_DIR']
total_bytes = 0
seen = set()

try:
    result = subprocess.run(
        ['git', '-C', project_dir, 'show', '--name-only', '--pretty=', 'HEAD'],
        capture_output=True, text=True, timeout=5
    )
    changed = [os.path.join(project_dir, f.strip()) for f in result.stdout.splitlines() if f.strip()]
except Exception:
    changed = []

if not changed:
    for ext in ('*.py', '*.ts', '*.js', '*.go'):
        try:
            result = subprocess.run(
                ['find', project_dir, '-name', ext,
                 '-not', '-path', '*/.venv/*', '-not', '-path', '*/node_modules/*'],
                capture_output=True, text=True, timeout=5
            )
            changed += result.stdout.splitlines()
        except Exception:
            pass
    changed = changed[:20]

candidates = changed[:]
for fpath in changed:
    try:
        with open(fpath, 'r', errors='ignore') as f:
            for line in f:
                m = re.match(r'^(?:import|from)\s+([\w.]+)', line)
                if m:
                    mod = m.group(1).replace('.', '/')
                    for ext in ('.py', '.ts', '.js'):
                        candidate = os.path.join(project_dir, mod + ext)
                        if os.path.exists(candidate):
                            candidates.append(candidate)
    except Exception:
        pass

for fpath in candidates:
    if fpath in seen or not os.path.isfile(fpath):
        continue
    seen.add(fpath)
    try:
        total_bytes += os.path.getsize(fpath)
    except Exception:
        pass

tokens = int((total_bytes / 4) * 2.2 + 800)
print(tokens)
")

baseline_cost=$(python3 -c "
cost = (${baseline_tokens:-800} * 3.0) / 1_000_000
print(f'{cost:.4f}')
")
[[ "$baseline_cost" =~ ^[0-9]+\.[0-9]+$ ]] || baseline_cost="0.0000"

saved_cost=$(python3 -c "
actual   = float('$actual_cost')
baseline = float('$baseline_cost')
saved    = baseline - actual
pct      = (saved / baseline * 100) if baseline > 0 else 0
print(f'{saved:.4f} ({pct:.0f}%)')
")

total_tokens=$((total_input + total_output + total_cache_read))
SESSION_DATE=$(date '+%Y-%m-%d %H:%M')

echo ""
echo "==============================="
echo " Token + Cost Report"
[ -n "$FILTER_DATE" ] && echo " Date: $FILTER_DATE" || echo " All time"
echo "==============================="
printf " Input tokens:      %d\n" "$total_input"
printf " Output tokens:     %d\n" "$total_output"
printf " Cache read tokens: %d\n" "$total_cache_read"
printf " Total tokens:      %d\n" "$total_tokens"
echo ""
printf " Actual cost:       \$%s\n" "$actual_cost"
printf " baseline: (no opt) \$%s\n" "$baseline_cost"
printf " saved:             \$%s\n" "$saved_cost"
printf " Sessions sampled:  %d\n" "$session_count"
echo "==============================="

mkdir -p "$(dirname "$LOG_FILE")"
echo "$SESSION_DATE | input: $total_input | output: $total_output | cache_read: $total_cache_read | cost: \$$actual_cost | baseline: \$$baseline_cost | saved: \$$saved_cost" >> "$LOG_FILE"
echo "✅ Logged to $LOG_FILE"
