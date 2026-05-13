#!/bin/bash
# Reads ~/.claude/tracking/auto-savings.log and prints a bar chart of dollar savings.

LOG_FILE="$HOME/.claude/tracking/auto-savings.log"

if [ ! -f "$LOG_FILE" ]; then
    echo "No sessions logged yet. Run auto-track.sh first."
    exit 0
fi

echo ""
echo "==============================="
echo " Dollar Savings — Session History"
echo "==============================="

tail -10 "$LOG_FILE" | while IFS='|' read DATE INPUT OUTPUT CACHE COST BASELINE SAVED; do
    DATE_SHORT=$(echo "$DATE" | xargs | cut -c1-16)
    SAVED_NUM=$(echo "$SAVED" | grep -oE '[0-9]+\.[0-9]+' | head -1)
    SAVED_NUM=${SAVED_NUM:-0}
    PCT=$(echo "$SAVED" | grep -oE '[0-9]+%' | head -1)
    PCT=${PCT:-0%}
    BAR_LENGTH=$(SAVED_NUM="$SAVED_NUM" python3 -c "
import os
n = os.environ.get('SAVED_NUM', '0') or '0'
print(min(40, int(float(n) * 100)))
" 2>/dev/null || echo 0)
    BAR=$(printf '%*s' "$BAR_LENGTH" | tr ' ' '█')
    printf "%-16s | %s \$%s saved (%s)\n" "$DATE_SHORT" "$BAR" "$SAVED_NUM" "$PCT"
done

echo ""

if command -v python3 >/dev/null 2>&1; then
    python3 - "$LOG_FILE" << 'PY'
import sys, re

log_path = sys.argv[1]
total_saved = 0.0
sessions = 0
try:
    with open(log_path) as f:
        for line in f:
            m = re.search(r'saved: \$([0-9.]+)', line)
            if m:
                total_saved += float(m.group(1))
                sessions += 1
except Exception:
    pass
print(f"Sessions tracked: {sessions}")
print(f"Total saved:      ${total_saved:.4f}")
PY
else
    echo "python3 not found — totals unavailable"
fi

echo "==============================="
