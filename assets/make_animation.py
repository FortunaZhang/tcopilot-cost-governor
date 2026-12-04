#!/usr/bin/env python3
"""Build governor-run.svg: an animated, illustrative replay of one agent run with and without the governor.
Pure CSS animation inside the SVG (no script), so it plays when embedded as an image on GitHub.
usage: make_animation.py [--static]   (--static writes the final frame, for layout checks)"""
import sys
STATIC = "--static" in sys.argv
T = 18.0                       # loop length, seconds; turn n ends at second n
TURNS, UNIT, BUDGET = 12, 40, 10          # px per cost unit; budget in cost units
BG, FG, DIM, GREEN, RED, AMBER, BLUE, LINE = "#0d1117", "#e6edf3", "#8b949e", "#3fb950", "#f85149", "#d29922", "#58a6ff", "#30363d"

# cumulative cost after each turn (cost units; one full-price turn = 1)
cost_a = [float(n) for n in range(1, TURNS + 1)]                     # no governor: full price every turn
step_b = [1, 1, 1, 1, 1, 1, 1, .45, .45, .45, .15, .15]              # effort lowered after turn 7; tier capped after turn 10
SWITCH = 0.30                                                        # one-time cost of changing model (cache rebuilt)
cost_b, c = [], 0.0
for i, s in enumerate(step_b):
    c += s + (SWITCH if i == 10 else 0); cost_b.append(round(c, 2))
tiles_a = [GREEN] * 3 + [RED] * 9
tiles_b = [GREEN] * 3 + [RED] * 4 + [GREEN] * 5

css, body, n = [], [], 0
def pct(t): return f"{100 * t / T:.2f}%"
def anim(frames, prop):
    """frames: [(second, value)] -> a class whose property follows the frames, then resets at loop end."""
    global n; n += 1; name = f"k{n}"
    if STATIC:
        css.append(f".{name}{{{prop}:{frames[-1][1]}}}"); return name
    kf = "".join(f"{pct(t)}{{{prop}:{v}}}" for t, v in frames)
    kf += f"{pct(T - 0.6)}{{{prop}:{frames[-1][1]}}}100%{{{prop}:{frames[0][1]}}}"
    css.append(f"@keyframes {name}{{{kf}}}.{name}{{animation:{name} {T}s linear infinite}}"); return name
def show(t0, t1=None):
    """opacity 0 -> 1 at t0 (and back to 0 at t1 if given)."""
    f = [(0, 0), (max(t0 - .01, 0), 0), (t0 + .25, 1)]
    if t1: f += [(t1, 1), (t1 + .25, 0)]
    if STATIC and t1: f = [(0, 0)]
    return anim(f, "opacity")
def text(x, y, s, size=14, fill=FG, cls="", anchor="start", weight=400):
    body.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" class="{cls}">{s}</text>')

def row(y, label, tiles, cost, color):
    text(30, y, label, 16, FG, weight=600)
    for i, col in enumerate(tiles):                                   # turn tiles
        body.append(f'<rect x="{30 + i * 34}" y="{y + 14}" width="28" height="28" rx="5" fill="{col}" class="{show(i + .2)}"/>')
        text(44 + i * 34, y + 33, str(i + 1), 11, BG, show(i + .2), "middle", 700)
    bx, by = 470, y + 18                                              # cost bar
    body.append(f'<rect x="{bx}" y="{by}" width="{12.4 * UNIT}" height="20" rx="4" fill="{LINE}"/>')
    frames = [(0, "scaleX(0)")] + [(i + 1, f"scaleX({v / cost[-1]:.4f})") for i, v in enumerate(cost)]
    body.append(f'<rect x="{bx}" y="{by}" width="{cost[-1] * UNIT:.0f}" height="20" rx="4" fill="{color}" class="bar {anim(frames, "transform")}"/>')
    body.append(f'<line x1="{bx + BUDGET * UNIT}" y1="{by - 8}" x2="{bx + BUDGET * UNIT}" y2="{by + 28}" stroke="{FG}" stroke-width="2" stroke-dasharray="4 3"/>')

text(30, 38, "One agent run, with and without the governor", 20, FG, weight=700)
text(30, 60, "Illustrative replay. Each tile is one turn: green = progress, red = the same failing call again.", 13, DIM)
text(470 + BUDGET * UNIT, 92, "budget", 12, FG, anchor="middle")
text(470, 92, "cost so far", 12, DIM)
row(110, "Without a governor", tiles_a, cost_a, RED)
text(470, 172, "Over budget, still stuck", 14, RED, show(12.2), weight=600)
row(205, "With the governor", tiles_b, cost_b, GREEN)
text(470, 267, "Finished and verified, under budget", 14, GREEN, show(12.2), weight=600)

text(30, 315, "Intervention ladder", 16, FG, weight=600)                 # ladder chips
chips = [("Warn", 6, AMBER), ("Lower effort", 7, BLUE), ("Cap model tier", 10, BLUE), ("Pause and ask", None, DIM), ("Stop at budget", None, DIM)]
x = 30
for name, t, col in chips:
    w = 26 + 8.2 * len(name)
    body.append(f'<rect x="{x}" y="328" width="{w:.0f}" height="34" rx="17" fill="none" stroke="{LINE}" stroke-width="2"/>')
    if t: body.append(f'<rect x="{x}" y="328" width="{w:.0f}" height="34" rx="17" fill="{col}" class="{show(t)}"/>')
    text(x + w / 2, 350, name, 14, FG if t else DIM, anchor="middle", weight=600)
    x += w + 26
    if name != chips[-1][0]: text(x - 13, 350, "&#8250;", 18, DIM, anchor="middle")
text(x - 14, 350, "(not needed in this run)", 12, DIM)

caps = [(0.2, 3, "Turns 1 to 3: both runs make progress at full price."),
        (3, 6, "Turns 4 to 6: the same failing call repeats. Nothing changes, the cost keeps rising."),
        (6, 7, "3rd repeat: WARN. The agent is told which pattern it is in and asked to try another approach."),
        (7, 10, "4th repeat: LOWER EFFORT. Same model, prompt cache kept, each turn now costs 0.45x."),
        (10, 12.2, "Progress, but still costly: CAP THE MODEL TIER. One-time switch cost, then cheaper turns."),
        (12.2, None, "Same task, same budget: one run finishes, the other is still paying for the loop.")]
for t0, t1, s in caps: text(30, 408, s, 15, FG, show(t0, t1))
text(30, 436, "Effort multiplier (0.45x) is measured on a toy repo. Turn counts and the tier step are illustrative.", 12, DIM)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 460" width="1000" height="460" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">'
       f'<style>.bar{{transform-box:fill-box;transform-origin:left center}}{"".join(css)}</style>'
       f'<rect width="1000" height="460" rx="12" fill="{BG}"/>{"".join(body)}</svg>')
out = "governor-run-static.svg" if STATIC else "governor-run.svg"
open(out, "w").write(svg); print(out, len(svg), "bytes", "| cost_b", cost_b)
