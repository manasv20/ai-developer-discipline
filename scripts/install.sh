#!/bin/bash
set -e

echo "🚀 Installing AI Developer Discipline Framework..."
echo ""

# Create directory structure
mkdir -p ~/.ai-discipline/{hooks,scripts,templates}

echo "✅ Created ~/.ai-discipline/"

# Copy spend tracking tools
cp hooks/auto-track.sh ~/.ai-discipline/hooks/
cp hooks/savings-report.sh ~/.ai-discipline/hooks/
chmod +x ~/.ai-discipline/hooks/*.sh

echo "✅ Installed spend tracking"

# Create base config
if [ ! -f ~/.ai-discipline/config.sh ]; then
  cat > ~/.ai-discipline/config.sh << 'CONFIG'
# AI Developer Discipline Configuration

# Tools you use
TOOLS="claude-code cursor codex"

# Claude Sonnet 4.6 pricing
CLAUDE_INPUT=3.00      # $/MTok
CLAUDE_OUTPUT=15.00    # $/MTok

# Cursor (usually free)
CURSOR_INPUT=0.00
CURSOR_OUTPUT=0.00

# Codex/Copilot
CODEX_INPUT=2.00
CODEX_OUTPUT=10.00

# Analysis settings
ANALYSIS_TOOL="graphify"
ANALYSIS_DEPTH="medium"
MAX_CLUSTERS=15

# Spend tracking
REREAD_MULTIPLIER=2.2
SESSION_OVERHEAD=800

CONFIG
  echo "✅ Created ~/.ai-discipline/config.sh"
else
  echo "⏭️  ~/.ai-discipline/config.sh already exists"
fi

echo ""
echo "✅ Installation complete!"
echo ""
echo "Next steps:"
echo "  1. Configure: vim ~/.ai-discipline/config.sh"
echo "  2. Bootstrap project: cd my-project && bash ~/.ai-discipline/scripts/bootstrap.sh"
echo "  3. Make a commit and watch the hooks run"
echo ""

