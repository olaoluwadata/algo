from __future__ import annotations

import math
import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox, ttk
from typing import Dict, List, Optional, Tuple

from search_algorithms import bfs, build_graph, dfs, parse_edges, parse_nodes

# ─── Colour palette ──────────────────────────────────────────────────────────
BG_DARK        = "#0f172a"   # main background
BG_PANEL       = "#1e293b"   # side-panel background
BG_CARD        = "#273549"   # card / entry background
ACCENT         = "#6366f1"   # indigo accent
ACCENT_HOVER   = "#818cf8"
GREEN_VISIT    = "#22c55e"   # currently visiting
GREEN_DONE     = "#166534"   # visited (past)
BLUE_QUEUED    = "#3b82f6"   # queued / on stack
EDGE_DEFAULT   = "#475569"
EDGE_ACTIVE    = "#6366f1"
TEXT_LIGHT     = "#f1f5f9"
TEXT_MUTED     = "#94a3b8"
NODE_DEFAULT   = "#334155"
NODE_OUTLINE   = "#94a3b8"

FONTS = {
    "title":   ("Helvetica Neue", 18, "bold"),
    "heading": ("Helvetica Neue", 12, "bold"),
    "body":    ("Helvetica Neue", 11),
    "mono":    ("Courier New",    10),
    "badge":   ("Helvetica Neue", 10, "bold"),
}

SAMPLE_NODES = "A, B, C, D, E, F, G"
SAMPLE_EDGES = "A-B, A-C, B-D, B-E, C-F, E-G"
SAMPLE_START = "A"

ALGO_INFO = {
    "bfs": {
        "name":       "Breadth-First Search  (BFS)",
        "structure":  "Data structure: FIFO Queue",
        "complexity": "Time & Space: O(b^d)",
        "desc": (
            "BFS explores the graph level by level, visiting all nodes\n"
            "at the current depth before moving deeper.  It guarantees\n"
            "the shortest path in unweighted graphs."
        ),
    },
    "dfs": {
        "name":       "Depth-First Search  (DFS)",
        "structure":  "Data structure: LIFO Stack",
        "complexity": "Time: O(b^m)  |  Space: O(bm)",
        "desc": (
            "DFS dives as deep as possible along each branch before\n"
            "backtracking.  It uses less memory than BFS but does not\n"
            "guarantee the shortest path."
        ),
    },
}


class SearchVisualizerApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("MIT807 — Uninformed Search Visualizer")
        self.root.geometry("1280x780")
        self.root.minsize(1100, 680)
        self.root.configure(bg=BG_DARK)

        self.node_r = 24
        self.node_items: Dict[str, Tuple[int, int]] = {}   # node → (oval_id, text_id)
        self.node_pos:   Dict[str, Tuple[float, float]] = {}
        self.edge_items: List[Tuple[str, str, int]] = []   # (src, tgt, line_id)
        self.animation_job: Optional[str] = None
        self.current_order: List[str] = []
        self.step_index = 0
        self.paused = False

        self._build_ui()
        self._load_sample()

    # ─── Layout ──────────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        # ── header ──────────────────────────────────────────────────────────
        header = tk.Frame(self.root, bg=BG_PANEL, pady=14)
        header.pack(fill="x", side="top")

        tk.Label(
            header,
            text="Uninformed Search Algorithms",
            bg=BG_PANEL, fg=TEXT_LIGHT,
            font=FONTS["title"],
        ).pack(side="left", padx=24)

        tk.Label(
            header,
            text="GROUP 10",
            bg=BG_PANEL, fg=ACCENT,
            font=FONTS["heading"],
        ).pack(side="right", padx=24)

        tk.Label(
            header,
            text="MIT807 · Artificial Intelligence & Its Business Applications",
            bg=BG_PANEL, fg=TEXT_MUTED,
            font=FONTS["body"],
        ).pack(side="right", padx=8)

        # ── body ─────────────────────────────────────────────────────────────
        body = tk.Frame(self.root, bg=BG_DARK)
        body.pack(fill="both", expand=True)

        # left panel
        left = tk.Frame(body, bg=BG_PANEL, width=310)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        self._build_left_panel(left)

        # canvas area (middle + right)
        right = tk.Frame(body, bg=BG_DARK)
        right.pack(side="right", fill="both", expand=True)
        self._build_canvas_area(right)

    def _build_left_panel(self, parent: tk.Frame) -> None:
        # ── graph input ──────────────────────────────────────────────────────
        self._section(parent, "Graph Definition")

        self._label(parent, "Nodes  (comma-separated)")
        self.nodes_entry = self._entry(parent)
        self.nodes_entry.pack(fill="x", padx=16, pady=4)

        self._label(parent, "Edges  (A-B  or  A-B:weight)")
        self.edges_text = tk.Text(
            parent, height=5, bg=BG_CARD, fg=TEXT_LIGHT,
            insertbackground=TEXT_LIGHT, relief="flat",
            font=FONTS["mono"], wrap="word",
            highlightthickness=1, highlightbackground=ACCENT,
        )
        self.edges_text.pack(fill="x", padx=16, pady=4)

        self._label(parent, "Start node")
        self.start_entry = self._entry(parent)
        self.start_entry.pack(fill="x", padx=16, pady=4)

        tk.Frame(parent, bg=EDGE_DEFAULT, height=1).pack(fill="x", padx=16, pady=10)

        self._btn(parent, "⟳  Draw / Refresh Graph", self.draw_graph, outline=True)

        # ── algorithms ───────────────────────────────────────────────────────
        self._section(parent, "Run Algorithm")
        self._btn(parent, "▶  Breadth-First Search  (BFS)", lambda: self.start_search("bfs"))
        self._btn(parent, "▶  Depth-First Search  (DFS)",   lambda: self.start_search("dfs"))

        tk.Frame(parent, bg=EDGE_DEFAULT, height=1).pack(fill="x", padx=16, pady=10)

        row = tk.Frame(parent, bg=BG_PANEL)
        row.pack(fill="x", padx=16, pady=2)
        self._btn_small(row, "⏸  Pause",   self._toggle_pause, side="left")
        self._btn_small(row, "↺  Reset",   self._load_sample,  side="right")

        self._btn(parent, "📖  How to Use", self._show_instructions, outline=True)

        # ── legend ───────────────────────────────────────────────────────────
        self._section(parent, "Legend")
        legends = [
            (GREEN_VISIT, "Currently visiting"),
            ("#3b82f6",   "In queue / stack"),
            ("#6ee7b7",   "Visited (done)"),
            (EDGE_ACTIVE, "Tree edge (traversal path)"),
        ]
        for color, label in legends:
            row = tk.Frame(parent, bg=BG_PANEL)
            row.pack(anchor="w", padx=16, pady=2)
            tk.Canvas(row, width=16, height=16, bg=BG_PANEL, highlightthickness=0).pack(side="left")
            dot = tk.Canvas(row, width=16, height=16, bg=BG_PANEL, highlightthickness=0)
            dot.pack(side="left")
            dot.create_oval(2, 2, 14, 14, fill=color, outline="")
            tk.Label(row, text=label, bg=BG_PANEL, fg=TEXT_MUTED, font=FONTS["badge"]).pack(side="left", padx=4)

    def _build_canvas_area(self, parent: tk.Frame) -> None:
        # ── info bar ─────────────────────────────────────────────────────────
        self.info_bar = tk.Frame(parent, bg=BG_PANEL, pady=10)
        self.info_bar.pack(fill="x", side="top")

        self.algo_name_var = tk.StringVar(value="Select an algorithm to begin")
        self.algo_desc_var = tk.StringVar(value="")
        self.algo_meta_var = tk.StringVar(value="")

        tk.Label(
            self.info_bar, textvariable=self.algo_name_var,
            bg=BG_PANEL, fg=ACCENT, font=FONTS["heading"],
        ).pack(side="left", padx=20)
        tk.Label(
            self.info_bar, textvariable=self.algo_meta_var,
            bg=BG_PANEL, fg=TEXT_MUTED, font=FONTS["badge"],
        ).pack(side="right", padx=20)

        # ── canvas ───────────────────────────────────────────────────────────
        canvas_wrap = tk.Frame(parent, bg=BG_DARK)
        canvas_wrap.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(canvas_wrap, bg=BG_DARK, highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True)

        # ── step log ─────────────────────────────────────────────────────────
        log_frame = tk.Frame(canvas_wrap, bg=BG_PANEL, width=280)
        log_frame.pack(side="right", fill="y")
        log_frame.pack_propagate(False)

        tk.Label(
            log_frame, text="Step-by-step Log",
            bg=BG_PANEL, fg=TEXT_LIGHT, font=FONTS["heading"],
        ).pack(anchor="w", padx=14, pady=(12, 4))

        self.log_text = tk.Text(
            log_frame, bg=BG_CARD, fg=TEXT_LIGHT,
            font=FONTS["mono"], wrap="word", state="disabled",
            relief="flat", highlightthickness=0,
            selectbackground=ACCENT,
        )
        self.log_text.pack(fill="both", expand=True, padx=8, pady=8)

        tk.Label(
            log_frame, text="Traversal Order",
            bg=BG_PANEL, fg=TEXT_LIGHT, font=FONTS["heading"],
        ).pack(anchor="w", padx=14, pady=(8, 2))

        self.order_var = tk.StringVar(value="—")
        tk.Label(
            log_frame, textvariable=self.order_var,
            bg=BG_PANEL, fg=GREEN_VISIT, font=FONTS["body"],
            wraplength=250, justify="left",
        ).pack(anchor="w", padx=14, pady=(0, 12))

        # ── status bar ───────────────────────────────────────────────────────
        self.status_var = tk.StringVar(value="Ready")
        status_bar = tk.Frame(parent, bg=BG_PANEL, pady=6)
        status_bar.pack(fill="x", side="bottom")
        tk.Label(
            status_bar, textvariable=self.status_var,
            bg=BG_PANEL, fg=TEXT_MUTED, font=FONTS["badge"],
        ).pack(side="left", padx=16)

    # ─── Helpers ─────────────────────────────────────────────────────────────

    def _section(self, parent, text: str) -> None:
        tk.Label(
            parent, text=text.upper(),
            bg=BG_PANEL, fg=ACCENT, font=FONTS["badge"],
        ).pack(anchor="w", padx=16, pady=(14, 2))

    def _label(self, parent, text: str) -> None:
        tk.Label(
            parent, text=text,
            bg=BG_PANEL, fg=TEXT_MUTED, font=FONTS["badge"],
        ).pack(anchor="w", padx=16, pady=(6, 0))

    def _entry(self, parent) -> tk.Entry:
        e = tk.Entry(
            parent, bg=BG_CARD, fg=TEXT_LIGHT,
            insertbackground=TEXT_LIGHT, relief="flat",
            font=FONTS["body"],
            highlightthickness=1, highlightbackground=ACCENT,
        )
        return e

    def _btn(self, parent, text: str, cmd, outline: bool = False) -> None:
        bg = BG_CARD if outline else ACCENT
        fg = TEXT_MUTED if outline else "#0f172a"
        b = tk.Button(
            parent, text=text, command=cmd,
            bg=bg, fg=fg, activebackground=ACCENT_HOVER,
            activeforeground="#0f172a", relief="flat",
            font=FONTS["body"], cursor="hand2", pady=7,
            bd=0,
        )
        b.pack(fill="x", padx=16, pady=3)

    def _btn_small(self, parent, text: str, cmd, side: str = tk.LEFT) -> None:  # type: ignore[assignment]
        tk.Button(
            parent, text=text, command=cmd,
            bg=BG_CARD, fg=TEXT_MUTED, activebackground=ACCENT,
            activeforeground="#fff", relief="flat",
            font=FONTS["badge"], cursor="hand2", pady=5, bd=0,
        ).pack(side=side, fill="x", expand=True, padx=3)  # type: ignore[arg-type]

    def _set_log(self, lines: List[str]) -> None:
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", tk.END)
        self.log_text.insert(tk.END, "\n".join(lines))
        self.log_text.configure(state="disabled")

    def _append_log(self, line: str) -> None:
        self.log_text.configure(state="normal")
        self.log_text.insert(tk.END, line + "\n")
        self.log_text.see(tk.END)
        self.log_text.configure(state="disabled")

    # ─── Graph ───────────────────────────────────────────────────────────────

    def _get_input(self):
        nodes = parse_nodes(self.nodes_entry.get())
        raw   = self.edges_text.get("1.0", tk.END)
        edges = parse_edges(raw)
        graph = build_graph(nodes, edges)
        return nodes, edges, graph

    def _load_sample(self) -> None:
        self._cancel_animation()
        self.nodes_entry.delete(0, tk.END)
        self.nodes_entry.insert(0, SAMPLE_NODES)
        self.edges_text.delete("1.0", tk.END)
        self.edges_text.insert("1.0", SAMPLE_EDGES)
        self.start_entry.delete(0, tk.END)
        self.start_entry.insert(0, SAMPLE_START)
        self.draw_graph()
        self._set_log(["Sample graph loaded.", "Choose BFS or DFS to begin."])
        self.order_var.set("—")
        self.algo_name_var.set("Select an algorithm to begin")
        self.algo_meta_var.set("")
        self.status_var.set("Ready")

    def draw_graph(self) -> None:
        self._cancel_animation()
        try:
            nodes, edges, _ = self._get_input()
        except Exception as exc:
            messagebox.showerror("Invalid Input", str(exc))
            return

        self.canvas.delete("all")
        self.node_items.clear()
        self.node_pos.clear()
        self.edge_items.clear()

        self.canvas.update_idletasks()
        W = max(self.canvas.winfo_width(),  600)
        H = max(self.canvas.winfo_height(), 500)
        cx, cy = W / 2, H / 2
        r = min(W, H) / 2.65

        for i, node in enumerate(nodes):
            angle = (2 * math.pi * i / max(len(nodes), 1)) - math.pi / 2
            self.node_pos[node] = (cx + r * math.cos(angle), cy + r * math.sin(angle))

        # edges
        for edge in edges:
            x1, y1 = self.node_pos[edge.source]
            x2, y2 = self.node_pos[edge.target]
            lid = self.canvas.create_line(
                x1, y1, x2, y2,
                width=2, fill=EDGE_DEFAULT, smooth=True,
            )
            self.edge_items.append((edge.source, edge.target, lid))
            if edge.weight != 1:
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                self.canvas.create_text(
                    mx, my - 12, text=str(edge.weight),
                    fill=TEXT_MUTED, font=FONTS["badge"],
                )

        # nodes
        nr = self.node_r
        for node, (x, y) in self.node_pos.items():
            oid = self.canvas.create_oval(
                x - nr, y - nr, x + nr, y + nr,
                fill=NODE_DEFAULT, outline=NODE_OUTLINE, width=2,
            )
            tid = self.canvas.create_text(
                x, y, text=node, font=FONTS["heading"], fill=TEXT_LIGHT,
            )
            self.node_items[node] = (oid, tid)

        self.status_var.set(f"Graph drawn — {len(nodes)} nodes, {len(edges)} edges")

    def _reset_styles(self) -> None:
        for oid, tid in self.node_items.values():
            self.canvas.itemconfig(oid, fill=NODE_DEFAULT, outline=NODE_OUTLINE, width=2)
            self.canvas.itemconfig(tid, fill=TEXT_LIGHT)
        for _, _, lid in self.edge_items:
            self.canvas.itemconfig(lid, fill=EDGE_DEFAULT, width=2)

    # ─── Search ──────────────────────────────────────────────────────────────

    def start_search(self, algo: str) -> None:
        self._cancel_animation()
        try:
            _, _, graph = self._get_input()
            start = self.start_entry.get().strip()
            if algo == "bfs":
                order, tree_edges, log = bfs(graph, start)
            else:
                order, tree_edges, log = dfs(graph, start)
        except Exception as exc:
            messagebox.showerror("Error", str(exc))
            return

        info = ALGO_INFO[algo]
        self.algo_name_var.set(info["name"])
        self.algo_meta_var.set(f"{info['structure']}   {info['complexity']}")

        self._reset_styles()
        self._set_log([info["desc"], "", "─" * 34] + log)
        self.order_var.set("Traversing…")

        self.current_order = order
        self.current_tree  = tree_edges
        self.step_index    = 0
        self.paused        = False
        self.status_var.set(f"Running {info['name']}…")
        self._animate_step()

    def _animate_step(self) -> None:
        if self.paused:
            return
        i = self.step_index
        if i >= len(self.current_order):
            self.order_var.set("  →  ".join(self.current_order))
            self.status_var.set("✓ Traversal complete")
            self.animation_job = None
            return

        node = self.current_order[i]
        oid, tid = self.node_items[node]

        # Mark current node
        self.canvas.itemconfig(oid, fill=GREEN_VISIT, outline="#4ade80", width=3)
        self.canvas.itemconfig(tid, fill="#052e16")

        # Dim previous node to "done"
        if i > 0:
            prev = self.current_order[i - 1]
            p_oid, p_tid = self.node_items[prev]
            self.canvas.itemconfig(p_oid, fill="#166534", outline="#4ade80", width=2)
            self.canvas.itemconfig(p_tid, fill="#d1fae5")
            for src, tgt in self.current_tree:
                if tgt == node:
                    self._highlight_edge(src, tgt)
                    break

        # Update order display progressively
        self.order_var.set("  →  ".join(self.current_order[: i + 1]))
        self.step_index += 1
        self.animation_job = self.root.after(
            900, self._animate_step
        )

    def _highlight_edge(self, src: str, tgt: str) -> None:
        for s, t, lid in self.edge_items:
            if (s == src and t == tgt) or (s == tgt and t == src):
                self.canvas.itemconfig(lid, fill=EDGE_ACTIVE, width=3)

    def _cancel_animation(self) -> None:
        if self.animation_job:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None

    def _show_instructions(self) -> None:
        win = tk.Toplevel(self.root)
        win.title("How to Use — MIT807 Search Visualizer")
        win.geometry("560x560")
        win.resizable(False, False)
        win.configure(bg=BG_DARK)
        win.grab_set()  # modal

        # ── header ──────────────────────────────────────────────────────────
        hdr = tk.Frame(win, bg=BG_PANEL, pady=14)
        hdr.pack(fill="x")
        tk.Label(
            hdr, text="📖  How to Use",
            bg=BG_PANEL, fg=TEXT_LIGHT, font=FONTS["title"],
        ).pack(side="left", padx=20)
        tk.Label(
            hdr, text="GROUP 10",
            bg=BG_PANEL, fg=ACCENT, font=FONTS["heading"],
        ).pack(side="right", padx=20)

        # ── content ─────────────────────────────────────────────────────────
        scroll_frame = tk.Frame(win, bg=BG_DARK)
        scroll_frame.pack(fill="both", expand=True, padx=0, pady=0)

        canvas = tk.Canvas(scroll_frame, bg=BG_DARK, highlightthickness=0)
        scrollbar = tk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=BG_DARK)

        inner.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        sections = [
            (
                "1 · Define your Graph",
                [
                    "Nodes:  Enter node names separated by commas.",
                    "        Example:  A, B, C, D, E",
                    "",
                    "Edges:  Enter connections as  SOURCE-TARGET.",
                    "        Example:  A-B, A-C, B-D, C-E",
                    "",
                    "Weighted edges: add a colon and the weight.",
                    "        Example:  A-B:3, A-C:1, B-D:4",
                    "",
                    "Start node:  The node the algorithm begins from.",
                    "        Example:  A",
                ],
            ),
            (
                "2 · Draw the Graph",
                [
                    "Click  ⟳ Draw / Refresh Graph  to render your",
                    "graph on the canvas.  Do this after any change",
                    "to nodes or edges.",
                ],
            ),
            (
                "3 · Run an Algorithm",
                [
                    "▶ Breadth-First Search (BFS)",
                    "  Explores level by level using a FIFO queue.",
                    "  Guarantees shortest path on unweighted graphs.",
                    "",
                    "▶ Depth-First Search (DFS)",
                    "  Dives deep along each branch using a LIFO stack.",
                    "  Memory-efficient; does not guarantee shortest path.",
                ],
            ),
            (
                "4 · Read the Animation",
                [
                    "🟢 Bright green   — node currently being visited",
                    "🔵 Blue           — node in queue or on stack",
                    "🌿 Dark green     — node fully visited (done)",
                    "   Purple edge   — traversal tree path taken",
                    "",
                    "The traversal order builds progressively at the",
                    "bottom of the log panel on the right.",
                ],
            ),
            (
                "5 · Controls",
                [
                    "⏸ Pause   — freeze the animation mid-run;",
                    "            click again to resume.",
                    "",
                    "↺ Reset   — reload the sample graph and clear",
                    "            all results.",
                ],
            ),
            (
                "6 · Step-by-step Log",
                [
                    "The log panel (right side) shows every queue /",
                    "stack operation in real time — useful for your",
                    "written report and oral presentation.",
                ],
            ),
        ]

        for title, lines in sections:
            tk.Label(
                inner, text=title,
                bg=BG_DARK, fg=ACCENT, font=FONTS["heading"],
                anchor="w",
            ).pack(anchor="w", padx=24, pady=(18, 4))
            tk.Frame(inner, bg=ACCENT, height=1).pack(fill="x", padx=24, pady=(0, 6))
            body_text = "\n".join(lines)
            tk.Label(
                inner, text=body_text,
                bg=BG_DARK, fg=TEXT_LIGHT, font=FONTS["mono"],
                justify="left", anchor="w", wraplength=490,
            ).pack(anchor="w", padx=32, pady=(0, 4))

        # ── close button ────────────────────────────────────────────────────
        tk.Button(
            win, text="Close",
            command=win.destroy,
            bg=ACCENT, fg="#0f172a", activebackground=ACCENT_HOVER,
            activeforeground="#0f172a", relief="flat",
            font=FONTS["heading"], cursor="hand2", pady=8, bd=0,
        ).pack(fill="x", padx=24, pady=14)

    def _toggle_pause(self) -> None:
        if not self.current_order:
            return
        self.paused = not self.paused
        if not self.paused:
            self.status_var.set("Resumed…")
            self._animate_step()
        else:
            self.status_var.set("Paused — click Pause again to resume")


# ─── Entry point ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()

    # Smooth font rendering on macOS
    try:
        root.tk.call("tk", "scaling", 1.5)
    except Exception:
        pass

    style = ttk.Style()
    if "clam" in style.theme_names():
        style.theme_use("clam")

    app = SearchVisualizerApp(root)
    root.mainloop()
