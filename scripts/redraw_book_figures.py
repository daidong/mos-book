#!/usr/bin/env python3
"""Regenerate every embedded book figure as an editable draw.io diagram.

Run from the repository root.  The script writes one hidden work directory per
figure, renders the .drawio source with the scientific-schematics renderer, and
collects fit/render problems without stopping at the first failure.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".pipilot/agent-configs/skills/b446bba15340df347050da12a991a9def9d2b29111d8dac83a9eb314a8d910ce/scientific-schematics"
sys.path.insert(0, str(SKILL / "scripts"))
from drawio_kit import Figure  # noqa: E402

# One fixed role palette for the whole book.  Pale fills carry meaning; the only
# saturated color marks the item in play (fault, bottleneck, throttled window).
PANEL = "#EFEFEF"
BLUE = "#D6E6F7"
GREEN = "#DDEBD5"
YELLOW = "#FBF1C9"
PINK = "#F2D4D4"
PURPLE = "#DCD3EE"
RED = "#C0504D"
INK = "#1A1A1A"
MUTED = "#555555"
LINE = "#3F3F3F"
FAINT = "#9A9A9A"
WHITE = "#FFFFFF"

W = 17.64  # full printed width, cm (6.945 in; keeps the renderer scale at or above 1)


def new() -> Figure:
    return Figure(width_cm=W)


def panel(f: Figure, x1: float, x2: float, y1: float, y2: float,
          label: str = "", fill: str = PANEL, size: float = 7.4) -> None:
    """Light subsystem panel with its label at the top-left edge."""
    f.box(x1, x2, (y1 + y2) / 2, y2 - y1, "", fill,
          color=INK, extra="arcSize=4;absoluteArcSize=1;")
    if label:
        f.text(x1 + 0.16, y1 + 0.24, label, size=size, bold=True, color=MUTED)


def _sz(size: float) -> float:
    """The renderer requires every non-empty label to be at least 7 pt."""
    return max(7.0, float(size))


def box(f: Figure, x1: float, x2: float, yc: float, h: float, label: str,
        fill: str = BLUE, *, bold: bool = False, size: float = 7.0,
        color: str = INK, rounded: bool = True, extra: str = "") -> None:
    f.box(x1, x2, yc, h, label, fill, bold=bold, size=_sz(size), color=color,
          rounded=rounded, extra=extra)


def text(f: Figure, x: float, yc: float, label: str, *, align: str = "left",
         size: float = 7.0, bold: bool = False, italic: bool = False,
         color: str = MUTED) -> None:
    f.text(x, yc, label, align=align, size=_sz(size), bold=bold, italic=italic, color=color)


def arrow(f: Figure, p1, p2, *, label: str = "", dashed: bool = False,
          color: str = LINE, width: float = 0.6, arrow_end: bool = True) -> None:
    f.line([p1, p2], label=label, dashed=dashed, arrow=arrow_end,
           color=color, width=width)


def elbow(f: Figure, pts, *, label: str = "", dashed: bool = False,
          color: str = LINE, width: float = 0.6, arrow_end: bool = True) -> None:
    f.line(pts, label=label, dashed=dashed, arrow=arrow_end, color=color, width=width)


def badge(f: Figure, x: float, y: float, n: int) -> None:
    f.badge(x, y, n, d=0.36, fill=WHITE)


def chip(f: Figure, x1: float, x2: float, yc: float, label: str,
         fill: str = WHITE, h: float = 0.58, size: float = 6.6) -> None:
    box(f, x1, x2, yc, h, label, fill, size=size, extra="arcSize=8;absoluteArcSize=1;")


def axis_h(f: Figure, x1: float, x2: float, y: float,
           label: str = "", ticks=()) -> None:
    arrow(f, (x1, y), (x2, y), color=MUTED, width=0.5)
    for x, lab in ticks:
        f.line([(x, y - 0.06), (x, y + 0.06)], arrow=False, color=MUTED, width=0.5)
        text(f, x, y + 0.22, lab, align="center", size=7.0)
    if label:
        text(f, x2, y + 0.46, label, align="right", size=7.0, italic=True)


def gantt_bar(f: Figure, x1: float, x2: float, y: float, h: float,
              label: str, fill: str = BLUE) -> None:
    box(f, x1, x2, y, h, label, fill, size=7.0,
        extra="arcSize=2;absoluteArcSize=1;")


def cell_grid(f: Figure, x1: float, y1: float, cols: int, rows: int,
              cw: float, ch: float, labels=None, fill: str = WHITE,
              highlight=None) -> None:
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c
            lab = labels[i] if labels and i < len(labels) else ""
            box(f, x1 + c * cw, x1 + (c + 1) * cw, y1 + r * ch + ch / 2, ch,
                lab, fill if i not in (highlight or ()) else YELLOW,
                size=7.0, extra="arcSize=0;absoluteArcSize=1;")


# ---------------------------------------------------------------------------
# Chapter 1
# ---------------------------------------------------------------------------

def modern_os_stack() -> Figure:
    f = new()
    layers = [
        ("Control plane", "Kubernetes scheduler · autoscalers · deployment policy", BLUE,
         "Decides where work runs and what policy applies"),
        ("User-space runtimes", "language runtimes · containers · sidecars · agents", GREEN,
         "Prepares work and pays interpretation / orchestration cost"),
        ("Kernel", "scheduler · VFS · network stack · memory management · cgroups", YELLOW,
         "Enforces resource decisions and provides isolation"),
        ("Hardware", "cores · caches · MMU · NICs · disks", PURPLE,
         "Pays the execution cost for every decision"),
    ]
    # Two flow channels in the gutters, labelled above the stack so no
    # dashed line ever crosses a panel or a word.
    text(f, 1.0, 0.28, "policy / requests \u2193", align="center", size=6.8, italic=True)
    text(f, 11.55, 0.28, "\u2191 metrics / enforcement", align="center", size=6.8, italic=True)
    y = 0.55
    for name, items, fill, note in layers:
        panel(f, 1.6, 11.0, y, y + 1.45, name, fill=fill)
        text(f, 1.95, y + 0.78, items, size=7.0)
        text(f, 17.4, y + 0.72, note, align="right", size=7.0, italic=True, color=MUTED)
        y += 1.72
    arrow(f, (1.0, 0.55), (1.0, y - 0.27), dashed=True, arrow_end=True)
    arrow(f, (11.55, y - 0.27), (11.55, 0.55), dashed=True, arrow_end=True)
    text(f, 0.2, y + 0.15, "Higher layers own decisions; lower layers pay execution cost.",
         size=7.0, italic=True)
    return f


def program_launch_path() -> Figure:
    f = new()
    lanes = [("User space", 0.35, 1.95, GREEN), ("Kernel", 2.3, 4.4, YELLOW),
             ("Device / terminal", 4.75, 6.2, PURPLE)]
    for name, y1, y2, fill in lanes:
        panel(f, 0.2, 17.5, y1, y2, "", fill=fill)
        if name.startswith("Device"):
            text(f, 0.36, y1 + 0.24, name, size=7.4, bold=True, color=MUTED)
        else:
            text(f, 17.35, y1 + 0.24, name, align="right", size=7.4, bold=True, color=MUTED)
    box(f, 0.8, 3.8, 1.15, 0.72, "Shell parses command", WHITE, size=7.0)
    box(f, 4.4, 7.2, 3.35, 0.72, "fork / clone", WHITE, size=7.0)
    box(f, 7.8, 10.6, 3.35, 0.72, "execve installs image", WHITE, size=7.0)
    box(f, 11.2, 14.4, 1.15, 0.72, "loader maps dependencies", WHITE, size=7.0)
    box(f, 15.0, 17.3, 3.35, 0.72, "write() system call", WHITE, size=7.0)
    box(f, 14.8, 17.4, 5.45, 0.66, "terminal / pipe output", WHITE, size=7.0)
    badge(f, 0.8, 0.63, 1); badge(f, 4.4, 2.83, 2); badge(f, 7.8, 2.83, 3)
    badge(f, 11.2, 0.63, 4); badge(f, 15.0, 2.83, 5); badge(f, 15.0, 4.93, 6)
    elbow(f, [(3.8, 1.15), (4.1, 1.15), (4.1, 3.35), (4.4, 3.35)])
    arrow(f, (7.2, 3.35), (7.8, 3.35))
    elbow(f, [(10.6, 3.35), (10.9, 3.35), (10.9, 1.15), (11.2, 1.15)])
    elbow(f, [(14.4, 1.15), (14.7, 1.15), (14.7, 3.35), (15.0, 3.35)])
    arrow(f, (16.15, 3.71), (16.15, 5.12))
    text(f, 15.95, 4.1, "copies bytes", align="right", size=6.8, italic=True)
    text(f, 0.55, 6.65, "The shell creates a process; execve replaces its image; write crosses back into the kernel.",
         size=7.0, italic=True)
    return f


# ---------------------------------------------------------------------------
# Chapter 2
# ---------------------------------------------------------------------------

def memory_hierarchy_pyramid() -> Figure:
    f = new()
    levels = [
        ("CPU registers", "<1 KB · <1 cycle", 2.2, PURPLE),
        ("L1 cache", "32–128 KB · ~4 cycles", 4.2, BLUE),
        ("L2 cache", "256 KB–1 MB · ~12 cycles", 6.2, GREEN),
        ("L3 cache", "8–64 MB · ~40 cycles", 8.2, YELLOW),
        ("Main memory (DRAM)", "GBs · ~200 cycles", 10.2, PINK),
        ("SSD / storage", "TBs · 10<sup>5</sup>–10<sup>6</sup> cycles", 12.2, "#E8E0D0"),
    ]
    y = 0.35
    for name, spec, w, fill in levels:
        x1 = (W - w) / 2
        box(f, x1, x1 + w, y + 0.52, 0.92, f"<b>{name}</b><br>{spec}", fill, size=6.8)
        y += 1.08
    arrow(f, (0.75, y - 0.2), (0.75, 0.25), label="smaller, faster", dashed=True)
    arrow(f, (17.05, 0.25), (17.05, y - 0.2), label="larger, slower", dashed=True)
    text(f, 0.2, y + 0.12, "Slowdowns often occur when the working set crosses one of these boundaries.",
         size=6.8, italic=True)
    return f


def row_major_memory_layout() -> Figure:
    f = new()
    text(f, 0.4, 0.45, "(a) Logical 4×4 array", bold=True, size=7.4)
    labels = [[f"A{i}{j}" for j in range(4)] for i in range(4)]
    for i in range(4):
        text(f, 0.15, 1.05 + i * 0.72, f"row {i}", align="right", size=6.2)
        for j in range(4):
            box(f, 0.5 + j * 1.15, 1.6 + j * 1.15, 1.05 + i * 0.72, 0.58,
                labels[i][j], WHITE if i else YELLOW, size=6.2,
                extra="arcSize=0;absoluteArcSize=1;")
    text(f, 0.4, 4.25, "(b) Physical memory, row-major", bold=True, size=7.4)
    flat = [f"A{i}{j}" for i in range(4) for j in range(4)]
    for k, lab in enumerate(flat):
        x = 0.5 + k * 1.02
        box(f, x, x + 0.98, 4.95, 0.62, lab, WHITE if k >= 4 else YELLOW,
            size=5.9, extra="arcSize=0;absoluteArcSize=1;")
        text(f, x + 0.49, 5.52, str(k), align="center", size=5.8)
    elbow(f, [(5.25, 2.2), (8.0, 2.2), (8.0, 4.55)])
    text(f, 5.25, 2.0, "stored row by row", size=6.8, italic=True)
    text(f, 0.5, 6.15, "Row traversal reuses fetched cache lines; column traversal jumps across lines.",
         size=6.8, italic=True)
    return f


def cache_line_fetch() -> Figure:
    f = new()
    box(f, 0.5, 3.8, 1.1, 0.9, "CPU core<br>requests byte 10", BLUE, size=7.0)
    # L1 as a panel holding the eight 8-byte groups of one 64-byte line.
    panel(f, 5.6, 12.6, 0.45, 2.0, "L1 data cache \u2014 one 64-byte line", fill=GREEN)
    for k in range(8):
        x = 5.85 + k * 0.90
        box(f, x, x + 0.86, 1.55, 0.46, f"{k*8}\u2013{k*8+7}", YELLOW if k == 1 else WHITE,
            size=6.0, extra="arcSize=0;absoluteArcSize=1;")
    panel(f, 0.5, 17.3, 3.0, 5.4, "", fill=PANEL)
    text(f, 16.6, 3.24, "Main memory (linear address space)", align="right", bold=True, size=7.4, color=MUTED)
    for k in range(6):
        x = 0.8 + k * 2.8
        lab = "Block 0<br>bytes 0\u201363" if k == 0 else f"Block {k}<br>bytes {k*64}\u2013{k*64+63}"
        box(f, x, x + 2.5, 4.15, 0.95, lab, YELLOW if k == 0 else WHITE, size=6.2)
    arrow(f, (3.8, 1.1), (5.6, 1.1))
    text(f, 4.7, 0.78, "miss", align="center", size=6.8, italic=True)
    # Request (down, x=2.0) and fetch (up, x=2.45) run as parallel lines,
    # then the fetch turns right under both boxes to enter the L1 panel.
    arrow(f, (2.0, 1.55), (2.0, 3.67))
    text(f, 2.2, 1.95, "request byte 10", size=6.8, italic=True)
    elbow(f, [(2.45, 3.67), (2.45, 2.3), (8.2, 2.3), (8.2, 2.0)])
    text(f, 5.35, 2.12, "fetch whole 64-byte line", align="center", size=6.8, italic=True)
    text(f, 0.5, 6.0, "Sequential access reuses the surrounding bytes. Strided access discards them.",
         size=6.8, italic=True)
    return f


def virtual_memory_translation() -> Figure:
    f = new()
    text(f, 0.4, 0.45, "Virtual address", bold=True, size=7.4)
    box(f, 0.5, 5.6, 1.15, 0.72, "Virtual page number", BLUE, size=6.8)
    box(f, 5.9, 8.3, 1.15, 0.72, "Page offset", GREEN, size=6.8)
    panel(f, 9.5, 17.4, 0.35, 3.3, "Page table in memory (OS-managed)", fill=PANEL)
    for r in range(3):
        box(f, 10.0, 13.6, 1.0 + r * 0.72, 0.56,
            f"entry {r}: valid \u00b7 physical page #", YELLOW if r == 0 else WHITE, size=6.6)
    # MMU lookup drops below the virtual-address boxes, then enters the
    # page-table panel under the entries: no arrow crosses a box.
    elbow(f, [(3.05, 1.51), (3.05, 2.6), (9.5, 2.6)])
    text(f, 6.3, 2.38, "MMU lookup", align="center", size=6.8, italic=True)
    text(f, 0.4, 3.75, "Physical address", bold=True, size=7.4)
    box(f, 0.5, 5.6, 4.45, 0.72, "Physical page number", YELLOW, size=6.8)
    box(f, 5.9, 8.3, 4.45, 0.72, "Page offset", GREEN, size=6.8)
    # Result: exit the panel on the right (x=16.2), run below it, drop in.
    elbow(f, [(13.6, 1.0), (16.2, 1.0), (16.2, 3.9), (3.05, 3.9), (3.05, 4.09)])
    text(f, 10.0, 3.72, "valid entry", align="center", size=6.8, italic=True)
    # Fault: its own right channel (x=17.15), parallel to the result
    # channel, so the two paths never cross.
    elbow(f, [(13.6, 2.44), (17.15, 2.44), (17.15, 5.25), (14.2, 5.25)],
          dashed=True, color=RED)
    box(f, 9.5, 14.2, 5.25, 0.7, "Kernel: fault / SIGSEGV policy", PINK, size=6.8, color=RED)
    text(f, 15.35, 2.2, "invalid or permission fault", align="center", size=6.6, italic=True, color=RED)
    text(f, 0.4, 6.35, "Translation is a hardware\u2013kernel handshake: MMU asks, page tables answer, faults invoke policy.",
         size=6.8, italic=True)
    return f


def tlb() -> Figure:
    f = new()
    box(f, 0.5, 3.4, 1.1, 0.85, "CPU / MMU", BLUE, size=7.0)
    box(f, 5.0, 8.6, 1.1, 1.15, "TLB (SRAM)<br>recent translations", GREEN, size=7.0)
    box(f, 10.4, 14.0, 1.1, 1.15, "Page table in DRAM<br>full mapping", YELLOW, size=7.0)
    box(f, 15.2, 17.4, 1.1, 1.15, "Physical memory", PURPLE, size=7.0)
    arrow(f, (3.4, 1.1), (5.0, 1.1))
    text(f, 4.2, 0.78, "hit", align="center", size=6.8, italic=True)
    arrow(f, (8.6, 1.1), (10.4, 1.1))
    text(f, 9.5, 0.78, "miss \u2192 walk", align="center", size=6.8, italic=True)
    arrow(f, (14.0, 1.1), (15.2, 1.1))
    elbow(f, [(10.4, 1.7), (8.6, 1.7)], dashed=True)
    text(f, 9.5, 2.0, "backfill entry", align="center", size=6.8, italic=True)
    box(f, 5.0, 8.6, 3.3, 0.85, "Resident page missing?<br>kernel fault path", PINK, size=6.8, color=RED)
    elbow(f, [(12.2, 1.7), (12.2, 3.3), (8.6, 3.3)], dashed=True, color=RED)
    text(f, 0.5, 4.35, "A TLB hit avoids the walk. A TLB miss pays for the walk. A missing resident page pays for I/O.",
         size=6.8, italic=True)
    return f


def minor_vs_major_fault() -> Figure:
    f = new()
    panel(f, 0.2, 17.6, 0.35, 2.75, "Minor page fault — mapping repair, no storage I/O", fill=GREEN)
    chip(f, 0.7, 4.2, 1.55, "Page already in memory")
    chip(f, 5.2, 9.2, 1.55, "Kernel creates or repairs mapping")
    chip(f, 9.8, 12.8, 1.55, "Task continues")
    arrow(f, (4.2, 1.55), (5.2, 1.55))
    arrow(f, (9.2, 1.55), (9.8, 1.55))
    panel(f, 0.2, 17.6, 3.15, 6.0, "Major page fault — page not resident", fill=PINK)
    chip(f, 0.7, 4.0, 4.1, "Page not in memory", fill=PINK)
    chip(f, 5.0, 8.2, 4.1, "Issue disk / swap I/O", fill=WHITE)
    chip(f, 9.2, 13.0, 4.1, "Deschedule task; context switch", fill=WHITE)
    chip(f, 13.6, 17.0, 4.1, "Resume after page arrives", fill=WHITE)
    arrow(f, (4.0, 4.1), (5.0, 4.1))
    arrow(f, (8.2, 4.1), (9.2, 4.1))
    arrow(f, (13.0, 4.1), (13.6, 4.1))
    text(f, 0.7, 5.25, "The task waits. Storage latency becomes user-visible latency.", size=6.6, italic=True, color=RED)
    text(f, 0.4, 6.55, "Minor faults fix mappings. Major faults wait for storage.", size=6.8, italic=True)
    return f


def cpu_pipeline_branch() -> Figure:
    f = new()
    text(f, 0.4, 0.4, "(a) Five-stage pipeline overlaps instructions", bold=True, size=7.4)
    stages = ["Fetch", "Decode", "Exec", "Mem", "Write"]
    fills = [BLUE, GREEN, YELLOW, PINK, PURPLE]
    for r in range(4):
        y = 1.0 + r * 0.62
        for c, (s, fill) in enumerate(zip(stages, fills)):
            x = 2.0 + c * 1.55 + r * 1.55
            box(f, x, x + 1.45, y, 0.48, s, fill, size=5.8,
                extra="arcSize=2;absoluteArcSize=1;")
        text(f, 0.5, y, f"I{r+1}", size=6.4)
    text(f, 2.0, 3.75, "Later instructions enter before earlier instructions finish.", size=6.5, italic=True)
    text(f, 0.4, 4.35, "(b) Branch prediction: correct prediction keeps flow; misprediction flushes", bold=True, size=7.4)
    y = 5.05
    seq = ["F", "D", "E", "M", "W", "F", "D", "E", "M", "W"]
    for c, s in enumerate(seq):
        x = 1.0 + c * 1.25
        box(f, x, x + 1.15, y, 0.5, s, GREEN if c < 5 else BLUE, size=6.0,
            extra="arcSize=2;absoluteArcSize=1;")
    text(f, 1.0, 5.65, "Correct prediction", size=6.5)
    y2 = 6.45
    for c, s in enumerate(seq[:5]):
        x = 1.0 + c * 1.25
        box(f, x, x + 1.15, y2, 0.5, s, GREEN, size=6.0,
            extra="arcSize=2;absoluteArcSize=1;")
    box(f, 7.25, 12.0, y2, 0.5, "flush speculative work", PINK, size=6.2, color=RED)
    box(f, 12.4, 14.4, y2, 0.5, "re-fetch", WHITE, size=6.2)
    # Red underline below the flush bar only; an arrow through its label
    # was illegible.
    f.line([(7.25, y2 + 0.32), (12.0, y2 + 0.32)], arrow=False, color=RED, width=0.8)
    text(f, 1.0, 7.1, "Misprediction penalty: ~15–20 wasted cycles.", size=6.6, italic=True, color=RED)
    return f

# ---------------------------------------------------------------------------
# Chapter 3
# ---------------------------------------------------------------------------

def tail_amplification() -> Figure:
    f = new()
    box(f, 0.5, 4.0, 1.2, 0.9, "One page load<br>user-facing request", BLUE, size=7.0)
    panel(f, 5.2, 17.4, 0.35, 7.0, "100 backend calls", fill=PANEL)
    slow = {7, 23, 61, 84, 96}
    for i in range(100):
        r, c = divmod(i, 10)
        x = 5.7 + c * 1.12
        y = 1.0 + r * 0.62
        fill = PINK if i in slow else GREEN
        box(f, x, x + 0.95, y, 0.46, "", fill, size=5.0,
            extra="arcSize=2;absoluteArcSize=1;")
    elbow(f, [(4.0, 1.2), (4.8, 1.2), (4.8, 2.4), (5.2, 2.4)])
    text(f, 5.7, 7.4, "Green: fast path.  Pink: rare slow calls (~1% here).", size=6.6)
    box(f, 0.5, 8.6, 8.55, 1.0,
        "P(at least one slow call)<br>= 1 − 0.99<sup>100</sup> ≈ 0.63", YELLOW, size=7.0)
    text(f, 9.2, 8.55, "A dependency can be slow rarely and still dominate the page load.",
         size=6.8, italic=True)
    return f


def latency_distribution_percentiles() -> Figure:
    f = new()
    panel(f, 0.4, 17.4, 0.35, 7.15, "", fill=WHITE)
    text(f, 0.6, 0.55, "Illustrative long-tail latency distribution", bold=True, size=7.4)
    axis_h(f, 1.4, 16.4, 5.2, "latency (ms)", [(2.0, "0"), (5.0, "5"), (8.0, "50"), (11.5, "200"), (15.0, "500")])
    arrow(f, (1.4, 5.2), (1.4, 1.1), color=MUTED, width=0.5)
    text(f, 1.4, 0.95, "requests", align="center", size=6.6, italic=True)
    bars = [(1.7, 0.65, 3.5), (2.45, 0.55, 2.4), (3.1, 0.45, 1.3), (3.65, 0.35, 0.7),
            (8.0, 0.28, 0.45), (11.5, 0.22, 0.3), (15.0, 0.18, 0.18)]
    for x, w, h in bars:
        box(f, x, x + w, 5.2 - h / 2, h, "", BLUE, size=5.0,
            extra="arcSize=0;absoluteArcSize=1;")
    # Percentile labels sit below the axis, staggered so p50 and mean
    # (1.1 cm apart) never collide. Dashed leaders stop above the bars.
    marks = [(5.0, "p50 = 5 ms", GREEN, 5.95), (6.1, "mean = 15 ms", YELLOW, 6.45),
             (8.0, "p95 = 50 ms", PINK, 5.95), (11.5, "p99 = 200 ms", RED, 5.95),
             (15.0, "p99.9 = 500 ms", RED, 5.95)]
    for x, lab, color, ly in marks:
        f.line([(x, 5.2), (x, 1.4)], dashed=True, arrow=False, color=color, width=0.6)
        text(f, x, ly, lab, align="center", size=6.6, color=INK if color != RED else RED)
    text(f, 1.4, 6.95, "The median looks healthy. The mean is already misleading. The tail reveals user-facing risk.",
         size=6.8, italic=True)
    return f


def os_queues_tail_latency() -> Figure:
    f = new()
    text(f, 0.4, 0.45, "Request lifecycle: total latency = execution + queue wait", bold=True, size=7.4)
    rows = [
        ("CPU runqueue", "ready to run, waiting for CPU", 1.25),
        ("Disk I/O queue", "waiting for storage service", 2.35),
        ("Socket buffers", "waiting before user code sees it", 3.45),
        ("Lock / futex wait", "waiting on another thread", 4.55),
    ]
    x = 1.0
    for name, sub, y in rows:
        text(f, 0.5, y, name, size=6.6, bold=True)
        text(f, 4.4, y, sub, size=6.2, italic=True)
    # Alternating execution and wait segments.
    segs = [(1.0, 2.0, "exec", GREEN), (2.0, 3.4, "queue", PINK),
            (3.4, 4.5, "exec", GREEN), (4.5, 6.4, "queue", PINK),
            (6.4, 7.4, "exec", GREEN), (7.4, 9.5, "queue", PINK),
            (9.5, 10.4, "exec", GREEN), (10.4, 12.8, "queue", PINK),
            (12.8, 13.7, "exec", GREEN), (13.7, 16.4, "queue", PINK)]
    for x1, x2, lab, fill in segs:
        gantt_bar(f, x1, x2, 5.75, 0.5, lab, fill)
    axis_h(f, 1.0, 16.6, 6.45, "time", [(1.0, "arrive"), (16.6, "complete")])
    text(f, 1.0, 7.1, "Most of the slow path is usually waiting, not processing. Each OS queue is a tail-latency source.",
         size=6.8, italic=True)
    return f


def evidence_chain() -> Figure:
    f = new()
    box(f, 5.2, 12.4, 0.9, 0.8, "Symptom<br>p99 rises from 20 ms to 500 ms", PINK, size=7.0)
    box(f, 5.2, 12.4, 2.15, 0.8, "Hypotheses<br>memory pressure? CPU saturation?", YELLOW, size=7.0)
    box(f, 0.5, 5.4, 3.7, 0.9, "Signal 1<br>memory.current high near max", GREEN, size=7.0)
    box(f, 6.3, 11.3, 3.7, 0.9, "Signal 2<br>pgmajfault spike above baseline", GREEN, size=7.0)
    box(f, 12.2, 17.2, 3.7, 0.9, "Exclusion check<br>vmstat r and disk queue near baseline", PURPLE, size=7.0)
    box(f, 5.2, 12.4, 5.15, 0.8, "Diagnosis<br>memory-pressure fault path", BLUE, size=7.0)
    box(f, 5.2, 12.4, 6.35, 0.8, "Mitigation<br>raise limit; verify p99", WHITE, size=7.0)
    arrow(f, (8.8, 1.3), (8.8, 1.75))
    elbow(f, [(8.8, 2.55), (8.8, 3.0), (2.95, 3.0), (2.95, 3.25)])
    elbow(f, [(8.8, 2.55), (8.8, 3.25)])
    elbow(f, [(8.8, 2.55), (8.8, 3.0), (14.7, 3.0), (14.7, 3.25)])
    elbow(f, [(2.95, 4.15), (2.95, 4.6), (8.8, 4.6), (8.8, 4.75)])
    elbow(f, [(8.8, 4.15), (8.8, 4.75)])
    elbow(f, [(14.7, 4.15), (14.7, 4.6), (8.8, 4.6)], dashed=True)
    arrow(f, (8.8, 5.55), (8.8, 5.95))
    text(f, 0.5, 7.15, "Two supporting signals plus one exclusion check turn a plausible story into a defensible one.",
         size=7.0, italic=True)
    return f


def avg_cpu_vs_p99_incident() -> Figure:
    f = new()
    panel(f, 0.4, 17.4, 0.35, 3.25, "Average CPU (%)", fill=WHITE)
    panel(f, 0.4, 17.4, 3.65, 6.55, "p99 latency (ms)", fill=WHITE)
    # Top panel: CPU 55 -> 70, alarm 80.
    f.line([(1.2, 2.35), (6.0, 2.35), (7.0, 1.95), (16.6, 1.95)], arrow=False, color=LINE, width=1.0)
    f.line([(1.2, 1.35), (16.6, 1.35)], dashed=True, arrow=False, color=FAINT, width=0.5)
    text(f, 16.5, 1.05, "alarm threshold 80%", align="right", size=6.6, italic=True)
    text(f, 1.4, 2.75, "≈55%", size=6.4, bold=True, color=INK)
    text(f, 16.4, 2.35, "≈70%", align="right", size=6.4, bold=True, color=INK)
    # Bottom panel: p99 8 -> 120 with variance.
    pts = [(1.2, 5.9)]
    for i in range(1, 31):
        x = 1.2 + i * 0.51
        if i < 10:
            y = 5.9
        elif i < 14:
            y = 5.9 - (i - 9) * 0.55
        else:
            y = 4.1 + (0.55 if i % 3 == 0 else -0.35 if i % 3 == 1 else 0.1)
        pts.append((x, y))
    f.line(pts, arrow=False, color=RED, width=0.8)
    f.line([(1.2, 4.9), (16.6, 4.9)], dashed=True, arrow=False, color=FAINT, width=0.5)
    text(f, 16.5, 5.35, "SLO p99 = 50 ms", align="right", size=6.6, italic=True)
    text(f, 1.4, 6.2, "≈8 ms", size=6.4, bold=True, color=INK)
    text(f, 1.4, 4.45, "≈120 ms, heavy variance", size=7.0, bold=True, color=RED)
    f.line([(7.0, 0.55), (7.0, 6.35)], dashed=True, arrow=False, color=INK, width=0.6)
    text(f, 7.2, 0.75, "log-compaction batch starts", size=6.2, italic=True)
    axis_h(f, 1.2, 16.6, 6.95, "time relative to batch start (min)",
           [(1.2, "-10"), (7.0, "0"), (16.6, "+30")])
    return f


# ---------------------------------------------------------------------------
# Chapter 4
# ---------------------------------------------------------------------------

def task_state_timeline() -> Figure:
    f = new()
    box(f, 0.6, 4.2, 1.3, 0.95, "SLEEPING<br>waiting for event", PURPLE, size=7.0)
    box(f, 6.4, 10.6, 1.3, 0.95, "RUNNABLE<br>on runqueue, waiting", YELLOW, size=7.0)
    box(f, 12.8, 17.0, 1.3, 0.95, "RUNNING<br>on CPU", GREEN, size=7.0)
    arrow(f, (4.2, 1.3), (6.4, 1.3), label="wakeup")
    arrow(f, (10.6, 1.3), (12.8, 1.3), label="context switch")
    text(f, 5.3, 0.65, "sched_wakeup", size=6.4, italic=True)
    text(f, 11.7, 0.65, "sched_switch", size=6.4, italic=True)
    f.line([(6.4, 2.35), (12.8, 2.35)], arrow=False, color=RED, width=0.8)
    text(f, 9.6, 2.75, "scheduling latency = t(RUNNING) − t(RUNNABLE)", align="center", size=6.8, color=RED)
    text(f, 0.6, 3.35, "Chapter 5 measures this interval directly with eBPF.", size=6.8, italic=True)
    return f


def _fifo_sjf_panel(f: Figure, y0: float, title: str, order: list[int]) -> None:
    """One CPU lane: bars run end-to-end in execution order."""
    text(f, 0.5, y0, title, bold=True, size=7.2)
    x = 2.2
    for task in order:
        w = 6.8 if task == 1 else 1.15
        gantt_bar(f, x, x + w, y0 + 0.75, 0.42, f"T{task}", PINK if task == 1 else GREEN)
        x += w + 0.12
    axis_h(f, 2.2, x - 0.12, y0 + 1.55, "time")


def bad_fifo() -> Figure:
    f = new()
    _fifo_sjf_panel(f, 0.35, "(a) FIFO: one long task delays everyone (convoy effect)", [1, 2, 3, 4, 5])
    _fifo_sjf_panel(f, 2.5, "(b) SJF: short tasks first, long task last", [2, 3, 4, 5, 1])
    text(f, 0.5, 4.75, "SJF minimizes average wait, but only if job lengths are known in advance.",
         size=6.8, italic=True)
    return f


def bad_fifo_rr() -> Figure:
    f = new()
    text(f, 0.5, 0.35, "(a) Round Robin, 1 ms slice: quick access, many context switches", bold=True, size=7.2)
    x = 2.2
    for i in range(10):
        gantt_bar(f, x, x + 0.55, 1.1, 0.36, f"T{(i % 4) + 1}", GREEN if i % 4 else BLUE)
        x += 0.55 + 0.08
    axis_h(f, 2.2, x - 0.08, 1.85, "")
    text(f, 2.2, 2.45, "Every task gets the CPU quickly; switch overhead grows.", size=6.4, italic=True)
    text(f, 0.5, 3.05, "(b) Round Robin, 100 ms slice: fewer switches, short tasks wait", bold=True, size=7.2)
    gantt_bar(f, 2.2, 6.0, 3.8, 0.42, "T1 long", BLUE)
    gantt_bar(f, 6.2, 7.1, 3.8, 0.42, "T2", GREEN)
    gantt_bar(f, 7.3, 8.2, 3.8, 0.42, "T3", GREEN)
    gantt_bar(f, 8.4, 9.3, 3.8, 0.42, "T4", GREEN)
    gantt_bar(f, 9.5, 13.5, 3.8, 0.42, "T1 continues", BLUE)
    axis_h(f, 2.2, 13.5, 4.55, "time")
    text(f, 0.5, 5.2, "Long slices amortize switch cost but converge toward FIFO behavior for short tasks.",
         size=6.8, italic=True)
    return f


def mlfq() -> Figure:
    f = new()
    text(f, 0.4, 0.4, "Four priority levels; new and I/O-bound tasks start at the top", bold=True, size=7.4)
    levels = [(1, "10 ms", 1.1), (2, "20 ms", 2.2), (3, "40 ms", 3.3), (4, "80 ms", 4.4)]
    for n, quantum, y in levels:
        text(f, 0.6, y, f"Priority {n}", size=6.8, bold=True)
        text(f, 3.2, y, f"slice {quantum}", size=6.4)
        panel(f, 5.0, 12.2, y - 0.34, y + 0.34, "", fill=WHITE)
        for k in range(4):
            box(f, 5.3 + k * 1.6, 6.7 + k * 1.6, y, 0.5, "", BLUE if n == 1 else GREEN if n == 2 else YELLOW if n == 3 else PURPLE,
                size=5.0, extra="arcSize=2;absoluteArcSize=1;")
    arrow(f, (13.0, 1.1), (13.0, 4.4), label="exhausts quantum → drop", dashed=True)
    elbow(f, [(14.4, 4.4), (15.6, 4.4), (15.6, 1.1)], label="yields quickly → stay high", dashed=True)
    text(f, 0.5, 5.25, "CPU-hungry tasks sink; interactive tasks stay high. Classification happens automatically.",
         size=6.8, italic=True)
    return f


def workload_mixture() -> Figure:
    f = new()
    text(f, 0.4, 0.4, "Mixed workload: short I/O-bound bursts between CPU-bound quanta", bold=True, size=7.4)
    rows = [("I/O-bound task", 1.15), ("CPU-bound task A", 2.25), ("CPU-bound task B", 3.35)]
    for name, y in rows:
        text(f, 0.5, y, name, size=6.6, bold=True)
    # I/O-bound: short CPU bursts separated by waits.
    for k in range(5):
        x = 4.4 + k * 2.5
        gantt_bar(f, x, x + 0.75, 1.15, 0.42, "CPU", GREEN)
        gantt_bar(f, x + 0.85, x + 2.15, 1.15, 0.42, "I/O wait", PURPLE)
    gantt_bar(f, 4.4, 16.4, 2.25, 0.42, "full quantum", BLUE)
    gantt_bar(f, 4.4, 16.4, 3.35, 0.42, "full quantum", YELLOW)
    axis_h(f, 4.4, 16.6, 4.25, "time")
    text(f, 0.5, 4.95, "A good scheduler gives the I/O-bound task quick access on wakeup, then fills the gap with CPU-bound work.",
         size=6.8, italic=True)
    return f


def one_cpu_one_runqueue() -> Figure:
    f = new()
    panel(f, 0.5, 5.0, 0.5, 3.3, "CPU 0", fill=BLUE)
    box(f, 1.2, 4.5, 1.9, 1.0, "running: task X", WHITE, size=7.2, bold=True)
    panel(f, 7.6, 17.4, 0.5, 3.3, "Runqueue (RUNNABLE, waiting)", fill=YELLOW)
    for k, t in enumerate(["A", "B", "C", "…"]):
        box(f, 8.4 + k * 2.2, 10.2 + k * 2.2, 1.9, 0.8, t, WHITE, size=7.0)
    arrow(f, (5.0, 1.9), (7.6, 1.9))
    text(f, 6.3, 1.55, "context switch", align="center", size=6.6, italic=True)
    text(f, 0.5, 4.0, "RUNNABLE is not running. Each CPU has its own runqueue; load balancing migrates tasks between them.",
         size=6.8, italic=True)
    return f


# ---------------------------------------------------------------------------
# Chapter 5
# ---------------------------------------------------------------------------

def cfs_structs() -> Figure:
    f = new()
    panel(f, 0.4, 8.2, 0.4, 5.4, "Per-CPU rq", fill=PANEL)
    box(f, 1.0, 4.0, 1.25, 0.72, "struct rq<br>per-CPU runqueue", WHITE, size=6.6)
    box(f, 1.0, 4.0, 2.45, 0.72, "current / next_running", WHITE, size=6.4)
    panel(f, 9.0, 17.4, 0.4, 5.4, "cfs_rq: red-black tree ordered by vruntime", fill=GREEN)
    # Simple tree: root 12, children 9 and 15, leftmost 6.
    nodes = [("12", 13.0, 1.35, WHITE), ("9", 10.4, 2.55, WHITE), ("15", 15.6, 2.55, WHITE),
             ("6", 9.65, 3.75, YELLOW), ("11", 11.8, 3.75, WHITE), ("14", 14.8, 3.75, WHITE), ("17", 16.4, 3.75, WHITE)]
    pos = {lab: (x, y) for lab, x, y, _ in nodes}
    for lab, x, y, fill in nodes:
        box(f, x - 0.55, x + 0.55, y, 0.55, f"se {lab}", fill, size=6.2)
    def _edge(a, b):
        # From the parent's bottom edge to the child's top edge, never
        # through a node box or its label.
        arrow(f, (pos[a][0], pos[a][1] + 0.28), (pos[b][0], pos[b][1] - 0.28),
              arrow_end=False, color=LINE)
    _edge("12", "9"); _edge("12", "15"); _edge("9", "6"); _edge("9", "11")
    _edge("15", "14"); _edge("15", "17")
    arrow(f, (4.0, 1.25), (9.0, 1.25))
    text(f, 6.5, 1.02, "rq \u2192 cfs_rq", align="center", size=6.6, italic=True)
    text(f, 9.6, 4.65, "leftmost node = smallest vruntime<br>= most under-served \u2192 next to run", size=6.6, bold=True)
    text(f, 0.5, 6.0, "Insertion, removal and selection are O(log n). The tree keeps the next choice cheap.",
         size=6.8, italic=True)
    return f


def vruntime_eligible_deadline() -> Figure:
    f = new()
    panel(f, 0.4, 17.4, 0.4, 4.6, "Eligible set: tasks that have not been over-served", fill=GREEN)
    tasks = [
        ("Task A", "vruntime 15 (well-served)", "deadline late", 1.25, PINK, False),
        ("Task C", "vruntime 9", "deadline later", 2.15, BLUE, True),
        ("Task B", "vruntime 6 (just woke)", "earliest deadline", 3.05, YELLOW, True),
    ]
    for name, vr, dl, y, fill, eligible in tasks:
        box(f, 1.0, 6.0, y, 0.62, f"<b>{name}</b> \u00b7 {vr}", fill, size=7.0)
        text(f, 6.3, y, dl, size=7.0)
        if eligible:
            text(f, 9.6, y, "eligible", size=7.0, bold=True, color=INK)
        else:
            text(f, 9.6, y, "excluded", size=7.0, color=RED)
    box(f, 11.3, 15.1, 3.05, 0.62, "Run Task B", WHITE, size=7.0, bold=True)
    # Pick arrow runs below the row, from Task B to the Run box, so it
    # never crosses the deadline / eligible columns.
    elbow(f, [(3.5, 3.36), (3.5, 4.05), (13.2, 4.05), (13.2, 3.36)])
    text(f, 8.35, 3.82, "pick next", align="center", size=6.8, italic=True)
    text(f, 0.5, 5.1, "EEVDF adds deadlines: among eligible tasks, the earliest virtual deadline runs next.",
         size=6.8, italic=True)
    return f


def sched_class_chain() -> Figure:
    f = new()
    classes = [("SCHED_DEADLINE", "Deadline", PURPLE), ("SCHED_FIFO / SCHED_RR", "Realtime", PINK),
               ("CFS / EEVDF", "Fair", BLUE), ("SCHED_IDLE", "Idle", GREEN)]
    x = 0.8
    for name, short, fill in classes:
        box(f, x, x + 3.7, 1.4, 1.0, f"<b>{short}</b><br>{name}", fill, size=7.0)
        if short != "Idle":
            arrow(f, (x + 3.7, 1.4), (x + 4.35, 1.4))
        x += 4.35
    text(f, 0.8, 2.55, "pick_next_task walks classes in strict priority order; the first class with a runnable task wins.",
         size=6.8)
    text(f, 0.8, 3.25, "Deadline and Realtime preempt Fair. Almost all user-space work lives in the Fair class.",
         size=6.8, italic=True)
    return f


def ebpf_latency_recipe() -> Figure:
    f = new()
    panel(f, 0.4, 8.4, 0.4, 5.6, "Kernel: eBPF programs + maps", fill=YELLOW)
    box(f, 1.0, 4.0, 1.35, 0.8, "Event 1<br>sched_wakeup", PINK, size=6.6)
    box(f, 5.0, 8.0, 1.35, 0.8, "Event 2<br>sched_switch", BLUE, size=6.6)
    box(f, 1.0, 4.0, 2.75, 0.8, "BPF map<br>@ts[pid] = nsecs", WHITE, size=6.4)
    box(f, 5.0, 8.0, 2.75, 0.8, "compute delta<br>= nsecs − @ts", WHITE, size=6.4)
    box(f, 2.8, 6.6, 4.15, 0.8, "In-kernel histogram<br>@[lat] = hist(delta)", GREEN, size=6.4)
    arrow(f, (4.0, 1.35), (5.0, 1.35))
    text(f, 4.5, 1.85, "same pid", align="center", size=6.6, italic=True)
    elbow(f, [(2.5, 1.75), (2.5, 2.35)])
    elbow(f, [(6.5, 1.75), (6.5, 2.35)])
    arrow(f, (4.0, 2.75), (5.0, 2.75))
    elbow(f, [(6.5, 3.15), (6.5, 4.15), (6.6, 4.15)])
    panel(f, 9.4, 17.4, 0.4, 5.6, "User space", fill=PANEL)
    box(f, 10.0, 14.0, 4.15, 0.8, "Read aggregates<br>percentiles / CSV", WHITE, size=6.6)
    arrow(f, (8.4, 4.15), (10.0, 4.15))
    text(f, 9.2, 3.82, "read map", align="center", size=6.6, italic=True)
    text(f, 9.4, 1.6, "No per-event streaming: events update", size=6.6, italic=True)
    text(f, 9.4, 2.05, "kernel state; user space reads the result.", size=6.6, italic=True)
    return f


# ---------------------------------------------------------------------------
# Chapter 6
# ---------------------------------------------------------------------------

def container_is_process() -> Figure:
    f = new()
    panel(f, 0.5, 8.4, 0.5, 3.4, "Container A = ordinary process", fill=BLUE)
    box(f, 1.2, 4.2, 1.35, 0.72, "PID 1<br>app / init", WHITE, size=6.4)
    box(f, 4.8, 7.8, 1.35, 0.72, "Namespaces<br>restrict what it sees", GREEN, size=6.2)
    box(f, 1.2, 7.8, 2.55, 0.72, "cgroup membership<br>limits what it can use", YELLOW, size=6.2)
    panel(f, 9.4, 17.4, 0.5, 3.4, "Container B = ordinary process", fill=BLUE)
    box(f, 10.1, 13.1, 1.35, 0.72, "PID 1<br>app / init", WHITE, size=6.4)
    box(f, 13.7, 16.9, 1.35, 0.72, "Different namespace view", GREEN, size=6.2)
    box(f, 10.1, 16.9, 2.55, 0.72, "Different cgroup budget", YELLOW, size=6.2)
    panel(f, 0.5, 17.4, 4.0, 5.5, "Linux kernel (shared)", fill=PANEL)
    text(f, 1.0, 4.75, "scheduler · VFS · TCP/IP · memory manager · syscalls", size=6.8)
    arrow(f, (4.5, 3.4), (4.5, 4.0), dashed=True)
    arrow(f, (13.5, 3.4), (13.5, 4.0), dashed=True)
    text(f, 0.5, 6.1, "There is no “container” kernel object: isolation is built from process mechanisms.",
         size=6.8, italic=True)
    return f


def process_pointers() -> Figure:
    f = new()
    panel(f, 0.5, 5.6, 0.5, 5.6, "task_struct", fill=BLUE)
    box(f, 1.1, 5.0, 1.35, 0.62, "nsproxy *", WHITE, size=6.6)
    box(f, 1.1, 5.0, 2.45, 0.62, "cred *", WHITE, size=6.6)
    box(f, 1.1, 5.0, 3.55, 0.62, "cgroups *", WHITE, size=6.6)
    panel(f, 7.2, 17.4, 0.5, 2.1, "Namespace objects", fill=GREEN)
    text(f, 7.6, 1.3, "pid \u00b7 net \u00b7 mnt \u00b7 uts \u00b7 ipc \u2026", size=6.4)
    panel(f, 7.2, 17.4, 2.4, 3.6, "Credentials", fill=YELLOW)
    text(f, 7.6, 3.0, "UID \u00b7 GID \u00b7 capabilities", size=6.4)
    panel(f, 7.2, 17.4, 3.9, 5.6, "Cgroup subsystems", fill=PURPLE)
    text(f, 7.6, 4.75, "cpu \u00b7 memory \u00b7 io \u00b7 pids \u2026", size=6.4)
    # Orthogonal elbows through the gutter; labels sit above the runs.
    elbow(f, [(5.0, 1.35), (6.1, 1.35), (6.1, 1.3), (7.2, 1.3)])
    text(f, 6.1, 1.08, "namespaces", align="center", size=6.4, italic=True)
    elbow(f, [(5.0, 2.45), (6.1, 2.45), (6.1, 3.0), (7.2, 3.0)])
    text(f, 6.1, 2.22, "identity", align="center", size=6.4, italic=True)
    elbow(f, [(5.0, 3.55), (6.1, 3.55), (6.1, 4.75), (7.2, 4.75)])
    text(f, 6.1, 3.32, "budget", align="center", size=6.4, italic=True)
    text(f, 0.5, 6.3, "Docker, Kubernetes and Podman arrange the runtime differently,",
         size=7.0)
    text(f, 0.5, 6.7, "but the kernel sees the same three pointers.", size=7.0, italic=True)
    return f


def overlayfs_layers() -> Figure:
    f = new()
    layers = [("upperdir — container writes", YELLOW, 0.7),
              ("lowerdir — app layer 2 (read-only)", WHITE, 1.6),
              ("lowerdir — app layer 1 (read-only)", WHITE, 2.5),
              ("lowerdir — base layer (read-only)", WHITE, 3.4)]
    for lab, fill, y in layers:
        box(f, 1.0, 8.4, y, 0.68, lab, fill, size=6.5)
    text(f, 9.0, 2.05, "OverlayFS merges them into one view", size=7.0, bold=True)
    box(f, 9.0, 13.4, 3.05, 0.85, "merged mount<br>single unified filesystem", BLUE, size=6.8)
    for y in [0.7, 1.6, 2.5, 3.4]:
        elbow(f, [(8.4, y), (8.7, y), (8.7, 3.05), (9.0, 3.05)], arrow_end=False, color=FAINT)
    text(f, 1.0, 4.45, "Writes copy the whole file into the upper layer (copy-up). Reads fall through to the first layer that has the file.",
         size=6.6, italic=True)
    return f


def container_create_timeline() -> Figure:
    f = new()
    panel(f, 0.4, 17.4, 0.4, 2.7, "Parent (runtime)", fill=BLUE)
    steps = [("clone with CLONE_NEW* flags", 1.0, 4.8), ("write UID map", 5.2, 7.6),
             ("write cgroup limits", 8.0, 10.8), ("move child into cgroup", 11.2, 15.0)]
    for idx, (lab, x1, x2) in enumerate(steps):
        chip(f, x1, x2, 1.55, lab, WHITE, h=0.66, size=7.0)
        if idx < len(steps) - 1:
            arrow(f, (x2, 1.55), (x2 + 0.25, 1.55))
    panel(f, 0.4, 17.4, 3.2, 5.9, "Child (container init becomes PID 1)", fill=GREEN)
    child = [("setns / unshare", 1.2, 3.8), ("pivot_root", 4.4, 6.6),
             ("mount /proc", 7.2, 9.6), ("exec user command", 10.2, 13.6)]
    for idx, (lab, x1, x2) in enumerate(child):
        chip(f, x1, x2, 4.35, lab, WHITE, h=0.66, size=7.0)
        if idx < len(child) - 1:
            arrow(f, (x2, 4.35), (x2 + 0.25, 4.35))
    arrow(f, (2.9, 2.7), (2.9, 3.2))
    text(f, 3.1, 2.95, "child starts", size=6.6, italic=True)
    text(f, 0.5, 6.45, "The whole sequence is ordinary syscalls: no hypervisor and no special kernel module.",
         size=6.8, italic=True)
    return f


# ---------------------------------------------------------------------------
# Chapter 7
# ---------------------------------------------------------------------------

def qos_cgroup_mapping() -> Figure:
    f = new()
    panel(f, 0.4, 5.4, 0.5, 4.8, "Pod spec (YAML)", fill=BLUE)
    text(f, 0.9, 1.35, "requests: cpu 500m<br>requests: memory 256Mi", size=6.2)
    text(f, 0.9, 2.55, "limits: cpu 1000m<br>limits: memory 512Mi", size=6.2)
    text(f, 0.9, 3.75, "QoS class: Burstable", size=6.2)
    panel(f, 6.2, 11.2, 0.5, 4.8, "kubelet translates", fill=PANEL)
    text(f, 6.7, 1.35, "writes cgroup v2 files<br>under /sys/fs/cgroup/…", size=6.4)
    text(f, 6.7, 2.8, "cpu.max = \"100000 100000\"<br>memory.max = 536870912", size=6.2)
    panel(f, 12.0, 17.4, 0.5, 4.8, "Linux enforces", fill=GREEN)
    text(f, 12.5, 1.35, "CFS bandwidth control<br>memory accounting / reclaim", size=6.4)
    text(f, 12.5, 2.8, "kernel mechanisms do the actual work", size=6.4, italic=True)
    arrow(f, (5.4, 2.6), (6.2, 2.6))
    arrow(f, (11.2, 2.6), (12.0, 2.6))
    text(f, 0.5, 5.45, "Kubernetes decides, kubelet translates, Linux enforces.", size=7.0, bold=True)
    return f


def cfs_throttling_timeline() -> Figure:
    f = new()
    text(f, 0.4, 0.4, "Pod with limits.cpu: \"500m\" → cpu.max 50000 / 100000", bold=True, size=7.4)
    text(f, 0.5, 1.0, "Period 1 (100 ms)", size=6.6, bold=True)
    gantt_bar(f, 1.0, 5.8, 1.75, 0.62, "RUNNING 50 ms", GREEN)
    gantt_bar(f, 5.9, 10.7, 1.75, 0.62, "THROTTLED 50 ms", PINK)
    text(f, 0.5, 3.0, "Period 2 (100 ms)", size=6.6, bold=True)
    gantt_bar(f, 1.0, 5.8, 3.75, 0.62, "RUNNING 50 ms", GREEN)
    gantt_bar(f, 5.9, 10.7, 3.75, 0.62, "THROTTLED 50 ms", PINK)
    box(f, 12.0, 17.2, 2.75, 1.1, "Request arrives during throttled window:<br>waits until the next period", PINK, size=6.6, color=RED)
    elbow(f, [(8.3, 2.1), (11.0, 2.1), (11.0, 2.75), (12.0, 2.75)], dashed=True, color=RED)
    axis_h(f, 1.0, 10.7, 4.75, "time (ms)", [(1.0, "0"), (5.8, "50"), (10.7, "100")])
    text(f, 0.5, 5.45, "Exhausting the quota stops the cgroup hard. This is a classic tail-latency source.",
         size=6.8, italic=True, color=RED)
    return f


# ---------------------------------------------------------------------------
# Chapter 8
# ---------------------------------------------------------------------------

def raft_state_machine() -> Figure:
    f = new()
    states = [("Follower", "passive; accepts AppendEntries", BLUE, 0.2, 4.2),
              ("Candidate", "requests votes; increments term", YELLOW, 6.0, 10.0),
              ("Leader", "handles client writes; replicates log", GREEN, 11.8, 15.8)]
    for name, sub, fill, x1, x2 in states:
        box(f, x1, x2, 2.2, 1.15, f"<b>{name}</b><br>{sub}", fill, size=6.6)
    # Forward arrows run only in the gaps between boxes.
    arrow(f, (4.2, 2.2), (6.0, 2.2))
    text(f, 5.1, 1.88, "election timeout", align="center", size=6.6, italic=True)
    arrow(f, (10.0, 2.2), (11.8, 2.2))
    text(f, 10.9, 1.88, "majority vote", align="center", size=6.6, italic=True)
    # Demote channel above the row: spurs from Candidate and Leader (no
    # arrowheads), one arrowhead dropping into Follower.
    elbow(f, [(13.8, 1.62), (13.8, 0.7), (2.2, 0.7), (2.2, 1.62)], dashed=True, color=RED)
    elbow(f, [(8.0, 1.62), (8.0, 0.7)], dashed=True, color=RED, arrow_end=False)
    text(f, 8.0, 0.38, "discover higher term \u2192 Follower", align="center", size=6.6, italic=True)
    # Split vote: dashed loop below the row, from Candidate to Follower.
    elbow(f, [(8.0, 2.78), (8.0, 3.6), (2.2, 3.6), (2.2, 2.78)], dashed=True)
    text(f, 5.1, 3.88, "split vote \u2192 new election", align="center", size=6.6, italic=True)
    text(f, 0.5, 4.5, "Every node starts as Follower. A randomized election timeout breaks ties; a higher term always demotes.",
         size=6.8, italic=True)
    return f


def etcd_write_path() -> Figure:
    f = new()
    box(f, 0.5, 3.0, 1.2, 0.75, "Client<br>gRPC Put", BLUE, size=6.8)
    panel(f, 3.8, 12.4, 0.35, 6.4, "Leader (node 1)", fill=GREEN)
    steps = [("1 append to in-memory Raft log", 1.1), ("2 fsync WAL (~1\u20134 ms)", 2.0),
             ("3 AppendEntries to followers", 2.9), ("4 majority ack \u2192 COMMITTED", 3.8),
             ("5 apply to bbolt", 4.7)]
    for lab, y in steps:
        chip(f, 4.3, 9.2, y, lab, WHITE, h=0.62, size=6.2)
    panel(f, 13.2, 17.4, 1.2, 4.2, "Followers", fill=PURPLE)
    text(f, 13.7, 2.0, "fsync WAL in parallel<br>ack to leader", size=6.4)
    arrow(f, (3.0, 1.2), (4.3, 1.1))
    arrow(f, (9.2, 2.9), (13.2, 2.9), dashed=True)
    arrow(f, (13.2, 3.8), (9.2, 3.8))
    text(f, 11.2, 3.55, "acks", align="center", size=6.6, italic=True)
    box(f, 4.3, 9.2, 5.6, 0.62, "6 reply to client", WHITE, size=6.4)
    arrow(f, (6.75, 5.05), (6.75, 5.25))
    text(f, 13.2, 4.8, "Dominant cost: WAL fsync.<br>Total per write: ~2\u201310 ms (illustrative).", size=6.4, italic=True)
    return f


def kubernetes_architecture() -> Figure:
    f = new()
    box(f, 0.5, 3.2, 1.15, 0.7, "User / kubectl", BLUE, size=6.8)
    panel(f, 4.6, 11.4, 0.35, 5.6, "Control plane", fill=PANEL)
    comps = [("API server — only component that talks to etcd", 1.15),
             ("Scheduler — places Pods", 2.2), ("Controller-manager — reconciles", 3.25),
             ("etcd — durable consistent store", 4.3)]
    for lab, y in comps:
        chip(f, 5.2, 11.0, y, lab, WHITE, h=0.66, size=6.2)
    panel(f, 12.2, 17.4, 0.35, 5.6, "Worker node", fill=GREEN)
    chip(f, 12.8, 16.8, 1.15, "kubelet — enforces via cgroup v2", WHITE, h=0.62, size=6.0)
    chip(f, 12.8, 16.8, 2.1, "kube-proxy — service networking", WHITE, h=0.62, size=6.0)
    for k in range(3):
        box(f, 12.8 + k * 1.45, 14.0 + k * 1.45, 3.35, 0.72, f"Pod {k+1}", YELLOW, size=6.0)
    text(f, 12.8, 4.35, "containers run here", size=6.2, italic=True)
    arrow(f, (3.2, 1.15), (5.2, 1.15))
    text(f, 4.2, 0.82, "REST / watch", align="center", size=6.6, italic=True)
    arrow(f, (11.0, 2.2), (12.8, 1.15), dashed=True)
    arrow(f, (11.0, 4.3), (12.8, 3.35), dashed=True)
    text(f, 11.85, 3.95, "watch", size=6.6, italic=True)
    text(f, 0.5, 6.15, "All components communicate through the API server; etcd is the backing store.",
         size=6.8, italic=True)
    return f


def scheduler_pipeline() -> Figure:
    f = new()
    box(f, 0.5, 4.0, 1.3, 1.0, "Unscheduled Pod<br>4 CPU · 2 GiB<br>gpu · zone=us-east", BLUE, size=7.0)
    panel(f, 4.2, 8.4, 0.35, 5.2, "Filter: hard predicates", fill=PINK)
    for k, plug in enumerate(["NodeResourcesFit", "TaintToleration", "NodeAffinity", "VolumeBinding"]):
        text(f, 4.7, 1.05 + k * 0.42, plug, size=7.0)
    for k, (n, ok) in enumerate([("Node 1", False), ("Node 2", True), ("Node 3", False),
                                  ("Node 4", True), ("Node 5", True), ("Node 6", False)]):
        y = 2.85 + k * 0.38
        text(f, 4.7, y, n, size=7.0)
        text(f, 6.3, y, "pass" if ok else "rejected", size=7.0, color=INK if ok else RED)
    panel(f, 9.0, 13.0, 0.35, 5.2, "Score: weighted plugins", fill=YELLOW)
    for k, plug in enumerate(["LeastAllocated", "BalancedAllocation", "InterPodAffinity (w=2)"]):
        text(f, 9.5, 1.05 + k * 0.42, plug, size=7.0)
    text(f, 9.5, 2.75, "Node 4 wins", size=7.4, bold=True)
    text(f, 9.5, 3.35, "score 82", size=7.4, bold=True)
    panel(f, 13.6, 17.5, 0.35, 5.2, "Bind", fill=GREEN)
    text(f, 14.1, 1.2, "spec.nodeName = Node 4", size=7.0)
    text(f, 14.1, 1.8, "written via API server", size=7.0)
    text(f, 14.1, 2.6, "persisted in etcd", size=7.0)
    text(f, 14.1, 3.2, "kubelet watches", size=7.0)
    text(f, 14.1, 3.8, "and starts containers", size=7.0)
    arrow(f, (4.0, 1.3), (4.2, 1.3))
    arrow(f, (8.4, 1.3), (9.0, 1.3))
    arrow(f, (13.0, 1.3), (13.6, 1.3))
    text(f, 0.5, 5.75, "Filter enforces hard constraints; Score ranks feasible nodes; Bind writes the decision.",
         size=7.0, italic=True)
    return f


# ---------------------------------------------------------------------------
# Chapter 10
# ---------------------------------------------------------------------------

def hardlink_softlink() -> Figure:
    f = new()
    panel(f, 0.5, 6.4, 0.5, 3.0, "Directory entries", fill=PANEL)
    chip(f, 1.0, 5.8, 1.25, "/var/log/a  →  inode 830", WHITE, h=0.56, size=6.2)
    chip(f, 1.0, 5.8, 2.15, "/var/log/b  →  inode 830", WHITE, h=0.56, size=6.2)
    panel(f, 7.4, 11.4, 0.5, 3.0, "Inode 830", fill=YELLOW)
    text(f, 7.9, 1.25, "metadata: permissions,<br>size, timestamps, extents", size=6.2)
    box(f, 7.9, 10.9, 2.35, 0.62, "data blocks", WHITE, size=6.2)
    panel(f, 12.4, 17.4, 0.5, 3.0, "Symlink", fill=PINK)
    chip(f, 12.9, 16.9, 1.25, "/var/log/c → inode 901", WHITE, h=0.56, size=6.2)
    text(f, 12.9, 2.25, "inode 901 content:<br>path string “/var/log/a”", size=6.2)
    arrow(f, (6.4, 1.25), (7.4, 1.25))
    arrow(f, (6.4, 2.15), (7.4, 1.6), dashed=True)
    elbow(f, [(16.9, 1.25), (17.2, 1.25), (17.2, 4.0), (11.4, 4.0), (11.4, 3.0)],
          dashed=True, color=RED)
    text(f, 14.3, 3.76, "if target is removed, symlink breaks", align="center", size=6.6, italic=True)
    text(f, 0.5, 4.65, "A hard link is another name for the same inode. A soft link is a separate inode containing a path.",
         size=6.8, italic=True)
    return f


def directory_list() -> Figure:
    f = new()
    text(f, 0.5, 0.45, "Directory file /home/tom: table of (name, inode#) entries", bold=True, size=7.4)
    headers = ["Name", ".", "..", "music", "work", "foo.txt"]
    nums = ["830", "158", "320", "219", "871"]
    x = 1.0
    for i, (h, n) in enumerate(zip(headers, [""] + nums)):
        w = 2.6 if i in (0, 5) else 2.2
        box(f, x, x + w, 1.5, 0.62, h, YELLOW if i == 0 else WHITE, size=6.6, bold=(i == 0))
        box(f, x, x + w, 2.35, 0.62, n if n else "inode#", WHITE, size=6.6)
        x += w + 0.15
    text(f, 1.0, 3.25, "Lookup scans entries in a plain list (O(n)). ext4 HTree and XFS B+ trees reduce the cost.",
         size=6.6, italic=True)
    text(f, 1.0, 3.9, "The filename is not in the inode: the directory entry maps name → inode number.",
         size=6.6, italic=True)
    return f


def ffs_layout() -> Figure:
    f = new()
    text(f, 0.5, 0.45, "FFS cylinder groups: metadata and data kept close together", bold=True, size=7.4)
    for g in range(3):
        x = 0.8 + g * 5.6
        panel(f, x, x + 5.2, 1.0, 4.6, f"Cylinder group {g}", fill=PANEL)
        chip(f, x + 0.35, x + 2.45, 1.85, "superblock copy", WHITE, h=0.52, size=7.0)
        chip(f, x + 2.6, x + 4.85, 1.85, "group descriptor", WHITE, h=0.52, size=7.0)
        chip(f, x + 0.35, x + 2.45, 2.65, "block bitmap", WHITE, h=0.52, size=7.0)
        chip(f, x + 2.6, x + 4.85, 2.65, "inode bitmap", WHITE, h=0.52, size=7.0)
        chip(f, x + 0.35, x + 4.85, 3.45, "inode table", YELLOW, h=0.52, size=7.0)
        chip(f, x + 0.35, x + 4.85, 4.15, "data blocks", GREEN, h=0.52, size=7.0)
    text(f, 0.5, 5.2, "Keeping inodes and data in the same group reduces seeks on rotational media and improves locality on SSDs.",
         size=6.8, italic=True)
    return f


def ffs_cyl_group_detail() -> Figure:
    f = new()
    panel(f, 0.5, 8.2, 0.5, 5.4, "One block group", fill=PANEL)
    chip(f, 1.0, 4.0, 1.3, "inode table", YELLOW, h=0.62, size=6.4)
    chip(f, 4.6, 7.7, 1.3, "block bitmap", WHITE, h=0.62, size=6.4)
    for k in range(4):
        box(f, 1.0 + k * 1.7, 2.5 + k * 1.7, 2.5, 0.62, f"inode {100+k}", WHITE, size=6.0)
    for k in range(4):
        box(f, 1.0 + k * 1.7, 2.5 + k * 1.7, 3.7, 0.62, f"blocks {k}", GREEN, size=6.0)
    arrow(f, (2.0, 1.6), (2.0, 2.2), label="allocate near")
    arrow(f, (2.0, 2.8), (2.0, 3.4))
    panel(f, 9.2, 17.4, 0.5, 5.4, "Allocator behavior", fill=WHITE)
    text(f, 9.7, 1.3, "Place a file’s inode near its data blocks.", size=6.6)
    text(f, 9.7, 2.1, "Keep files from the same directory in the same group.", size=6.6)
    text(f, 9.7, 2.9, "Result: fewer seeks, better locality, and more predictable latency.", size=6.6, italic=True)
    return f


def ext4_disk_layout() -> Figure:
    f = new()
    text(f, 0.5, 0.45, "ext4 disk layout: boot sector followed by block groups", bold=True, size=7.4)
    box(f, 0.8, 3.0, 1.5, 0.8, "Boot sector", PURPLE, size=6.6)
    for g in range(4):
        x = 3.4 + g * 3.4
        panel(f, x, x + 3.1, 0.9, 4.4, f"Block group {g}", fill=PANEL)
        chip(f, x + 0.25, x + 2.95, 1.65, "superblock copy", WHITE, h=0.48, size=5.6)
        chip(f, x + 0.25, x + 2.95, 2.3, "group descriptor", WHITE, h=0.48, size=5.6)
        chip(f, x + 0.25, x + 2.95, 2.95, "bitmaps + inode table", YELLOW, h=0.48, size=5.6)
        chip(f, x + 0.25, x + 2.95, 3.6, "data blocks", GREEN, h=0.48, size=5.6)
    text(f, 17.05, 2.65, "…", align="center", size=10.0, bold=True)
    text(f, 0.5, 5.0, "Each group carries its own metadata and data. The block-group idea is inherited from FFS.",
         size=6.8, italic=True)
    return f


def cow_place() -> Figure:
    f = new()
    text(f, 0.5, 0.45, "Copy-on-write placement: write to a shared page copies it first", bold=True, size=7.4)
    panel(f, 0.5, 7.0, 1.0, 4.5, "Before write", fill=PANEL)
    box(f, 1.2, 6.6, 1.9, 0.72, "Snapshot pointer → page A", WHITE, size=6.4)
    box(f, 1.2, 6.6, 3.1, 0.9, "Page A (shared, intact)", GREEN, size=6.6)
    panel(f, 9.8, 17.4, 1.0, 4.8, "After write", fill=PANEL)
    box(f, 10.5, 15.8, 1.9, 0.72, "Snapshot pointer still → page A", WHITE, size=6.4)
    box(f, 10.5, 13.0, 3.1, 0.9, "Page A (unchanged)", GREEN, size=6.4)
    box(f, 13.8, 16.9, 3.1, 0.9, "Page A′ (modified copy)", YELLOW, size=6.4)
    box(f, 10.5, 16.8, 4.3, 0.6, "Writer pointer → page A′", WHITE, size=6.4)
    arrow(f, (7.0, 2.75), (9.8, 2.75))
    text(f, 8.4, 2.45, "write \u2192 copy", align="center", size=6.6, italic=True)
    text(f, 0.5, 5.15, "The original remains intact for other readers or snapshot consumers.",
         size=6.8, italic=True)
    return f


def cow_update() -> Figure:
    f = new()
    text(f, 0.5, 0.45, "Copy-on-write update: preserve old block, write new block, redirect pointer", bold=True, size=7.4)
    panel(f, 0.5, 8.0, 1.0, 4.6, "Pointer tree before", fill=PANEL)
    box(f, 1.2, 4.0, 1.8, 0.62, "root pointer", WHITE, size=6.2)
    box(f, 4.8, 7.4, 1.8, 0.62, "indirect block", WHITE, size=6.2)
    box(f, 4.8, 7.4, 3.0, 0.62, "old block (preserved)", GREEN, size=6.2)
    arrow(f, (4.0, 1.8), (4.8, 1.8))
    arrow(f, (6.1, 2.1), (6.1, 2.7))
    panel(f, 9.4, 17.4, 1.0, 4.6, "Pointer tree after", fill=PANEL)
    box(f, 10.1, 12.9, 1.8, 0.62, "updated pointer", YELLOW, size=6.2)
    box(f, 13.7, 16.9, 1.8, 0.62, "indirect block", WHITE, size=6.2)
    box(f, 10.1, 12.9, 3.0, 0.62, "old block (for snapshot)", GREEN, size=6.2)
    box(f, 13.7, 16.9, 3.0, 0.62, "new block (written)", YELLOW, size=6.2)
    arrow(f, (12.9, 1.8), (13.7, 1.8))
    elbow(f, [(11.5, 2.1), (11.5, 2.69)], dashed=True)
    text(f, 11.75, 2.4, "old path kept", size=6.6, italic=True)
    arrow(f, (15.3, 2.1), (15.3, 2.69))
    text(f, 15.55, 2.4, "new path", size=6.6, italic=True)
    text(f, 0.5, 5.2, "Btrfs and ZFS use this throughout; ext4 uses it mainly during journal replay.",
         size=6.8, italic=True)
    return f


# ---------------------------------------------------------------------------
# Chapter 11
# ---------------------------------------------------------------------------

def storage_design_map() -> Figure:
    f = new()
    axis_h(f, 1.2, 16.6, 5.4, "latency \u2192 (slower to the right)")
    arrow(f, (1.2, 5.4), (1.2, 0.7), color=MUTED, width=0.5)
    text(f, 1.2, 0.42, "durability \u2191", align="center", size=6.6, italic=True)
    cards = [
        ("Redis", "fast; durability optional", 2.2, 1.4, PINK),
        ("etcd", "durable, consistent<br>low-volume metadata", 6.2, 1.4, BLUE),
        ("LSM stores", "write-optimized<br>compaction tax", 10.2, 2.6, YELLOW),
        ("Object stores", "slow, nearly indestructible", 13.6, 3.8, GREEN),
    ]
    for name, note, x, y, fill in cards:
        box(f, x, x + 3.4, y, 1.05, f"<b>{name}</b><br>{note}", fill, size=7.0)
    text(f, 1.2, 6.35, "A cache is fast and lossy; an object store is slow and durable. Everything in between is a negotiation.",
         size=6.8, italic=True)
    return f


def etcd_write_watch() -> Figure:
    f = new()
    panel(f, 0.4, 8.6, 0.4, 3.2, "Write path", fill=BLUE)
    chip(f, 0.9, 3.0, 1.25, "Client Put", WHITE, h=0.56, size=6.2)
    chip(f, 3.4, 5.8, 1.25, "Raft proposal", WHITE, h=0.56, size=6.2)
    chip(f, 6.2, 8.2, 1.25, "WAL fsync", YELLOW, h=0.56, size=6.2)
    arrow(f, (3.0, 1.25), (3.4, 1.25))
    arrow(f, (5.8, 1.25), (6.2, 1.25))
    elbow(f, [(7.2, 1.55), (7.2, 2.4), (4.6, 2.4)])
    text(f, 6.6, 2.68, "commit", align="center", size=6.6, italic=True)
    chip(f, 3.4, 5.8, 2.4, "apply to bbolt", WHITE, h=0.56, size=6.2)
    panel(f, 9.4, 17.4, 0.4, 3.2, "Watch path", fill=GREEN)
    chip(f, 9.9, 12.4, 1.25, "bbolt revisions", WHITE, h=0.56, size=6.2)
    chip(f, 12.8, 15.0, 1.25, "Watch stream", WHITE, h=0.56, size=6.2)
    chip(f, 15.4, 17.0, 1.25, "Controllers", WHITE, h=0.56, size=6.2)
    arrow(f, (12.4, 1.25), (12.8, 1.25))
    arrow(f, (15.0, 1.25), (15.4, 1.25))
    text(f, 9.9, 2.4, "Kubernetes reconciliation loops consume these revision streams.", size=6.4, italic=True)
    text(f, 0.5, 3.8, "Writes flow through Raft to the WAL and then bbolt. Watch streams revisions back to controllers.",
         size=6.8, italic=True)
    return f


def redis_architecture() -> Figure:
    f = new()
    box(f, 0.5, 3.2, 1.3, 0.75, "Client", BLUE, size=6.8)
    panel(f, 4.2, 10.4, 0.35, 4.6, "Redis server", fill=PANEL)
    box(f, 4.8, 9.8, 1.3, 0.85, "Primary data in RAM<br>sub-millisecond access", GREEN, size=6.6)
    # RDB and AOF are parallel persistence options, not a chain.
    panel(f, 4.8, 7.2, 2.5, 3.9, "RDB", fill=YELLOW)
    text(f, 5.1, 3.2, "fork() + COW<br>point-in-time .rdb", size=6.2)
    panel(f, 7.5, 9.8, 2.5, 3.9, "AOF", fill=PURPLE)
    text(f, 7.8, 3.2, "append every<br>command", size=6.2)
    arrow(f, (3.2, 1.3), (4.8, 1.3))
    elbow(f, [(6.0, 1.73), (6.0, 2.5)], dashed=True)
    elbow(f, [(8.65, 1.73), (8.65, 2.5)], dashed=True)
    box(f, 11.4, 16.8, 1.3, 0.85, "Restart: load RDB or replay AOF", WHITE, size=6.4)
    arrow(f, (10.4, 1.3), (11.4, 1.3))
    text(f, 0.5, 5.3, "RAM makes the common path cheap; durability is a separate, configurable choice.",
         size=6.8, italic=True)
    return f


def lsm_life() -> Figure:
    f = new()
    panel(f, 0.5, 6.4, 0.5, 5.7, "Write path (sequential)", fill=GREEN)
    chip(f, 1.0, 5.8, 1.3, "Write → memtable", WHITE, h=0.6, size=6.4)
    chip(f, 1.0, 5.8, 2.3, "flush → L0 SSTables", WHITE, h=0.6, size=6.4)
    chip(f, 1.0, 5.8, 3.3, "compaction merges levels", WHITE, h=0.6, size=6.4)
    arrow(f, (3.4, 1.6), (3.4, 2.0))
    arrow(f, (3.4, 2.6), (3.4, 3.0))
    panel(f, 7.4, 17.4, 0.5, 5.7, "Read path (may check several levels)", fill=PANEL)
    for k, lab in enumerate(["memtable", "L0", "L1", "L2", "Ln"]):
        y = 1.2 + k * 0.82
        box(f, 8.0, 11.0, y, 0.58, lab, WHITE if k else GREEN, size=6.2)
        if k:
            arrow(f, (9.5, y - 0.55), (9.5, y - 0.29), dashed=True)
    text(f, 12.0, 1.3, "Reads stop at the first level that has the key.", size=6.4)
    text(f, 12.0, 2.1, "Compaction is the background tax:", size=6.4)
    text(f, 12.0, 2.7, "it rewrites unchanged data and can inflate p99.", size=6.4, italic=True, color=RED)
    text(f, 0.5, 6.2, "LSM trees trade read amplification for sequential write throughput.", size=6.8, italic=True)
    return f


# ---------------------------------------------------------------------------
# Chapter 13
# ---------------------------------------------------------------------------

def agent_react_loop() -> Figure:
    f = new()
    box(f, 0.4, 3.8, 1.4, 0.95, "LLM: thought<br>decide what to do next", BLUE, size=6.8)
    box(f, 5.2, 8.6, 1.4, 0.95, "Action<br>tool call with JSON args", YELLOW, size=6.8)
    box(f, 10.4, 13.8, 1.4, 0.95, "Tool execution<br>runtime does the work", GREEN, size=6.8)
    box(f, 14.9, 17.4, 1.4, 0.95, "Observation<br>result fed back", PURPLE, size=6.8)
    arrow(f, (3.8, 1.4), (5.2, 1.4))
    text(f, 4.5, 0.65, "emit JSON", align="center", size=6.8, italic=True)
    arrow(f, (8.6, 1.4), (10.4, 1.4))
    text(f, 9.5, 0.65, "dispatch", align="center", size=6.8, italic=True)
    arrow(f, (13.8, 1.4), (14.9, 1.4))
    text(f, 14.35, 0.65, "return value", align="center", size=6.8, italic=True)
    elbow(f, [(16.15, 1.88), (16.15, 3.2), (2.1, 3.2), (2.1, 1.88)])
    text(f, 9.1, 2.92, "append to context", align="center", size=6.8, italic=True)
    box(f, 5.4, 13.4, 4.2, 0.75, "Loop until: final answer \u00b7 step budget \u00b7 error", WHITE, size=6.6,
        extra="dashed=1;dashPattern=4 3;")
    text(f, 0.8, 5.1, "Reason, act, observe, repeat. The runtime parses the response, dispatches the tool, and appends the result.",
         size=6.8, italic=True)
    return f


def agent_latency_anatomy() -> Figure:
    f = new()
    text(f, 0.4, 0.4, "One LLM call: prefill scales with input tokens; decode scales with output tokens", bold=True, size=7.4)
    # Timeline of one call.
    axis_h(f, 1.0, 16.6, 3.4, "time (ms)", [(1.0, "0"), (4.0, "300"), (8.0, "700"), (12.0, "1100")])
    gantt_bar(f, 1.0, 4.0, 1.35, 0.62, "prefill: input tokens × cost", YELLOW)
    gantt_bar(f, 4.1, 12.0, 1.35, 0.62, "decode: output tokens × cost", PINK)
    gantt_bar(f, 12.1, 14.2, 1.35, 0.62, "tool / serialization", BLUE)
    gantt_bar(f, 14.3, 16.5, 1.35, 0.62, "overhead", WHITE)
    panel(f, 0.5, 8.4, 4.1, 6.2, "Long context, short answer", fill=WHITE)
    text(f, 1.0, 4.85, "Prefill dominates.", size=6.8, bold=True)
    text(f, 1.0, 5.55, "Fix: shorten prompt or use prompt cache.", size=6.4)
    panel(f, 9.2, 17.4, 4.1, 6.2, "Short context, long answer", fill=WHITE)
    text(f, 9.7, 4.85, "Decode dominates.", size=6.8, bold=True)
    text(f, 9.7, 5.55, "Fix: shorten output or use a smaller model.", size=6.4)
    return f


def agent_trace_waterfall() -> Figure:
    f = new()
    text(f, 0.4, 0.35, "Trace waterfall: bar width = duration; longest root-to-leaf chain = critical path", bold=True, size=7.4)
    axis_h(f, 3.8, 16.8, 0.95, "time (ms)", [(3.8, "0"), (7.05, "2000"), (10.3, "4000"), (13.55, "6000"), (16.8, "8000")])
    # start and duration in ms; children run in sequence except llm.call #3,
    # which starts with parse_pdf (a parallel sibling, same x-offset).
    rows = [
        ("agent.task: summarize_pdf", 0, 8000, 1.55, "#CFCFCF"),
        ("llm.call #1 (planning)", 0, 900, 2.05, BLUE),
        ("tool.read_file", 900, 200, 2.55, BLUE),
        ("llm.call #2 (chunking)", 1100, 1400, 3.05, BLUE),
        ("tool.parse_pdf", 2500, 5000, 3.55, RED),
        ("llm.call #3 (synthesize)", 2500, 1800, 4.05, BLUE),
        ("tool.write_file", 4300, 200, 4.55, BLUE),
    ]
    x0, span = 3.8, 13.0
    for name, start, dur, y, fill in rows:
        text(f, 0.45, y, name, size=6.6, align="left")
        x1 = x0 + span * start / 8000
        x2 = x0 + span * (start + dur) / 8000
        gantt_bar(f, x1, x2, y, 0.34, "", fill)
    text(f, 16.0, 3.25, "BOTTLENECK", align="right", size=7.0, bold=True, color=RED)
    box(f, 3.8, 11.8, 5.45, 0.9, "Critical path = 8000 ms;<br>parse_pdf accounts for 62% of latency.", PINK, size=7.0, color=RED)
    text(f, 0.5, 6.25, "Gaps between bars are orchestration overhead; siblings at the same x-offset run in parallel.",
         size=6.6, italic=True)
    return f


# ---------------------------------------------------------------------------
# Registry and runner
# ---------------------------------------------------------------------------

FIGURES = [
    ("modern-os-stack", "src/part1-foundations/ch01-introduction/index.md", "figures/modern-os-stack.svg", modern_os_stack,
     "Layered stack showing control plane, user-space runtimes, kernel, and hardware, with example responsibilities at each layer."),
    ("program-launch-path", "src/part1-foundations/ch01-introduction/index.md", "figures/program-launch-path.svg", program_launch_path,
     "Swimlane diagram showing shell launch, fork or clone, execve, loader activity, write system call, and terminal output across user space, kernel, and device layers."),
    ("memory-hierarchy-pyramid", "src/part1-foundations/ch02-measurement-methodology/index.md", "figures/memory_hierarchy_pyramid.png", memory_hierarchy_pyramid,
     "Memory hierarchy pyramid showing registers, L1, L2, L3, DRAM, and storage with increasing latency and capacity."),
    ("row-major-memory-layout", "src/part1-foundations/ch02-measurement-methodology/index.md", "figures/row_major_memory_layout.png", row_major_memory_layout,
     "Row-major array layout showing contiguous storage by rows rather than by columns."),
    ("cache-line-fetch", "src/part1-foundations/ch02-measurement-methodology/index.md", "figures/cache_line_fetch.png", cache_line_fetch,
     "Cache line fetch: the CPU requests byte 10 and the hardware fetches the full 64-byte block into the L1 data cache."),
    ("virtual-memory-translation", "src/part1-foundations/ch02-measurement-methodology/index.md", "figures/virtual_memory_translation.png", virtual_memory_translation,
     "Virtual-to-physical address translation diagram showing virtual page number, page-table lookup, physical page number, and page offset."),
    ("tlb", "src/part1-foundations/ch02-measurement-methodology/index.md", "figures/tlb.png", tlb,
     "The TLB is a small SRAM cache that holds recent virtual-to-physical page translations, sitting between the CPU and the full page table in DRAM."),
    ("minor-vs-major-fault", "src/part1-foundations/ch02-measurement-methodology/index.md", "figures/minor_vs_major_fault.png", minor_vs_major_fault,
     "Minor page faults map a page already in memory; major page faults require loading from disk and a context switch."),
    ("cpu-pipeline-branch", "src/part1-foundations/ch02-measurement-methodology/index.md", "figures/cpu_pipeline_branch.png", cpu_pipeline_branch,
     "CPU pipelining and branch prediction: a 5-stage pipeline overlaps instructions, but a misprediction flushes the pipeline and wastes 15–20 cycles."),
    ("tail-amplification", "src/part1-foundations/ch03-tail-latency/index.md", "figures/tail-amplification.svg", tail_amplification,
     "Diagram showing one page request fanning out to one hundred backend calls, where a small fraction of slow calls still makes many page loads experience the tail."),
    ("latency-distribution-percentiles", "src/part1-foundations/ch03-tail-latency/index.md", "figures/latency_distribution_percentiles.png", latency_distribution_percentiles,
     "Latency distribution histogram with percentile markers showing p50 at 5ms, average at 15ms, p95 at 50ms, p99 at 200ms, and p99.9 at 500ms."),
    ("os-queues-tail-latency", "src/part1-foundations/ch03-tail-latency/index.md", "figures/os_queues_tail_latency.png", os_queues_tail_latency,
     "Request lifecycle showing time spent executing and waiting in OS queues: CPU runqueue, disk I/O queue, socket buffers, and lock wait queues."),
    ("evidence-chain", "src/part1-foundations/ch03-tail-latency/index.md", "figures/evidence-chain.svg", evidence_chain,
     "Workflow diagram from symptom to hypotheses, two supporting signals, exclusion check, diagnosis, mitigation, and verification."),
    ("avg-cpu-vs-p99-incident", "src/part2-process-scheduling/ch04-processes-threads/index.md", "figures/avg-cpu-vs-p99-incident.svg", avg_cpu_vs_p99_incident,
     "Two stacked time-series panels covering ten minutes before and thirty minutes after a log-compaction batch job starts. Top panel: average CPU rises from about 55% to about 70% and stays well below the 80% alarm threshold. Bottom panel: p99 latency jumps from about 8 ms to about 120 ms, far above the 50 ms SLO line, with heavy variance."),
    ("task-state-timeline", "src/part2-process-scheduling/ch04-processes-threads/index.md", "figures/task_state_timeline.png", task_state_timeline,
     "Task state timeline showing SLEEPING → RUNNABLE (on runqueue, waiting) → RUNNING (on CPU), with tracepoints sched_wakeup and sched_switch marking the transitions, and scheduling latency defined as t(RUNNING) − t(RUNNABLE)."),
    ("bad-fifo", "src/part2-process-scheduling/ch04-processes-threads/index.md", "figures/badFIFO.png", bad_fifo,
     "FIFO vs SJF Gantt charts: under FIFO, one long task delays all short tasks (convoy effect); under SJF, short tasks finish first and the long task runs last."),
    ("bad-fifo-rr", "src/part2-process-scheduling/ch04-processes-threads/index.md", "figures/badFIFORR.png", bad_fifo_rr,
     "Round Robin with 1 ms vs 100 ms time slices: shorter slices give better responsiveness for short tasks but add more context-switch overhead."),
    ("mlfq", "src/part2-process-scheduling/ch04-processes-threads/index.md", "figures/mfq.png", mlfq,
     "MLFQ with four priority levels: new and I/O-bound tasks enter at the top; tasks that exhaust their time slice drop to lower levels with longer slices."),
    ("workload-mixture", "src/part2-process-scheduling/ch04-processes-threads/index.md", "figures/mixture.png", workload_mixture,
     "Workload mixture: one I/O-bound task issues short CPU bursts between I/O waits, while two CPU-bound tasks consume full quanta in the gaps."),
    ("one-cpu-one-runqueue", "src/part2-process-scheduling/ch04-processes-threads/index.md", "figures/one_cpu_one_runqueue.png", one_cpu_one_runqueue,
     "Per-CPU runqueue: CPU 0 runs task X on-CPU while tasks A, B, C wait in the RUNNABLE queue; RUNNABLE is not the same as running."),
    ("cfs-structs-rq-cfsrq-se", "src/part2-process-scheduling/ch05-linux-scheduler/index.md", "figures/cfs_structs_rq_cfsrq_se.svg", cfs_structs,
     "CFS data structures: the per-CPU rq contains a cfs_rq with a red-black tree of sched_entity nodes ordered by vruntime; the leftmost node is the next to run."),
    ("vruntime-eligible-deadline-intuition", "src/part2-process-scheduling/ch05-linux-scheduler/index.md", "figures/vruntime_eligible_deadline_intuition.png", vruntime_eligible_deadline,
     "Intuition for vruntime, eligible tasks, and deadlines: Task A has high vruntime (well-served), Task B just woke with low vruntime and earliest deadline, so the scheduler picks B."),
    ("sched-class-chain-pick-next-task", "src/part2-process-scheduling/ch05-linux-scheduler/index.md", "figures/sched_class_chain_pick_next_task.svg", sched_class_chain,
     "Scheduling class chain: pick_next_task walks Deadline → Realtime → Fair → Idle, selecting the first class with a runnable task."),
    ("ebpf-latency-recipe", "src/part2-process-scheduling/ch05-linux-scheduler/index.md", "figures/ebpf_latency_recipe.png", ebpf_latency_recipe,
     "eBPF tracing measurement pattern: Event 1 (sched_wakeup) stores a timestamp in an eBPF map; Event 2 (sched_switch) looks up the timestamp, computes the delta, and stores the result in an in-kernel histogram; user space reads aggregates."),
    ("container-is-process", "src/part3-isolation-containers/ch06-namespaces-cgroups/index.md", "figures/container_is_process.svg", container_is_process,
     "A container is a normal Linux process with two additions: namespaces restricting its view of system resources, and cgroups limiting how much it can consume."),
    ("process-pointers", "src/part3-isolation-containers/ch06-namespaces-cgroups/index.md", "figures/process_pointers.svg", process_pointers,
     "task_struct fields that implement container identity: nsproxy points to namespace objects, cred holds credentials, cgroups points to cgroup memberships."),
    ("overlayfs-layers", "src/part3-isolation-containers/ch06-namespaces-cgroups/index.md", "figures/overlayfs_layers.svg", overlayfs_layers,
     "OverlayFS layers: read-only lower layers stacked with a writable upper layer, merged into a single unified view; writes copy files into the upper layer."),
    ("container-create-timeline", "src/part3-isolation-containers/ch06-namespaces-cgroups/index.md", "figures/container_create_timeline.svg", container_create_timeline,
     "Container creation timeline: parent calls clone with namespace flags, writes UID map and cgroup limits; child calls pivot_root, mounts /proc, then exec's the user command."),
    ("qos-cgroup-mapping", "src/part3-isolation-containers/ch07-kubernetes-qos/index.md", "figures/qos-cgroup-mapping.svg", qos_cgroup_mapping,
     "Diagram showing the translation from Pod spec YAML (requests, limits) through kubelet writes to cgroup v2 files (cpu.max, memory.max) to kernel enforcement mechanisms (CFS bandwidth, memory accounting)."),
    ("cfs-throttling-timeline", "src/part3-isolation-containers/ch07-kubernetes-qos/index.md", "figures/cfs-throttling-timeline.svg", cfs_throttling_timeline,
     "CFS throttling timeline: a Pod with cpu.max 50000/100000 runs for 50 ms then is throttled for 50 ms each period; a request arriving during the throttled window waits until the next period."),
    ("raft-state-machine", "src/part4-distributed-systems/ch08-consensus-raft/index.md", "figures/raft-state-machine.svg", raft_state_machine,
     "Raft node state machine: Follower transitions to Candidate on election timeout, Candidate transitions to Leader on majority vote, both Candidate and Leader revert to Follower on discovering a higher term."),
    ("etcd-write-path", "src/part4-distributed-systems/ch08-consensus-raft/index.md", "figures/etcd-write-path.svg", etcd_write_path,
     "etcd write path: client sends gRPC Put to leader, which appends to log, fsyncs WAL, sends AppendEntries to followers in parallel, waits for majority ack, applies to bbolt, and replies."),
    ("kubernetes-architecture", "src/part4-distributed-systems/ch09-k8s-scheduling/index.md", "figures/kubernetes-architecture.png", kubernetes_architecture,
     "Kubernetes architecture: user interface and kubectl connect to the control plane (API server, scheduler, controller-manager, etcd), which manages worker nodes each running kubelet, kube-proxy, and Pods."),
    ("scheduler-pipeline", "src/part4-distributed-systems/ch09-k8s-scheduling/index.md", "figures/scheduler-pipeline.png", scheduler_pipeline,
     "Filter → Score → Bind pipeline placing a Pod requesting 4 CPU and 2 GiB on Node 4."),
    ("hardlink-softlink", "src/part5-storage/ch10-filesystems/index.md", "figures/hardlink-softlink.png", hardlink_softlink,
     "Hard links and soft links: two directory entries can point at the same inode; a symbolic link is a separate inode whose content is a path string."),
    ("directory-list", "src/part5-storage/ch10-filesystems/index.md", "figures/directoryList.png", directory_list,
     "A directory is a table of (name, inode number) pairs."),
    ("ffs-layout", "src/part5-storage/ch10-filesystems/index.md", "figures/FFS.png", ffs_layout,
     "FFS cylinder group layout: each group contains a superblock copy, group descriptor, bitmaps, inode table, and data blocks."),
    ("ffs-cyl-group-detail", "src/part5-storage/ch10-filesystems/index.md", "figures/FFS-cylGroup.png", ffs_cyl_group_detail,
     "FFS cylinder group detail: inode table, block bitmap, and data blocks within a group, with arrows showing how the allocator keeps related data together."),
    ("ext4-disk-layout", "src/part5-storage/ch10-filesystems/index.md", "figures/example.png", ext4_disk_layout,
     "ext4 disk layout: boot sector followed by block groups, each containing superblock copy, group descriptor, bitmaps, inode table, and data blocks."),
    ("cow-place", "src/part5-storage/ch10-filesystems/index.md", "figures/COWplace.png", cow_place,
     "Copy-on-write: when a shared page is modified, the kernel copies it to a new location before writing, leaving the original intact."),
    ("cow-update", "src/part5-storage/ch10-filesystems/index.md", "figures/COWupdate.png", cow_update,
     "Copy-on-write update: the old block is preserved, a new block is written, and the pointer is redirected."),
    ("storage-design-map", "src/part5-storage/ch11-distributed-storage/index.md", "figures/design-map.svg", storage_design_map,
     "Storage design map positioning Redis, etcd, LSM-based systems, and object stores on axes of latency, durability, consistency, and cost."),
    ("etcd-write-watch", "src/part5-storage/ch11-distributed-storage/index.md", "figures/etcd-write-watch.svg", etcd_write_watch,
     "etcd write and watch path: client Put flows through Raft proposal to WAL fsync to bbolt apply; Watch streams revisions to controllers."),
    ("redis-architecture", "src/part5-storage/ch11-distributed-storage/index.md", "figures/redis-architecture.svg", redis_architecture,
     "Redis architecture: all data in RAM; RDB takes periodic fork+COW snapshots; AOF appends every command to a log with tunable fsync."),
    ("lsm-life", "src/part5-storage/ch11-distributed-storage/index.md", "figures/lsm-life.svg", lsm_life,
     "LSM tree lifecycle: writes to memtable, flush to L0 SSTables, compaction merges levels, reads check memtable then each level."),
    ("agent-react-loop", "src/part6-ai-era/ch13-agent-performance/index.md", "figures/agent-react-loop.png", agent_react_loop,
     "The ReAct loop. The model emits a thought, picks an action and arguments, the runtime executes the tool, the observation is fed back into the next thought. Repeat until the model returns final_answer."),
    ("agent-latency-anatomy", "src/part6-ai-era/ch13-agent-performance/index.md", "figures/agent-latency-anatomy.png", agent_latency_anatomy,
     "Two regimes inside one LLM call: prefill scales with input token count and dominates when context is long; decode scales with output token count and dominates when the model is asked to write."),
    ("agent-trace-waterfall", "src/part6-ai-era/ch13-agent-performance/index.md", "figures/agent-trace-waterfall.png", agent_trace_waterfall,
     "A trace waterfall for an agent task. The widest bar is the dominant span; the longest dependency chain root-to-leaf is the critical path; white space between bars is orchestration overhead; siblings stacked at the same x-offset are running in parallel."),
]


def figure_paths(slug: str):
    for s, md, old, fn, alt in FIGURES:
        if s == slug:
            md_path = ROOT / md
            fig_dir = md_path.parent / "figures"
            src_dir = fig_dir / "src"
            drawio = src_dir / f"{slug}.drawio"
            work = src_dir / ".drawio-figure-work" / slug
            return md_path, fig_dir, src_dir, drawio, work, old, fn, alt
    raise KeyError(slug)


def build_one(slug: str) -> int:
    md_path, fig_dir, src_dir, drawio, work, old, fn, alt = figure_paths(slug)
    work.mkdir(parents=True, exist_ok=True)
    src_dir.mkdir(parents=True, exist_ok=True)
    brief = work / "brief.md"
    brief.write_text(
        f"# Figure plan: {slug}\n\n"
        f"User request (2026-12-21): 系统化重画本书全部插图，使用 drawio，统一颜色主题，"
        f"确保正确反映配图思想、不过度 AI 化、渲染正确，并插入当前文稿。\n\n"
        f"Figure: {slug}\n"
        f"Embedded in: {md_path.relative_to(ROOT)}\n"
        f"Takeaway: {alt}\n"
        f"Type: textbook explanatory schematic\n"
        f"Width: full width (17.8 cm / 7 in)\n"
        f"Show: the entities and relationships named in the alt text and surrounding caption.\n"
        f"Omit: decorative icons, gradients, 3D effects, figure number or caption inside the image.\n"
        f"Style: fixed book palette; pale role fills; one saturated red only for the item in play.\n",
        encoding="utf-8")
    gen = work / "generate.py"
    gen.write_text(
        "import sys\n"
        f"sys.path.insert(0, {str(ROOT / 'scripts')!r})\n"
        "from redraw_book_figures import build_figure\n"
        f"build_figure({slug!r})\n",
        encoding="utf-8")
    proc = subprocess.run([sys.executable, str(gen)], cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        print(f"[fit/problem] {slug}\n{proc.stdout}{proc.stderr}", file=sys.stderr)
        return proc.returncode
    render = subprocess.run(
        ["node", str(SKILL / "scripts/render-diagram.mjs"), str(drawio), "--width-in=7"],
        cwd=ROOT, capture_output=True, text=True)
    print(f"[render] {slug}: exit {render.returncode}")
    if render.stdout.strip():
        print(render.stdout.strip())
    if render.stderr.strip():
        print(render.stderr.strip(), file=sys.stderr)
    return render.returncode


def build_figure(slug: str) -> None:
    _, _, _, drawio, work, old, fn, alt = figure_paths(slug)
    f = fn()
    f.save(str(drawio), name=slug)


def main() -> int:
    failures = []
    for slug, *_ in FIGURES:
        rc = build_one(slug)
        if rc != 0:
            failures.append(slug)
    print(f"\nGenerated {len(FIGURES) - len(failures)}/{len(FIGURES)} figures.")
    if failures:
        print("Needs attention:", ", ".join(failures))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
