# MIT807 Uninformed Search GUI Starter

This starter project implements **two uninformed search methods** required by the brief:

- **Depth-First Search (DFS)**
- **Breadth-First Search (BFS)**

That satisfies the assignment rule of choosing:
- one from **DFS / DLS / IDS**, and
- one from **BFS / UCS**.

## What this project does

- accepts a graph defined by nodes and edges
- draws the graph in a Python GUI
- runs BFS or DFS from a chosen start node
- animates how the algorithm traverses the graph
- shows the final traversal order for your report/demo

## Files

- [app.py](app.py) - Tkinter GUI and animation
- [search_algorithms.py](search_algorithms.py) - graph parsing and search logic

## Run

Use Python 3:

```bash
python3 app.py
```

## Input format

### Nodes
```text
A, B, C, D, E
```

### Edges
```text
A-B, A-C, B-D, C-E
```

Optional weighted format is also accepted:

```text
A-B:2, A-C:1, C-D:4
```

Weights are drawn on the graph, even though BFS and DFS do not use them.

## How to explain the implementation in your report

### 1. Problem representation
Represent the graph as an **adjacency list**.

Example:

```python
{
    'A': [('B', 1), ('C', 1)],
    'B': [('A', 1), ('D', 1)],
    'C': [('A', 1)],
    'D': [('B', 1)]
}
```

### 2. BFS idea
- use a **queue**
- visit nodes level by level
- good for finding the shortest path in an unweighted graph

### 3. DFS idea
- use a **stack**
- go as deep as possible before backtracking
- useful for traversal and structural exploration

### 4. Visualization idea
- each node is drawn on a canvas
- edges connect related nodes
- when a node is visited, its color changes
- traversal edges are highlighted during animation

## Suggested presentation flow

1. Load the sample graph.
2. Run DFS and explain deep exploration.
3. Run BFS and explain level-order exploration.
4. Compare the traversal orders.
5. State why both are uninformed search algorithms.

## If you want higher marks

You can extend this starter by adding:
- **Uniform-Cost Search (UCS)**
- **Depth-Limited Search (DLS)**
- **Iterative Deepening Search (IDS)**
- a real business case screen after the search visualizer
- statistics such as visited node count and runtime
