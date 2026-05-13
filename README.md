# AI Developer Discipline — Universal Framework

**A disciplined approach to AI-assisted development that works with any tool: Claude Code, Cursor, Codex, ChatGPT, Copilot, or anything else.**

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Tools](https://img.shields.io/badge/works%20with-Claude%20Code%2C%20Cursor%2C%20Codex%2C%20ChatGPT%2C%20Copilot-blue.svg)](#)

---

## 🎯 The Problem

You use AI coding assistants but:
- ❌ Don't know what you've learned about your codebase
- ❌ Can't see how your code is structured
- ❌ Don't track what you're spending
- ❌ Repeat analysis and explanation every session
- ❌ Have no measure of optimization effectiveness

**Result:** Inefficient, expensive, unmeasurable AI-assisted development.

---

## ✅ The Solution

**Four disciplines that work together:**

| Discipline | Purpose | Tools |
|---|---|---|
| **Memory** | Persistent context across sessions | Memory files, git hooks |
| **Analysis** | Understand your codebase structure | Graphify, code graphs |
| **Discipline** | Know your spend & measure savings | Cost tracking, reporting |
| **Automation** | Keep everything fresh without manual work | Git hooks, CI/CD |

**Together:** Disciplined, measurable, cost-effective AI development.

---

## 📊 What You Get

### 1. Memory System

**Problem:** Each session, you re-explain your codebase to the AI.

**Solution:** Persistent memory files auto-updated from your code.

```
.claude/
├── memory/
│   ├── PROJECT.md          # What you're building
│   ├── MEMORY.md           # Index of building blocks
│   └── agents/
│       ├── auth.md         # Auto-updated: auth module
│       ├── api.md          # Auto-updated: API layer
│       └── db.md           # Auto-updated: database
└── scripts/
    └── update-memory.sh    # Detect changes, update files
```

**On each commit:** Memory files auto-update with changes.

**Result:** AI always has fresh, relevant context. No re-explaining.

### 2. Codebase Analysis

**Problem:** You don't understand your own code structure.

**Solution:** Automatic analysis generates documentation.

```
.claude/
├── GRAPH_SUMMARY.md        # God nodes, clusters, patterns
├── flows/
│   ├── auth-flow.md        # Execution flow: auth
│   ├── api-flow.md         # Execution flow: API
│   └── db-flow.md          # Execution flow: database
└── ENVIRONMENT.md          # Runtime patterns, gaps
```

**On each commit:** Graphify analyzes, generates flows, identifies patterns.

**Result:** Understand blast radius, dependencies, execution paths.

### 3. Cost Discipline

**Problem:** You don't know what you're spending or saving.

**Solution:** Auto-track spend, compare to baseline, measure savings.

```
~/.ai-discipline/
├── auto-track.sh           # Log spend after each session
├── savings-report.sh       # Show cumulative savings
└── auto-spend.log          # Raw data
```

**After each session:** Spend logged automatically.

```
📊 Token Savings Report
Cumulative: $2,847.32 (73% reduction)
[████████████████████░░░░░░░░░░░░░░░░░░] $2,847.32
```

**Result:** Know exactly what you're saving. Measure ROI of techniques.

### 4. Automation

**Problem:** Manual work to keep everything fresh.

**Solution:** Git hooks handle it automatically.

```bash
$ git commit -m "feat: add feature"

Hook runs automatically:
  📊 Update memory files
  🔍 Analyze structure
  💾 Generate documentation
  📝 Log spend
  ✅ Auto-commit everything

$ git push
# Everything is fresh
```

**Result:** Zero manual work. Everything stays current.

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/yourusername/ai-developer-discipline.git
cd ai-developer-discipline

# Run setup script
bash scripts/install.sh
```

### 2. One-Time Config

Edit `~/.ai-discipline/config.sh`:
```bash
# Which AI tools do you use?
TOOLS="claude-code cursor codex"

# Codebase analysis tool
ANALYZER="graphify"  # or custom script

# Token pricing (adjust for your tools)
CLAUDE_INPUT=3.00
CLAUDE_OUTPUT=15.00
CURSOR_INPUT=0.00    # free with subscription
CODEX_INPUT=2.00
CODEX_OUTPUT=10.00
```

### 3. Initialize Your Project

```bash
cd your-project
bash ~/.ai-discipline/scripts/bootstrap.sh
```

This creates:
```
your-project/
├── .claude/
│   ├── memory/
│   ├── flows/
│   └── analysis/
├── .git/hooks/post-commit
└── .ai-discipline/
    └── config.json
```

### 4. Start Using

Just code normally. Everything is automated.

---

## 📖 The Four Disciplines

### Discipline 1: Memory

Keep persistent knowledge about your codebase.

**Files auto-updated on each commit:**
- `PROJECT.md` — What you're building, success criteria
- `MEMORY.md` — Index of modules, status
- `agents/[file].md` — Per-file analysis

**Benefits:**
- ✅ AI has context without re-explaining
- ✅ New developers onboard faster
- ✅ You remember your own decisions
- ✅ Changes tracked over time

See: [MEMORY.md](MEMORY.md)

### Discipline 2: Analysis

Understand your codebase structure automatically.

**Generated on each commit:**
- `GRAPH_SUMMARY.md` — God nodes, clusters, patterns
- `flows/[component]-flow.md` — Execution sequences
- `ENVIRONMENT.md` — Runtime behavior

**Benefits:**
- ✅ See blast radius of changes
- ✅ Understand call sequences
- ✅ Find high-impact functions
- ✅ Detect hidden dependencies

See: [ANALYSIS.md](ANALYSIS.md)

### Discipline 3: Cost Discipline

Track spend and measure savings.

**Logged on each AI session:**
- Actual spend (tokens × pricing)
- Baseline spend (estimated, unoptimized)
- Savings (actual vs. baseline)
- ROI of techniques

**Benefits:**
- ✅ Know what you're spending
- ✅ Measure optimization ROI
- ✅ Compare tools & models
- ✅ Justify expensive models

See: [COST.md](COST.md)

### Discipline 4: Automation

Keep everything fresh without manual work.

**Git hook handles:**
- Update memory files (detect changes)
- Analyze structure (run graphify)
- Generate documentation (flows, summaries)
- Track spend (log session costs)
- Auto-commit results (no manual work)

**Benefits:**
- ✅ Everything stays current
- ✅ Zero manual overhead
- ✅ Consistent, reproducible
- ✅ Works with any CI/CD

See: [AUTOMATION.md](AUTOMATION.md)

---

## 🛠️ Tool Support

**Works with:**
- ✅ Claude Code
- ✅ Cursor
- ✅ Codex / GitHub Copilot
- ✅ ChatGPT (with manual logging)
- ✅ Amazon CodeWhisperer
- ✅ Any tool with API access

**Not tool-specific because:**
- Memory files are portable (Markdown)
- Analysis uses graphify (language-agnostic)
- Cost tracking works with any pricing
- Automation uses git hooks (universal)

---

## 📊 Example: Before & After

### Before Discipline

```
Week 1: Hacking with Cursor
- No memory of decisions
- Don't understand structure
- Spending $50, don't know why
- Repeating analysis every session
- Can't measure improvements
```

### After Discipline

```
Week 1: Disciplined approach
- Memory auto-updated (commit → files update)
- Structure documented (GRAPH_SUMMARY.md)
- Spending tracked ($50 → $12 with optimization)
- Context available (AI reads memory files)
- ROI measured (73% savings with techniques)
```

---

## 🎓 Learn

| Topic | File |
|---|---|
| **Memory System** | [MEMORY.md](MEMORY.md) — How to use, what to track |
| **Analysis** | [ANALYSIS.md](ANALYSIS.md) — Understanding your code |
| **Cost Tracking** | [COST.md](COST.md) — Spend, savings, ROI |
| **Automation** | [AUTOMATION.md](AUTOMATION.md) — How git hooks work |
| **Installation** | [INSTALL.md](INSTALL.md) — Step-by-step setup |
| **Examples** | [EXAMPLES.md](EXAMPLES.md) — Real workflows |

---

## 🚀 Getting Started

**3 minutes:**
```bash
bash scripts/install.sh
```

**First commit:**
```bash
cd your-project
bash ~/.ai-discipline/scripts/bootstrap.sh
git add .
git commit -m "Initial commit"
# Watch hooks run, auto-generate files
```

**First report:**
```bash
bash ~/.ai-discipline/scripts/report.sh
```

You'll see:
- ✅ Memory files created
- ✅ Code structure analyzed
- ✅ Spend tracked
- ✅ Everything automated

---

## 💡 Why This Matters

### For Individuals
- Know what you're spending
- Measure optimization effectiveness
- Understand your own code
- Work faster with better context

### For Teams
- Onboard faster (memory files!)
- Track collective spend
- Understand shared codebase
- Measure ROI across projects

### For Organizations
- Cost control for AI tools
- Knowledge preservation
- Architecture visibility
- Discipline & consistency

---

## 📚 Real-World Example

```bash
# You're using Cursor for a project
# Spending $50/week, don't know where it's going

# Install discipline framework
bash scripts/install.sh

# One week later:
bash ~/.ai-discipline/scripts/report.sh

📊 Weekly Report
Tools used: Cursor (3h), Claude Code (2h), ChatGPT (1h)
Total spend: $50.00
Baseline (unoptimized): $68.00
Savings: $18.00 (26%)

Memory files: Updated 12 times
Code analysis: 7 clusters detected, 3 god nodes found
Commits: 24 (auto-commit hooks: 24)

Biggest savings from: Prompt caching (13%), Memory reuse (10%), Tool switching (3%)
```

---

## 🤝 Contributing

This framework is designed to be extended:

1. Add support for new tools (update pricing)
2. Improve analysis (custom graphify rules)
3. Enhance memory system (auto-tagging)
4. Better reporting (dashboards)
5. Integration with other systems

See: [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 📄 License

MIT — Use freely, modify, share, commercialize.

---

## 🙋 Questions?

- **How do I get started?** → [INSTALL.md](INSTALL.md)
- **How does memory work?** → [MEMORY.md](MEMORY.md)
- **How do I track spend?** → [COST.md](COST.md)
- **Examples?** → [EXAMPLES.md](EXAMPLES.md)
- **Tool X not supported?** → [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 👤 Author

[Manas Verma](https://github.com/manasverma) — Built from years of disciplined AI development

---

**The future of AI-assisted development is disciplined, measured, and automated. Start here.** 🚀
