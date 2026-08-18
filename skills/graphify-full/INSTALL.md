# Installation & Verification

## Installation

The skill is already installed at:
```
~/.claude/skills/graphify-full/
```

Files:
- `graphify-full.py` — Main implementation
- `run.sh` — Claude Code wrapper
- `SKILL.md` — Skill documentation
- `README.md` — Full guide
- `INSTALL.md` — This file

## Quick Verification

### 1. Check files exist
```bash
ls -la ~/.claude/skills/graphify-full/
```

Expected:
```
-rw-r--r--  graphify-full.py
-rwxr-xr-x  run.sh
-rw-r--r--  SKILL.md
-rw-r--r--  README.md
-rw-r--r--  INSTALL.md
```

### 2. Verify Python syntax
```bash
python3 -m py_compile ~/.claude/skills/graphify-full/graphify-full.py
echo "✓ Syntax OK"
```

### 3. Test on a project with graphify graph

First, create or navigate to a project with graphify:
```bash
cd ~/my-project
graphify update .
```

Then run the skill:
```bash
python3 ~/.claude/skills/graphify-full/graphify-full.py
```

Or via Claude Code:
```
/graphify-full
```

### 4. Verify output files

After running, check:
```bash
ls -la .claude/GRAPH_SUMMARY.md
ls -la .claude/flows/
ls -la .claude/ENVIRONMENT.md
```

All three should exist.

## Usage in Claude Code

### Option 1: Via `/graphify-full` slash command

In Claude Code, type:
```
/graphify-full
```

This will:
1. Load graphify-out/graph.json
2. Analyze structure
3. Generate GRAPH_SUMMARY.md, flows/, ENVIRONMENT.md
4. Update memory files if git changes detected
5. Print summary to console

### Option 2: Via Python directly

```bash
python3 ~/.claude/skills/graphify-full/graphify-full.py
```

Or with a specific repo:
```bash
python3 ~/.claude/skills/graphify-full/graphify-full.py /path/to/repo
```

### Option 3: Via git hook (optional)

Add to `.git/hooks/post-commit`:
```bash
#!/bin/bash
python3 ~/.claude/skills/graphify-full/graphify-full.py . >/dev/null 2>&1 &
```

Then make it executable:
```bash
chmod +x .git/hooks/post-commit
```

### Option 4: Auto-run on Claude Code session start (optional)

Add to `.claude/settings.json`:
```json
{
  "hooks": {
    "SessionStart": [{
      "hooks": [{
        "type": "command",
        "command": "python3 ~/.claude/skills/graphify-full/graphify-full.py . 2>/dev/null || true"
      }]
    }]
  }
}
```

## Testing the Implementation

### Test project: workshop-demo

If you have a workshop-demo project:
```bash
cd ~/workshop-demo
python3 ~/.claude/skills/graphify-full/graphify-full.py
```

Expected output:
```
🔍 Loading graph...
  ✓ N nodes loaded
  ✓ M edges loaded

📈 Identifying god nodes...
  ...

✅ Analysis complete
  📊 God nodes: X CRITICAL, Y IMPORTANT
  🔗 Clusters: Z
  ⚡ Patterns: P total
  📝 Generated: GRAPH_SUMMARY.md + Z flows + ENVIRONMENT.md
```

### Verify output

```bash
# Check summary was generated
cat .claude/GRAPH_SUMMARY.md | head -20

# Check flows were generated
ls .claude/flows/*.md

# Check environment doc
cat .claude/ENVIRONMENT.md | head -20

# Check memory was updated
ls .claude/memory/agents/*.md
```

## Troubleshooting

### "Graph not found" error
**Cause:** graphify-out/graph.json doesn't exist
**Fix:** Run `graphify update .` first

```bash
graphify update .
python3 ~/.claude/skills/graphify-full/graphify-full.py
```

### Python version error
**Cause:** Python < 3.7
**Fix:** Use python3.7 or higher

```bash
python3 --version
# If < 3.7, install Python 3.7+
```

### Permission denied on run.sh
**Cause:** Script not executable
**Fix:** Make it executable

```bash
chmod +x ~/.claude/skills/graphify-full/run.sh
```

### No memory files updated
**Cause:** Git repo has no commits or no changes
**Fix:** Make a commit and try again

```bash
git add .
git commit -m "test"
python3 ~/.claude/skills/graphify-full/graphify-full.py
```

### Skill not found in Claude Code
**Cause:** Skill not discovered
**Fix:** Make sure files are in right location

```bash
ls ~/.claude/skills/graphify-full/SKILL.md
# Should exist
```

If it still doesn't show up:
1. Restart Claude Code
2. Or run manually: `python3 ~/.claude/skills/graphify-full/graphify-full.py`

## What Gets Generated

After running on a project with graphify:

### .claude/GRAPH_SUMMARY.md
- Overview of all god nodes (CRITICAL, IMPORTANT, TRIVIAL)
- Cluster summary with key functions
- Dynamic patterns detected
- Recommendations for code maintenance

### .claude/flows/[cluster]-flow.md (one per cluster)
- Entry points for the cluster
- Execution sequence diagram
- Blast radius (which god nodes are in this cluster)
- External dependencies
- Failure modes (stub, needs manual review)

### .claude/ENVIRONMENT.md
- Dispatchers (runtime dispatch functions)
- Middleware chains
- Conditional imports
- Known gaps in static analysis
- Recommendations for code review

### .claude/memory/agents/[file].md (updated)
- Auto-detected changes from last commit
- Nodes that changed (functions, classes)
- Callers and callees
- Marked as "SHALLOW — requires review"

## Next Steps

1. ✅ Installation complete
2. Run `/graphify-full` on your project
3. Review `.claude/GRAPH_SUMMARY.md` to understand structure
4. Read `.claude/flows/` to understand execution paths
5. Check `.claude/ENVIRONMENT.md` for dynamic patterns
6. Use findings to inform code review, refactoring, feature planning

## See Also

- `SKILL.md` — Full skill documentation (what Claude Code shows)
- `README.md` — Extended guide with examples
- `/graphify` — Run graphify analysis
- `.claude/GRAPH_SUMMARY.md` — Generated output
- `.claude/flows/` — Generated per-cluster flows
- `.claude/ENVIRONMENT.md` — Generated patterns doc

---

Questions? Check troubleshooting above or see README.md for more details.
