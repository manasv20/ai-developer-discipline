#!/bin/bash
# Generate AI Developer Discipline report

LOG="${HOME}/.ai-discipline/spend.log"

if [ ! -f "$LOG" ]; then
    echo "📊 AI Developer Discipline Report"
    echo ""
    echo "No spend data yet. Close an AI session to start tracking."
    exit 0
fi

echo "📊 AI Developer Discipline Report"
echo ""

SESSIONS=$(wc -l < "$LOG")
TOTAL_COST=$(awk -F'|' '{sum += $5} END {printf "%.2f", sum}' "$LOG")
TOTAL_SAVED=$(awk -F'|' '{gsub(/\$|[()]|%/, ""); sum += $8} END {printf "%.2f", sum}' "$LOG")

echo "Sessions tracked: $SESSIONS"
echo "Total spend: \$$TOTAL_COST"
echo "Total saved: \$$TOTAL_SAVED"
echo ""

# Show last 5 sessions
echo "Recent sessions:"
tail -5 "$LOG" | while read line; do
    echo "  $line"
done

