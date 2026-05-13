# Installation Guide

Set up the AI Developer Discipline framework in 5 minutes.

## Prerequisites

- Git
- Bash shell
- Python 3.7+
- One or more AI coding assistants (Claude Code, Cursor, etc.)

## Installation Steps

### Step 1: Clone the Framework

```bash
git clone https://github.com/yourusername/ai-developer-discipline.git
cd ai-developer-discipline
```

### Step 2: Run the Installer

```bash
bash scripts/install.sh
```

This creates:
```
~/.ai-discipline/
├── config.sh              # Your configuration
├── hooks/                 # Shared hooks
├── scripts/               # Helper scripts
└── spend.log              # Track spend (created on first use)
```

### Step 3: Configure Your Tools

Edit `~/.ai-discipline/config.sh`:

```bash
# Which AI tools do you use?
TOOLS="claude-code cursor"

# Pricing (update with current rates)
CLAUDE_INPUT=3.00
CLAUDE_OUTPUT=15.00
CURSOR_INPUT=0.00           # Free with subscription
CURSOR_OUTPUT=0.00

CODEX_INPUT=2.00
CODEX_OUTPUT=10.00
```

### Step 4: Initialize Your Project

In your coding project:

```bash
cd ~/my-project
bash ~/.ai-discipline/scripts/bootstrap.sh
```

This creates:
```
.claude/
├── memory/
│   ├── PROJECT.md
│   ├── MEMORY.md
│   └── agents/
├── analysis/
│   ├── GRAPH_SUMMARY.md
│   ├── flows/
│   └── ENVIRONMENT.md
└── .gitignore

.git/hooks/post-commit      # Automation hook
.ai-discipline/
└── config.json              # Project config
```

### Step 5: Test It

```bash
cd ~/my-project

# Make a small change
echo "# Test" >> README.md

# Commit (watch the hooks run)
git add README.md
git commit -m "test: verify automation"

# You should see:
# 🔄 Post-commit automation...
# 📝 Updating memory...
# 📊 Analyzing structure...
# ✅ Done
```

---

## Verification

Check everything is set up:

```bash
# 1. Framework is installed
ls -la ~/.ai-discipline/
# Should show: config.sh, hooks/, scripts/, spend.log

# 2. Project is initialized
cd ~/my-project
ls -la .claude/
# Should show: memory/, analysis/, .gitignore

# 3. Hooks are executable
ls -la .git/hooks/post-commit
# Should show: -rwxr-xr-x (executable)

# 4. Config is valid
bash ~/.ai-discipline/scripts/validate-config.sh
# Should say: ✅ Config valid
```

---

## Customization

### Change Default Pricing

Edit `~/.ai-discipline/config.sh`:

```bash
# Update rates (change these when prices change)
CLAUDE_INPUT=3.00
CLAUDE_OUTPUT=15.00

# For different models
CLAUDE_OPUS_INPUT=15.00
CLAUDE_OPUS_OUTPUT=75.00

CLAUDE_HAIKU_INPUT=0.80
CLAUDE_HAIKU_OUTPUT=4.00
```

### Change Analysis Depth

Edit `~/.ai-discipline/config.sh`:

```bash
# How detailed should analysis be?
ANALYSIS_DEPTH="medium"  # shallow, medium, deep

# How many clusters to detect?
MAX_CLUSTERS=15

# Reread multiplier for baseline
REREAD_MULTIPLIER=2.2
```

### Disable Auto-Commit

Edit `.ai-discipline/config.json` in your project:

```json
{
  "hooks": {
    "auto_commit": false
  }
}
```

Then commits don't auto-commit analysis files (you commit manually).

### Use Different Analysis Tool

Edit `~/.ai-discipline/config.sh`:

```bash
# Default is graphify
ANALYSIS_TOOL="graphify"

# Or use custom script
ANALYSIS_TOOL="~/.ai-discipline/custom-analyzer.sh"
```

---

## Per-Project Configuration

Override global config for specific projects:

```bash
cd ~/my-project

# Create project-specific config
bash ~/.ai-discipline/scripts/config-project.sh

# Answers questions:
# - Which tools do you use? [claude-code cursor]
# - Codebase language? [python/javascript/go/etc]
# - Main entry point? [src/main.py]
# - Analysis depth? [medium]
```

Creates `.ai-discipline/config.json` with overrides.

---

## Integration with Existing Projects

If you already have a project with git history:

```bash
cd ~/existing-project

# Bootstrap (won't overwrite existing files)
bash ~/.ai-discipline/scripts/bootstrap.sh

# Merge configuration
cat ~/.ai-discipline/config.sh >> .ai-discipline/config.json

# Run initial analysis
bash ~/.ai-discipline/scripts/analyze.sh

# Review and commit
git add .claude/ .ai-discipline/
git commit -m "chore: add AI discipline framework"
```

---

## Multi-Project Setup

Use the same framework across multiple projects:

```bash
# Project 1
cd ~/project1
bash ~/.ai-discipline/scripts/bootstrap.sh

# Project 2
cd ~/project2
bash ~/.ai-discipline/scripts/bootstrap.sh

# Project 3
cd ~/project3
bash ~/.ai-discipline/scripts/bootstrap.sh

# View combined spend
bash ~/.ai-discipline/scripts/report.sh
# Shows total across all projects
```

All projects append to `~/.ai-discipline/spend.log`.

---

## Troubleshooting

### Hooks Not Running

```bash
# Check hook exists
ls -la .git/hooks/post-commit

# Make it executable
chmod +x .git/hooks/post-commit

# Test manually
bash .git/hooks/post-commit
```

### Config Validation Fails

```bash
# Validate config
bash ~/.ai-discipline/scripts/validate-config.sh

# It will show specific errors:
# - Missing required fields
# - Invalid pricing
# - Unsupported tools
```

### Analysis Takes Too Long

```bash
# Reduce analysis depth
echo "ANALYSIS_DEPTH=shallow" >> ~/.ai-discipline/config.sh

# Or skip analysis for a commit
git commit --no-verify -m "message"
```

### Memory Files Not Updating

```bash
# Check git has commits
git log --oneline | head -5
# If empty, make a commit first

# Check memory directory exists
ls -la .claude/memory/

# Run update manually
bash ~/.ai-discipline/scripts/update-memory.sh
```

### Spend Not Logging

Claude Code only: Set Stop hook in `~/.claude/settings.json`:

```json
{
  "hooks": {
    "Stop": [
      {
        "type": "command",
        "command": "bash $HOME/.ai-discipline/hooks/log-spend-claude.sh"
      }
    ]
  }
}
```

For other tools, log manually:
```bash
bash ~/.ai-discipline/scripts/log-spend.sh cursor 30minutes
```

---

## Uninstall

Remove the framework:

```bash
# Remove global config
rm -rf ~/.ai-discipline

# Remove from projects
rm -rf .claude/
rm -rf .ai-discipline/
rm .git/hooks/post-commit

# Optional: keep memory files
# They're useful reference even without automation
```

---

## Next Steps

1. ✅ Install the framework
2. ✅ Configure your tools
3. ✅ Bootstrap your projects
4. Make a commit and watch it work
5. Read [DISCIPLINES.md](DISCIPLINES.md) to understand each discipline
6. Read [EXAMPLES.md](EXAMPLES.md) for real workflows

---

## Support

- Installation issues → Check [Troubleshooting](#troubleshooting) above
- How it works → Read [DISCIPLINES.md](DISCIPLINES.md)
- Real examples → Read [EXAMPLES.md](EXAMPLES.md)
- Contributing → See [CONTRIBUTING.md](CONTRIBUTING.md)

---

**You're ready! Start with your next project. 🚀**
