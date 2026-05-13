# The Four Disciplines

A complete framework for disciplined AI-assisted development.

---

## 1️⃣ Memory Discipline

**Keep persistent knowledge about your codebase.**

### What It Does

Maintains auto-updated documentation about:
- What you're building (goals, constraints, success criteria)
- How it's organized (modules, components, patterns)
- What changed (git-detected updates)
- What you've learned (decisions, trade-offs)

### The Files

```
.claude/memory/
├── PROJECT.md          # Project overview
├── MEMORY.md           # Index of modules & status
└── agents/
    ├── auth.md         # Auth module analysis (auto-updated)
    ├── api.md          # API layer analysis (auto-updated)
    └── db.md           # Database analysis (auto-updated)
```

### How It Works

**On each commit:**
1. Detect which files changed
2. Extract function/class signatures
3. Find callers and callees
4. Update relevant memory files
5. Mark as "needs review" (human review needed)

**Result:** Memory files stay current without manual work.

### Example

```markdown
# Auth Module

## Functions
- `authenticate(credentials)` — 15 callers
- `validate_token(token)` — 8 callers
- `refresh_token()` — New! (added this commit)

## Recent Changes
- Added refresh_token (handles expired tokens)
- Modified validate_token (now checks revocation list)
- Blast radius: 23 nodes depend on auth module

## Status
SHALLOW — requires review
```

### Benefits

- ✅ AI has context without re-explaining
- ✅ New developers onboard faster
- ✅ Architectural decisions documented
- ✅ Changes tracked automatically
- ✅ Works across all AI tools

### For Different Tools

| Tool | How It Works |
|---|---|
| Claude Code | Load memory from `.claude/memory/` at session start |
| Cursor | Same (any editor can read Markdown) |
| Codex/ChatGPT | Include memory in system prompt |
| Copilot | Read memory from context (manually) |

---

## 2️⃣ Analysis Discipline

**Understand your codebase structure automatically.**

### What It Does

Generates documentation about:
- High-impact functions (god nodes, CRITICAL/IMPORTANT)
- Logical clusters (modules, related code)
- Execution flows (call sequences, paths)
- Dynamic patterns (dispatchers, middleware, etc.)

### The Files

```
.claude/analysis/
├── GRAPH_SUMMARY.md    # God nodes, clusters, patterns
├── flows/
│   ├── auth-flow.md    # Auth cluster execution
│   ├── api-flow.md     # API cluster execution
│   └── db-flow.md      # Database cluster execution
└── ENVIRONMENT.md      # Runtime behavior, gaps
```

### How It Works

**On each commit:**
1. Run graphify (code graph analysis)
2. Identify god nodes (high degree + betweenness)
3. Detect clusters (tightly connected groups)
4. Trace execution paths (call sequences)
5. Generate documentation (flows, summaries)

**Result:** Always-fresh codebase analysis.

### Example

```markdown
# Graph Summary
Stats: 235 nodes, 265 edges, 13 clusters

## God Nodes (CRITICAL)
| Function | Degree | Called by | Impact |
| authenticate | 15 | 15 | System-wide auth |
| handle_request | 12 | 12 | All API calls |

## Clusters
| Cluster | Nodes | Key Functions |
| auth | 12 | authenticate, validate |
| api | 18 | handle_request, route |
```

### Benefits

- ✅ See blast radius of changes
- ✅ Understand dependencies
- ✅ Find high-impact functions
- ✅ Detect execution paths
- ✅ Identify patterns & gaps

### For Different Tools

All tools benefit from analysis files because they're just Markdown:
- Claude Code reads flows/ and GRAPH_SUMMARY.md
- Cursor shows them in editor
- ChatGPT/Codex can be given the files
- Copilot can read from context

---

## 3️⃣ Cost Discipline

**Know what you're spending and measure savings.**

### What It Does

Tracks:
- Actual spend (tokens × pricing)
- Baseline spend (estimated, unoptimized)
- Savings (actual vs. baseline, percentage)
- Tool usage (which tool was used)
- Optimization effectiveness (caching, compression, etc.)

### The Files

```
~/.ai-discipline/
├── auto-track.sh       # Logs spend after session
├── savings-report.sh   # Shows cumulative savings
├── config.sh           # Pricing for each tool
└── spend.log           # Raw data
```

### How It Works

**After each session closes:**
1. Extract token counts from session log
2. Get project files (for baseline)
3. Calculate: tokens × pricing = dollars
4. Estimate baseline (file sizes × 2.2 + overhead)
5. Log: cost | baseline | savings | %
6. Show report (bar chart)

**Result:** Know exactly what you're spending and saving.

### Example

```
2026-05-10 14:32 | tool: claude-code | tokens: 12400 in, 3100 out | cost: $0.084 | baseline: $0.310 | saved: $0.226 (73%)
2026-05-10 15:45 | tool: cursor | tokens: 8900 in, 2100 out | cost: $0.000 | baseline: $0.210 | saved: $0.210 (100%)

📊 Report
Total spent: $0.084
Total saved: $0.436 (84%)
Average savings: 84%
```

### Benefits

- ✅ Know what you're spending
- ✅ Measure optimization ROI
- ✅ Compare tools (Cursor vs. Claude Code vs. Codex)
- ✅ Compare models (Opus vs. Sonnet vs. Haiku)
- ✅ Justify expensive tools
- ✅ Track team spend

### For Different Tools

**Claude Code:** Auto-logs via Stop hook

**Cursor:** Manually log after session
```bash
bash ~/.ai-discipline/scripts/log-spend.sh cursor 45 minutes
```

**ChatGPT/Codex:** Estimate from conversation length
```bash
bash ~/.ai-discipline/scripts/log-spend.sh codex 30 minutes
```

---

## 4️⃣ Automation Discipline

**Keep everything fresh without manual work.**

### What It Does

Git hooks automatically:
- Update memory files (detect changes)
- Analyze structure (run graphify)
- Generate documentation (flows, summaries)
- Track spend (session after closing)
- Commit results (everything stays fresh)

### The Files

```
.git/hooks/post-commit     # Runs after every commit
~/.ai-discipline/hooks/    # Shared hooks for all projects
```

### How It Works

**On each commit:**
```bash
$ git commit -m "feat: add auth"

Hook runs:
  1. Detect changed files
  2. Update memory/agents/*.md
  3. Run graphify update .
  4. Generate flows/ and GRAPH_SUMMARY.md
  5. Log spend (if session data available)
  6. Auto-commit results
  7. Show summary

✅ Automation complete
```

**Result:** Everything stays current. Zero manual work.

### Example Hook Output

```
🔄 Post-commit automation...

📝 Updating memory files...
  ✓ Memory files updated (3 changes detected)

📊 Analyzing structure...
  ✓ Graph updated (235 nodes, 13 clusters)

🔗 Generating documentation...
  ✓ flows/auth-flow.md
  ✓ flows/api-flow.md
  ✓ GRAPH_SUMMARY.md

💰 Tracking spend (if available)...
  ✓ Spend logged

💾 Auto-committing...
  ✓ All changes committed

✅ Automation complete
```

### Benefits

- ✅ Everything stays current
- ✅ Zero manual overhead
- ✅ Consistent, reproducible
- ✅ Works with CI/CD
- ✅ Team-friendly

---

## How They Work Together

```
You write code
    ↓
git commit -m "message"
    ↓
Hook runs automatically:
  • Memory discipline → Auto-update memory files
  • Analysis discipline → Analyze code structure
  • Cost discipline → Track session spend
  • Automation discipline → Commit everything
    ↓
Everything is fresh
    ↓
You open AI tool (Claude Code, Cursor, etc.)
    ↓
AI has full context:
  • Memory files (what you're building)
  • Analysis (structure, patterns)
  • Spend tracking (knows what you're paying)
    ↓
AI is more effective:
  • Fewer questions needed
  • Better decisions
  • Faster iteration
  • Measurable savings
```

---

## The Virtuous Cycle

1. **Week 1:** Set up discipline framework
2. **Week 2:** Memory files accumulate, analysis gets better
3. **Week 3:** Start seeing patterns, optimization opportunities
4. **Week 4:** Measure savings, prove ROI
5. **Ongoing:** AI tools get more effective, spend stays controlled

---

## Customization

### Add a New Tool

Edit `~/.ai-discipline/config.sh`:
```bash
# Add pricing
MYNEWTOOL_INPUT=2.50
MYNEWTOOL_OUTPUT=12.00

# Add to supported tools
SUPPORTED_TOOLS="claude-code cursor codex mynewtool"
```

### Modify Memory Files

Edit templates in `~/.ai-discipline/templates/`:
```bash
# Change what gets tracked
vim ~/.ai-discipline/templates/memory-agent.md
```

### Change Analysis Depth

Edit `~/.ai-discipline/config.sh`:
```bash
ANALYSIS_DEPTH="shallow"    # Quick analysis
ANALYSIS_DEPTH="medium"     # Standard (default)
ANALYSIS_DEPTH="deep"       # Comprehensive
```

### Skip Automation for a Commit

```bash
git commit --no-verify -m "WIP: work in progress"
# Skips hooks, still commits normally
```

---

## Next Steps

1. Read [INSTALL.md](INSTALL.md) — Set up the framework
2. Read [EXAMPLES.md](EXAMPLES.md) — See it in action
3. Run bootstrap script in your project
4. Make a commit and watch automation work
5. Review generated files in `.claude/`

---

**The four disciplines together create a complete system for disciplined, measured, automated AI-assisted development.** 🚀
