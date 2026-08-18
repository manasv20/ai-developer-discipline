# Graphify Full — Automated Graph Structure Analysis

Production-ready Claude Code skill that analyzes `graphify-out/graph.json` to understand code structure, identify high-impact nodes, detect clusters, and generate actionable documentation.

## Quick Start

```bash
# In Claude Code:
/graphify-full

# Or manually:
python3 ~/.claude/skills/graphify-full/graphify-full.py
```

## What It Does

1. **God Node Detection** — Finds high-impact functions (CRITICAL: degree > 10, IMPORTANT: degree > 5)
2. **Cluster Detection** — Groups related code by file and connectivity
3. **Execution Path Tracing** — Maps call sequences from entry points
4. **Dynamic Pattern Detection** — Finds dispatchers, middleware chains, conditional imports
5. **Generates Documentation:**
   - `.claude/GRAPH_SUMMARY.md` — Overview of god nodes and clusters
   - `.claude/flows/[cluster]-flow.md` — Execution flow per cluster
   - `.claude/ENVIRONMENT.md` — Dynamic patterns and runtime behavior
6. **Updates Memory** — Auto-detects git changes and updates `.claude/memory/agents/`

## Files

| File | Purpose |
|---|---|
| `graphify-full.py` | Main implementation (Python, ~400 lines) |
| `run.sh` | Wrapper for Claude Code invocation |
| `SKILL.md` | Skill documentation (what Claude sees) |
| `README.md` | This file |

## Prerequisites

- `graphify update .` must be run first (creates `graphify-out/graph.json`)
- Python 3.7+
- Git repo (for change detection)
- `.claude/` directory (created by bootstrap)

## Algorithm

### God Node Classification
```
CRITICAL  = degree > 10 AND betweenness > 0.3   (system-wide impact)
IMPORTANT = degree > 5  AND betweenness > 0.1   (cluster-wide impact)
TRIVIAL   = everything else                     (local impact only)
```

### Clustering
1. Group nodes by shared file
2. Merge small groups (< 2 nodes) into "utils"
3. Result: logical clusters (auth, api, db, cache, etc.)

### Execution Paths
1. Find entry points (in-degree ≤ 1)
2. DFS to find all reachable nodes (depth limit: 10)
3. Collect call sequences

### Dynamic Patterns
- **Dispatchers**: function names with dispatch/handler/factory/resolver
- **Middleware chains**: functions taking function arrays
- **Conditional imports**: patterns like "if settings.X"
- **Plugin systems**: runtime-discovered code

### Memory Updates
1. Run `git diff HEAD~1..HEAD --name-only`
2. Find graph nodes in changed files
3. Update memory with change info

## Example Output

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
  ✓ flows/db-flow.md
  ✓ flows/cache-flow.md
  ✓ flows/middleware-flow.md
  ✓ flows/utils-flow.md
  ✓ ENVIRONMENT.md

🔄 Updating memory files...
  ✓ Updated 2 memory files

✅ Analysis complete
  📊 God nodes: 5 CRITICAL, 8 IMPORTANT
  🔗 Clusters: 6
  ⚡ Patterns: 9 total
  📝 Generated: GRAPH_SUMMARY.md + 6 flows + ENVIRONMENT.md
```

**Generated files:**

`.claude/GRAPH_SUMMARY.md`:
```markdown
# Graph Summary
> Generated: 2026-05-10 14:32
> Stats: 247 nodes, 512 edges, 6 clusters

## God Nodes (by blast radius)

### CRITICAL
| Node | File | Degree | Impact |
| authenticate | src/auth.ts | 15 | Called by 15 locations |

### IMPORTANT
| Node | Degree | Callers |
| validate_token | 8 | 8 |

## Clusters Identified
| Cluster | Nodes | Key functions |
| auth | 12 | authenticate, validate_token, refresh_token |
| api | 18 | handle_request, parse_route, send_response |
...
```

`.claude/flows/auth-flow.md`:
```markdown
# Auth Flow
> Generated: 2026-05-10 14:32
> Nodes: 12

## Entry Points
- `authenticate(credentials)` (src/auth.ts:45)

## Execution Sequence
Entry
├─ validate_credentials
├─ check_password
└─ generate_token

## Blast Radius
CRITICAL: authenticate (degree 15)
...
```

## Integration Points

**In Claude Code:**
```bash
/graphify-full
```

**In git hook** (optional):
```bash
# Add to .git/hooks/post-commit
python3 ~/.claude/skills/graphify-full/graphify-full.py >/dev/null 2>&1 &
```

**In Claude Code settings** (optional, auto-run on session start):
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

| Graph Size | Time |
|---|---|
| 100 nodes | < 1 sec |
| 500 nodes | 2-3 sec |
| 1000+ nodes | 5-10 sec |

Progress messages show during analysis.

## Known Limitations

1. **Static analysis only** — Cannot detect:
   - Function pointers
   - Reflection-based code
   - Runtime plugin loading
   - Conditional imports based on environment

2. **Simplified betweenness** — Counts edges, not all shortest paths

3. **File-based clustering** — Each file = initial cluster, may need refinement

4. **Memory updates** — Only checks last commit

## Troubleshooting

| Issue | Fix |
|---|---|
| "Graph not found" | Run `graphify update .` first |
| Memory files not updating | Check git repo has commits |
| Wrong clusters | Cluster names from filenames — rename if needed |
| Missing patterns | Edit ENVIRONMENT.md manually for known dynamic behavior |
| Script not found | Check `~/.claude/skills/graphify-full/` exists |

## Extending

### Add new dynamic pattern detection

Edit `detect_dynamic_patterns()` in `graphify-full.py`:

```python
def detect_dynamic_patterns(self):
    ...
    # Add new pattern detection
    for node_id, node in self.nodes.items():
        if some_condition(node):
            self.dynamic_patterns["your_pattern"].append({
                "node": node.label,
                "file": node.file,
                "line": node.line
            })
```

### Add new markdown sections

Edit `generate_graph_summary()` to add new sections to GRAPH_SUMMARY.md:

```python
def generate_graph_summary(self):
    output = []
    ...
    output.append("## Your New Section")
    output.append("...")
```

### Customize clustering

Edit `detect_clusters()` to change how clusters are identified:

```python
def detect_clusters(self):
    # Your custom clustering logic
    ...
```

## Testing

```bash
# Test on workshop-demo (small, simple)
python3 ~/.claude/skills/graphify-full/graphify-full.py ~/workshop-demo

# Test on real project (medium, complex)
python3 ~/.claude/skills/graphify-full/graphify-full.py ~/my-project

# Run from Claude Code
cd ~/my-project
/graphify-full
```

## Related Skills

- `/graphify` — Run `graphify update .` to (re)build the graph
- `/graphify-full` — This skill, analyzes the graph
- `superpowers:brainstorming` — Use graph output to understand what you're building on
- `.claude/GRAPH_SUMMARY.md` — Output: overview
- `.claude/flows/` — Output: per-cluster flows
- `.claude/ENVIRONMENT.md` — Output: dynamic patterns

## Future Enhancements

- [ ] Detect cycles in call graph
- [ ] Find unused functions (in-degree = 0, out-degree > 0)
- [ ] Suggest function splits (too many callers)
- [ ] Interactive CLI for exploring paths
- [ ] Export as JSON for tooling
- [ ] Visualization (SVG/Mermaid diagrams)
- [ ] Performance analysis (most-called paths)
- [ ] Architecture conformance checking

## License

Part of Claude Code superpowers plugin system.

## Support

- See `SKILL.md` for full documentation
- Check `.claude/GRAPH_SUMMARY.md` for examples
- Run with `-v` for verbose debug output (not yet implemented)
