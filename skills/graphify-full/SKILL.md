# Graphify Full — Automated Graph Structure Analysis

**Trigger:** `/graphify-full` or `bash ~/.claude/skills/graphify-full/graphify-full.py <repo_path>`

## What it does

Reads graphify-out/graph.json and automatically analyzes your codebase:

1. **God node detection** — Identifies high-impact functions/classes (CRITICAL/IMPORTANT/TRIVIAL)
2. **Cluster detection** — Groups related code by file and connectivity
3. **Execution path tracing** — Maps call sequences from entry points
4. **Dynamic pattern detection** — Finds dispatchers, middleware chains, conditional imports
5. **Generates three markdown files:**
   - `.claude/GRAPH_SUMMARY.md` — God nodes, blast radius, clusters
   - `.claude/flows/[cluster]-flow.md` — Execution sequences per cluster (one file per cluster)
   - `.claude/ENVIRONMENT.md` — Runtime patterns and gaps in static analysis
6. **Updates memory files** — Detects git changes and updates `.claude/memory/agents/[file].md`

## When to use

- **After running `graphify update .`** — Analyze the graph to understand structure
- **On brainstorming** — Before designing a feature, understand what you're building on
- **After a major refactor** — See what changed and what depends on it
- **Debugging blast radius** — "If I change X, what breaks?"
- **Onboarding** — Understand the system structure without reading all code

## Output

**Console:**
```
🔍 Loading graph...
  ✓ 247 nodes loaded
  ✓ 512 edges loaded

📈 Identifying god nodes...
  CRITICAL: 5 nodes
  IMPORTANT: 8 nodes

🔗 Detecting clusters...
  ✓ 6 clusters detected

⚡ Tracing execution paths...
  ✓ 47 execution paths traced

🔎 Detecting dynamic patterns...
  ✓ 9 patterns found

📝 Generating files...
  ✓ GRAPH_SUMMARY.md
  ✓ flows/auth-flow.md
  ✓ flows/api-flow.md
  ...

🔄 Updating memory files...
  ✓ Updated 2 memory files

✅ Analysis complete
  📊 God nodes: 5 CRITICAL, 8 IMPORTANT
  🔗 Clusters: 6
  ⚡ Patterns: 9 total
  📝 Generated: GRAPH_SUMMARY.md + 6 flows + ENVIRONMENT.md
```

**Files generated:**
- `.claude/GRAPH_SUMMARY.md` — Overview of all god nodes and clusters
- `.claude/flows/auth-flow.md` — Execution flow for auth cluster (example)
- `.claude/flows/api-flow.md` — Execution flow for api cluster (example)
- `.claude/ENVIRONMENT.md` — Dynamic patterns and runtime behavior
- `.claude/memory/agents/*.md` — Updated with auto-detected changes

## Algorithm

### God Node Classification
- **CRITICAL**: degree > 10 AND betweenness > 0.3 (system-wide impact)
- **IMPORTANT**: degree > 5 AND betweenness > 0.1 (cluster-wide impact)
- **TRIVIAL**: everything else (local impact only)

### Cluster Detection
1. Group nodes by shared file
2. Merge small groups (< 2 nodes) into "utils"
3. Result: logical modules (auth, api, db, cache, etc.)

### Execution Path Tracing
1. Find entry points (in-degree ≤ 1)
2. DFS from each entry point to find reachable nodes
3. Limit depth to 10 to avoid infinite loops
4. Collect all call sequences

### Dynamic Pattern Detection
Searches for:
- **Dispatchers**: function names containing "dispatch", "handler", "factory", "resolver"
- **Middleware chains**: functions taking function arrays as parameters
- **Conditional imports**: patterns like "if settings.X" or "if USE_X"
- **Plugin systems**: directories scanned at runtime

### Memory Updates
1. Run `git diff HEAD~1..HEAD --name-only` to get changed files
2. Find graph nodes in those files
3. Update memory file with:
   - What changed
   - Callers (in-degree)
   - Callees (out-degree)
   - Mark as "SHALLOW — requires review"

## Files

| File | Purpose |
|---|---|
| graphify-full.py | Main implementation (graph analysis, markdown generation) |
| SKILL.md | This documentation |

## Prerequisites

- `graphify update .` must have been run first (creates graphify-out/graph.json)
- Git repo (for change detection)
- Python 3.7+
- `.claude/` directory exists

## Running manually

```bash
# Analyze current repo
python3 ~/.claude/skills/graphify-full/graphify-full.py

# Analyze specific repo
python3 ~/.claude/skills/graphify-full/graphify-full.py /path/to/repo
```

## Integration with Claude Code

**Via Claude Code:**
```
/graphify-full
```

**Via git hook** (optional):
```bash
# In .git/hooks/post-commit
python3 ~/.claude/skills/graphify-full/graphify-full.py >/dev/null 2>&1 &
```

**Auto-run on session start** (optional):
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

## Performance

- Small graph (100 nodes): < 1 second
- Medium graph (500 nodes): 2-3 seconds
- Large graph (1000+ nodes): 5-10 seconds

## Known Limitations

1. **Static analysis only** — Cannot detect:
   - Function pointers / dynamic dispatch
   - Reflection-based code
   - Plugin systems loaded at runtime
   - Conditional imports based on environment

2. **Betweenness calculation** — Simplified version (counts edges, not all paths)

3. **Cluster detection** — Based on files (one file = one cluster initially), may need manual refinement

4. **Memory updates** — Only checks last commit (not full history)

## Example GRAPH_SUMMARY.md

```markdown
# Graph Summary
> Generated: 2026-05-10 14:32
> Stats: 247 nodes, 512 edges, 6 clusters

## God Nodes (by blast radius)

### CRITICAL
| Node | File | Degree | Impact |
| authenticate | src/auth.ts | 15 | Called by 15 locations |
| handle_request | src/api.ts | 12 | Called by 12 locations |

### IMPORTANT
| Node | Degree | Callers |
| validate_token | 8 | 8 |
| cache_get | 7 | 7 |

## Clusters Identified
| Cluster | Nodes | Key functions |
| auth | 12 | authenticate, validate_token, refresh_token |
| api | 18 | handle_request, parse_route, send_response |
| db | 15 | query, execute, transaction |
| cache | 8 | cache_get, cache_set, cache_invalidate |
| middleware | 10 | cors, auth_middleware, logging |
| utils | 178 | helpers, formatters, validators |

## Recommendations
- Watch these nodes (change carefully): authenticate, handle_request
- These clusters may have hidden dependencies: Check for dynamic imports
```

## Example flows/auth-flow.md

```markdown
# Auth Flow
> Generated: 2026-05-10 14:32
> Cluster: auth
> Nodes: 12

## Entry Points
- `authenticate(credentials)` (src/auth.ts:45)
- `refresh_token(token)` (src/auth.ts:120)

## Execution Sequence
\`\`\`
Entry
├─ Step 1: validate_credentials
├─ Step 2: check_password
├─ Step 3: generate_token
└─ Return token
\`\`\`

## Blast Radius
CRITICAL: authenticate (degree 15, called by 15)
IMPORTANT: validate_token (degree 8)

## External Dependencies
- api.handle_request (src/api.ts)
- cache.cache_set (src/cache.ts)
- db.query (src/db.ts)

## Failure Modes
| Condition | Error | Impact |
| Invalid credentials | InvalidCredentialsError | Auth fails, user denied |
| Token generation fails | TokenGenerationError | Session cannot start |
```

## Troubleshooting

| Issue | Fix |
|---|---|
| "Graph not found" | Run `graphify update .` first |
| Memory files not updating | Check git repo is initialized and has commits |
| Clusters look wrong | Cluster names are derived from filenames — rename files if needed |
| Missing dynamic patterns | Edit ENVIRONMENT.md manually with known patterns |

## See also

- `/graphify` — Run `graphify update .` to rebuild graph
- `docs/superpowers/specs/` — Design specs that reference graph output
- `.claude/GRAPH_SUMMARY.md` — Generated summary file
- `.claude/flows/` — Generated per-cluster flow files
