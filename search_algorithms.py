from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple
import heapq


@dataclass(frozen=True)
class Edge:
    source: str
    target: str
    weight: int = 1


Graph = Dict[str, List[Tuple[str, int]]]


def build_graph(nodes: Iterable[str], edges: Iterable[Edge], directed: bool = False) -> Graph:
    graph: Graph = {node: [] for node in nodes}
    for edge in edges:
        if edge.source not in graph:
            graph[edge.source] = []
        if edge.target not in graph:
            graph[edge.target] = []
        graph[edge.source].append((edge.target, edge.weight))
        if not directed:
            graph[edge.target].append((edge.source, edge.weight))
    for node in graph:
        graph[node].sort(key=lambda item: item[0])
    return graph


def parse_nodes(raw_nodes: str) -> List[str]:
    nodes = [node.strip() for node in raw_nodes.split(",") if node.strip()]
    if not nodes:
        raise ValueError("Enter at least one node, separated by commas.")
    return nodes


def parse_edges(raw_edges: str) -> List[Edge]:
    """
    Accepts edges in the format:
        A-B, A-C, B-D
    or weighted:
        A-B:2, A-C:1
    """
    edges: List[Edge] = []
    if not raw_edges.strip():
        return edges
    for item in raw_edges.split(","):
        token = item.strip()
        if not token:
            continue
        weight = 1
        if ":" in token:
            token, raw_weight = token.split(":", 1)
            weight = int(raw_weight.strip())
        if "-" not in token:
            raise ValueError(f"Invalid edge '{item.strip()}'. Use A-B or A-B:2.")
        source, target = token.split("-", 1)
        source, target = source.strip(), target.strip()
        if not source or not target:
            raise ValueError(f"Invalid edge '{item.strip()}'.")
        edges.append(Edge(source=source, target=target, weight=weight))
    return edges


# ─── Uninformed Search Algorithms ────────────────────────────────────────────

def bfs(graph: Graph, start: str) -> Tuple[List[str], List[Tuple[str, str]], List[str]]:
    """
    Breadth-First Search.
    Returns (visit_order, tree_edges, step_log).
    Uses a FIFO queue — explores level by level.
    """
    if start not in graph:
        raise ValueError(f"Start node '{start}' not found in the graph.")
    visited = {start}
    queue: deque[str] = deque([start])
    order: List[str] = []
    tree_edges: List[Tuple[str, str]] = []
    log: List[str] = []

    step = 1
    log.append(f"Init  → Queue: [{start}]")
    while queue:
        node = queue.popleft()
        order.append(node)
        neighbours = []
        for neighbor, _ in graph[node]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
                tree_edges.append((node, neighbor))
                neighbours.append(neighbor)
        log.append(
            f"Step {step:>2} → Dequeue: {node}"
            + (f"  |  Enqueue: {neighbours}" if neighbours else "  |  (no new neighbours)")
        )
        step += 1
    return order, tree_edges, log


def dfs(graph: Graph, start: str) -> Tuple[List[str], List[Tuple[str, str]], List[str]]:
    """
    Depth-First Search.
    Returns (visit_order, tree_edges, step_log).
    Uses a LIFO stack — explores as deep as possible first.
    """
    if start not in graph:
        raise ValueError(f"Start node '{start}' not found in the graph.")
    visited: set = set()
    stack: List[Tuple[str, Optional[str]]] = [(start, None)]
    order: List[str] = []
    tree_edges: List[Tuple[str, str]] = []
    log: List[str] = []

    step = 1
    log.append(f"Init  → Stack: [{start}]")
    while stack:
        node, parent = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        order.append(node)
        if parent is not None:
            tree_edges.append((parent, node))
        pushed = []
        for neighbor, _ in reversed(graph[node]):
            if neighbor not in visited:
                stack.append((neighbor, node))
                pushed.append(neighbor)
        log.append(
            f"Step {step:>2} → Visit: {node}"
            + (f"  |  Push: {list(reversed(pushed))}" if pushed else "  |  (leaf node)")
        )
        step += 1
    return order, tree_edges, log


def uniform_cost_search(
    graph: Graph, start: str, goal: str
) -> Tuple[List[str], List[str], int, List[str]]:
    """
    Uniform-Cost Search.
    Returns (explored_order, path, total_cost, step_log).
    """
    if start not in graph or goal not in graph:
        raise ValueError("Start or goal node does not exist in the graph.")
    frontier = [(0, start, [start])]
    best_cost: Dict[str, float] = {start: 0}
    explored_order: List[str] = []
    log: List[str] = []
    step = 1
    log.append(f"Init  → Priority queue: [({start}, cost=0)]")

    while frontier:
        cost, node, path = heapq.heappop(frontier)
        if cost > best_cost.get(node, float("inf")):
            continue
        if node not in explored_order:
            explored_order.append(node)
        log.append(f"Step {step:>2} → Expand: {node}  cost={cost}")
        step += 1
        if node == goal:
            log.append(f"  ✓ Goal '{goal}' reached. Total cost = {cost}")
            return explored_order, path, cost, log
        for neighbor, weight in graph[node]:
            next_cost = cost + weight
            if next_cost < best_cost.get(neighbor, float("inf")):
                best_cost[neighbor] = next_cost
                heapq.heappush(frontier, (next_cost, neighbor, path + [neighbor]))
                log.append(f"         Enqueue: {neighbor}  cost={next_cost}")

    raise ValueError(f"No path found from '{start}' to '{goal}'.")
