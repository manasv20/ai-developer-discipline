#!/usr/bin/env python3
"""
Graphify Full Analysis: Automated graph structure analysis for codebases.

Reads graphify-out/graph.json and generates:
- GRAPH_SUMMARY.md (god nodes, clusters, dynamic patterns)
- flows/[cluster]-flow.md (execution paths per cluster)
- ENVIRONMENT.md (runtime behavior patterns)
- Updates memory/agents/ based on git changes
"""

import json
import sys
import os
import subprocess
from pathlib import Path
from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Dict, Set, List, Tuple, Optional
import re
from datetime import datetime

@dataclass
class Node:
    id: str
    label: str
    file: str
    line: int
    node_type: str

@dataclass
class Edge:
    source: str
    target: str
    edge_type: str
    line: int

class GraphAnalyzer:
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
        self.graph_path = self.repo_path / "graphify-out" / "graph.json"
        self.claude_dir = self.repo_path / ".claude"
        self.flows_dir = self.claude_dir / "flows"
        self.memory_dir = self.claude_dir / "memory" / "agents"

        self.nodes: Dict[str, Node] = {}
        self.edges: List[Edge] = []
        self.in_degree: Dict[str, int] = defaultdict(int)
        self.out_degree: Dict[str, int] = defaultdict(int)
        self.adjacency: Dict[str, Set[str]] = defaultdict(set)
        self.clusters: Dict[str, List[str]] = {}
        self.god_nodes: Dict[str, Tuple[str, int, float]] = {}  # {id: (class, degree, betweenness)}
        self.dynamic_patterns: Dict[str, List[Dict]] = {
            "dispatchers": [],
            "middleware_chains": [],
            "conditional_imports": [],
            "plugin_systems": []
        }

    def log(self, msg: str):
        """Print progress message."""
        print(msg, file=sys.stderr)

    def load_graph(self) -> bool:
        """Load graph from graphify-out/graph.json."""
        self.log("🔍 Loading graph...")

        if not self.graph_path.exists():
            self.log(f"❌ Graph not found: {self.graph_path}")
            self.log("   Run: graphify update . first")
            return False

        try:
            with open(self.graph_path) as f:
                data = json.load(f)
        except Exception as e:
            self.log(f"❌ Failed to read graph: {e}")
            return False

        # Parse nodes (graphify uses "source_file" and "file_type")
        for node_data in data.get("nodes", []):
            node = Node(
                id=node_data.get("id", ""),
                label=node_data.get("label", ""),
                file=node_data.get("source_file", node_data.get("file", "")),
                line=0,  # graphify uses source_location like "L1"
                node_type=node_data.get("file_type", node_data.get("type", "unknown"))
            )
            self.nodes[node.id] = node

        # Parse edges (graphify uses "links" key)
        edges_data = data.get("links", data.get("edges", []))
        for edge_data in edges_data:
            source = edge_data.get("source", edge_data.get("from", ""))
            target = edge_data.get("target", edge_data.get("to", ""))
            edge = Edge(
                source=source,
                target=target,
                edge_type=edge_data.get("type", "call"),
                line=edge_data.get("line", 0)
            )
            self.edges.append(edge)
            self.in_degree[edge.target] += 1
            self.out_degree[edge.source] += 1
            self.adjacency[edge.source].add(edge.target)

        self.log(f"  ✓ {len(self.nodes)} nodes loaded")
        self.log(f"  ✓ {len(self.edges)} edges loaded")
        return True

    def calculate_betweenness(self) -> Dict[str, float]:
        """Simplified betweenness centrality: count shortest paths through each node."""
        betweenness = defaultdict(float)

        # For each pair of nodes, find shortest paths
        for source in self.nodes:
            distances = self._bfs_distances(source)
            for target in self.nodes:
                if source == target or distances.get(target) is None:
                    continue
                # Count paths through each node
                for node in self.nodes:
                    if node == source or node == target:
                        continue
                    # Check if this node is on a shortest path
                    dist_to_target = self._bfs_distance(node, target)
                    if (distances.get(node) is not None and dist_to_target is not None and
                        distances[node] + dist_to_target == distances[target]):
                        betweenness[node] += 1

        # Normalize
        if len(self.nodes) > 0:
            max_paths = len(self.nodes) * (len(self.nodes) - 1)
            for node in betweenness:
                betweenness[node] = betweenness[node] / max_paths if max_paths > 0 else 0

        return betweenness

    def _bfs_distances(self, source: str) -> Dict[str, int]:
        """BFS to compute distances from source to all nodes."""
        distances = {source: 0}
        queue = deque([source])

        while queue:
            node = queue.popleft()
            for neighbor in self.adjacency.get(node, []):
                if neighbor not in distances:
                    distances[neighbor] = distances[node] + 1
                    queue.append(neighbor)

        return distances

    def _bfs_distance(self, source: str, target: str) -> Optional[int]:
        """BFS to find distance between two nodes."""
        distances = self._bfs_distances(source)
        return distances.get(target)

    def identify_god_nodes(self):
        """Identify high-impact nodes based on degree and betweenness."""
        self.log("📈 Identifying god nodes...")
        betweenness = self.calculate_betweenness()

        for node_id, node in self.nodes.items():
            degree = self.in_degree[node_id] + self.out_degree[node_id]
            between = betweenness.get(node_id, 0)

            # Classify
            if degree > 10 and between > 0.3:
                classification = "CRITICAL"
            elif degree > 5 and between > 0.1:
                classification = "IMPORTANT"
            else:
                classification = "TRIVIAL"

            if classification != "TRIVIAL":
                self.god_nodes[node_id] = (classification, degree, between)

        critical = sum(1 for _, (c, _, _) in self.god_nodes.items() if c == "CRITICAL")
        important = sum(1 for _, (c, _, _) in self.god_nodes.items() if c == "IMPORTANT")
        self.log(f"  CRITICAL: {critical} nodes (degree > 10)")
        self.log(f"  IMPORTANT: {important} nodes (degree > 5)")

    def detect_clusters(self):
        """Detect clusters using file-based grouping and connectivity analysis."""
        self.log("🔗 Detecting clusters...")

        # Group by file
        file_groups = defaultdict(list)
        for node_id, node in self.nodes.items():
            if node.file:
                # Extract meaningful module name
                parts = node.file.split("/")
                if len(parts) > 1:
                    module = parts[1]  # e.g., "auth" from "src/auth.ts"
                else:
                    module = parts[0].replace(".py", "").replace(".ts", "").replace(".js", "")
                file_groups[module].append(node_id)

        # Merge small groups into utils
        for module in list(file_groups.keys()):
            if len(file_groups[module]) < 2 and module not in ["utils", "helpers", "constants"]:
                if file_groups[module][0] not in self.god_nodes:  # Don't merge god nodes
                    file_groups.setdefault("utils", []).extend(file_groups[module])
                    del file_groups[module]

        self.clusters = dict(file_groups)
        self.log(f"  ✓ {len(self.clusters)} clusters detected")

    def trace_execution_paths(self) -> Dict[str, List[str]]:
        """Trace execution paths from entry points."""
        self.log("⚡ Tracing execution paths...")

        paths = {}
        # Find entry points (functions with no callers or low in-degree)
        for node_id, node in self.nodes.items():
            if self.in_degree[node_id] <= 1 and node.node_type == "function":
                reachable = self._dfs_reachable(node_id)
                if reachable:
                    paths[node_id] = list(reachable)

        self.log(f"  ✓ {len(paths)} execution paths traced")
        return paths

    def _dfs_reachable(self, source: str, visited: Optional[Set[str]] = None, depth: int = 0) -> Set[str]:
        """DFS to find all reachable nodes from source."""
        if visited is None:
            visited = set()
        if depth > 10 or source in visited:  # Limit depth to avoid infinite loops
            return visited

        visited.add(source)
        for neighbor in self.adjacency.get(source, []):
            self._dfs_reachable(neighbor, visited, depth + 1)

        return visited

    def detect_dynamic_patterns(self):
        """Detect dispatchers, middleware chains, conditional imports."""
        self.log("🔎 Detecting dynamic patterns...")

        pattern_count = 0

        for node_id, node in self.nodes.items():
            # Dispatcher pattern
            if any(x in node.label.lower() for x in ["dispatch", "handler", "factory", "resolver"]):
                self.dynamic_patterns["dispatchers"].append({
                    "node": node.label,
                    "file": node.file,
                    "line": node.line
                })
                pattern_count += 1

        self.log(f"  ✓ {pattern_count} patterns found")
        for ptype, items in self.dynamic_patterns.items():
            if items:
                self.log(f"    • {len(items)} {ptype}")

    def generate_graph_summary(self):
        """Generate GRAPH_SUMMARY.md."""
        self.log("📝 Generating GRAPH_SUMMARY.md...")

        output = []
        output.append("# Graph Summary")
        output.append(f"> Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        output.append(f"> Stats: {len(self.nodes)} nodes, {len(self.edges)} edges, {len(self.clusters)} clusters")
        output.append("")

        # God nodes section
        output.append("## God Nodes (by blast radius)")
        output.append("")

        critical = [(k, v) for k, v in self.god_nodes.items() if v[0] == "CRITICAL"]
        important = [(k, v) for k, v in self.god_nodes.items() if v[0] == "IMPORTANT"]

        if critical:
            output.append("### CRITICAL")
            output.append("| Node | File | Degree | Impact |")
            output.append("|---|---|---|---|")
            for node_id, (_, degree, _) in sorted(critical, key=lambda x: -x[1][1])[:10]:
                node = self.nodes[node_id]
                callers = self.in_degree[node_id]
                output.append(f"| {node.label} | {node.file} | {degree} | Called by {callers} locations |")
            output.append("")

        if important:
            output.append("### IMPORTANT")
            output.append("| Node | Degree | Callers |")
            output.append("|---|---|---|")
            for node_id, (_, degree, _) in sorted(important, key=lambda x: -x[1][1])[:10]:
                node = self.nodes[node_id]
                callers = self.in_degree[node_id]
                output.append(f"| {node.label} | {degree} | {callers} |")
            output.append("")

        # Clusters section
        output.append("## Clusters Identified")
        output.append("| Cluster | Nodes | Key functions |")
        output.append("|---|---|---|")
        for cluster_name, node_ids in sorted(self.clusters.items()):
            key_funcs = [self.nodes[nid].label for nid in node_ids[:3]]
            output.append(f"| {cluster_name} | {len(node_ids)} | {', '.join(key_funcs)} |")
        output.append("")

        # Dynamic patterns
        if any(self.dynamic_patterns.values()):
            output.append("## Dynamic Patterns")
            output.append("| Type | Count |")
            output.append("|---|---|")
            for ptype, items in self.dynamic_patterns.items():
                if items:
                    output.append(f"| {ptype.replace('_', ' ')} | {len(items)} |")
            output.append("")

        # Recommendations
        output.append("## Recommendations")
        output.append("- Watch these nodes (change carefully): " + ", ".join([self.nodes[k].label for k, _ in critical[:5]]) if critical else "None")
        output.append("- These clusters may have hidden dependencies: Check for dynamic imports")
        output.append("")

        summary_file = self.claude_dir / "GRAPH_SUMMARY.md"
        summary_file.write_text("\n".join(output))
        self.log(f"  ✓ {summary_file}")

    def generate_flow_files(self):
        """Generate flows/[cluster]-flow.md for each cluster."""
        self.log("📝 Generating flow files...")

        self.flows_dir.mkdir(parents=True, exist_ok=True)

        for cluster_name, node_ids in self.clusters.items():
            if not node_ids:
                continue

            output = []
            output.append(f"# {cluster_name.title()} Flow")
            output.append(f"> Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
            output.append(f"> Cluster: {cluster_name}")
            output.append(f"> Nodes: {len(node_ids)}")
            output.append("")

            # Entry points
            entry_points = [nid for nid in node_ids if self.in_degree[nid] <= 1]
            if entry_points:
                output.append("## Entry Points")
                for node_id in entry_points[:5]:
                    node = self.nodes[node_id]
                    output.append(f"- `{node.label}` ({node.file}:{node.line})")
                output.append("")

            # Execution sequence
            output.append("## Execution Sequence")
            output.append("```")
            output.append("Entry")
            for i, node_id in enumerate(node_ids[:5]):
                node = self.nodes[node_id]
                indent = "├─" if i < 4 else "└─"
                output.append(f"{indent} Step {i+1}: {node.label}")
            output.append("```")
            output.append("")

            # Blast radius
            god_nodes_in_cluster = [nid for nid in node_ids if nid in self.god_nodes]
            if god_nodes_in_cluster:
                output.append("## Blast Radius")
                for node_id in god_nodes_in_cluster:
                    classification, degree, _ = self.god_nodes[node_id]
                    node = self.nodes[node_id]
                    output.append(f"{classification}: {node.label} (degree {degree})")
                output.append("")

            # Dependencies
            external_deps = set()
            for node_id in node_ids:
                for neighbor in self.adjacency.get(node_id, []):
                    if neighbor not in node_ids and neighbor in self.nodes:
                        external_deps.add(neighbor)

            if external_deps:
                output.append("## External Dependencies")
                for ext_id in list(external_deps)[:5]:
                    ext_node = self.nodes[ext_id]
                    output.append(f"- {ext_node.label} ({ext_node.file})")
                output.append("")

            output.append("## Failure Modes")
            output.append("| Condition | Error | Impact |")
            output.append("|---|---|---|")
            output.append("| [Identify from code review] | | |")
            output.append("")

            flow_file = self.flows_dir / f"{cluster_name}-flow.md"
            flow_file.write_text("\n".join(output))

        self.log(f"  ✓ Generated {len(self.clusters)} flow files")

    def generate_environment_md(self):
        """Generate ENVIRONMENT.md with dynamic patterns."""
        self.log("📝 Generating ENVIRONMENT.md...")

        output = []
        output.append("# Environment & Runtime Configuration")
        output.append(f"> Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        output.append("> This document describes dynamic patterns and runtime-determined behavior")
        output.append("")

        # Dispatchers
        if self.dynamic_patterns["dispatchers"]:
            output.append("## Dispatchers")
            output.append("| Function | File | Note |")
            output.append("|---|---|---|")
            for item in self.dynamic_patterns["dispatchers"][:10]:
                output.append(f"| {item['node']} | {item['file']}:{item['line']} | Runtime dispatch |")
            output.append("")

        # Middleware chains
        if self.dynamic_patterns["middleware_chains"]:
            output.append("## Middleware Chains")
            output.append("| Location | Pattern | Runtime-determined |")
            output.append("|---|---|---|")
            for item in self.dynamic_patterns["middleware_chains"]:
                output.append(f"| {item['file']} | middleware_chain() | Yes |")
            output.append("")

        # Conditional imports
        output.append("## Known Gaps (Not in Graph)")
        output.append("- [ ] Conditional imports (if __name__ == '__main__')")
        output.append("- [ ] Plugin systems (discovered at runtime)")
        output.append("- [ ] Middleware chains (assembled dynamically)")
        output.append("- [ ] Factory functions (dispatch by type)")
        output.append("")

        output.append("## Recommendations")
        output.append("1. Review dispatchers for hidden call sites")
        output.append("2. Audit middleware chains for order dependencies")
        output.append("3. Search code for 'if settings.' and 'if USE_' patterns")
        output.append("4. Check for registered handlers (plugin systems)")
        output.append("")

        env_file = self.claude_dir / "ENVIRONMENT.md"
        env_file.write_text("\n".join(output))
        self.log(f"  ✓ {env_file}")

    def detect_git_changes(self) -> Set[str]:
        """Detect files changed in last commit."""
        try:
            result = subprocess.run(
                ["git", "diff", "--name-only", "HEAD~1..HEAD"],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return set(result.stdout.strip().split("\n"))
        except:
            pass
        return set()

    def update_memory_files(self):
        """Update memory files based on git changes."""
        self.log("🔄 Updating memory files...")

        changed_files = self.detect_git_changes()
        if not changed_files:
            self.log("  ✓ No changes detected")
            return

        self.memory_dir.mkdir(parents=True, exist_ok=True)

        # Find nodes in changed files
        changed_nodes = [nid for nid in self.nodes if self.nodes[nid].file in changed_files]

        for node_id in changed_nodes[:10]:  # Limit to first 10
            node = self.nodes[node_id]
            filename = Path(node.file).stem
            memory_file = self.memory_dir / f"{filename}.md"

            update_content = f"""## Auto-detected change on {datetime.now().strftime('%Y-%m-%d')}
Changed node: {node.label}
File: {node.file}:{node.line}
Status: SHALLOW — requires review

Callers: {self.in_degree[node_id]}
Calls: {self.out_degree[node_id]}
"""

            if memory_file.exists():
                memory_file.write_text(memory_file.read_text() + "\n" + update_content)
            else:
                initial = f"# {filename.title()}\n\n{update_content}"
                memory_file.write_text(initial)

        self.log(f"  ✓ Updated {min(len(changed_nodes), 10)} memory files")

    def run(self) -> bool:
        """Run complete analysis."""
        if not self.load_graph():
            return False

        self.identify_god_nodes()
        self.detect_clusters()
        self.trace_execution_paths()
        self.detect_dynamic_patterns()

        self.generate_graph_summary()
        self.generate_flow_files()
        self.generate_environment_md()
        self.update_memory_files()

        self.print_summary()
        return True

    def print_summary(self):
        """Print summary output."""
        critical = sum(1 for _, (c, _, _) in self.god_nodes.items() if c == "CRITICAL")
        important = sum(1 for _, (c, _, _) in self.god_nodes.items() if c == "IMPORTANT")

        print("")
        print("✅ Analysis complete")
        print(f"  📊 God nodes: {critical} CRITICAL, {important} IMPORTANT")
        print(f"  🔗 Clusters: {len(self.clusters)}")
        print(f"  ⚡ Patterns: {sum(len(v) for v in self.dynamic_patterns.values())} total")
        print(f"  📝 Generated: GRAPH_SUMMARY.md + {len(self.clusters)} flows + ENVIRONMENT.md")
        print("")

if __name__ == "__main__":
    repo_path = sys.argv[1] if len(sys.argv) > 1 else "."
    analyzer = GraphAnalyzer(repo_path)
    success = analyzer.run()
    sys.exit(0 if success else 1)
