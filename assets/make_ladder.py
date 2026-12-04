#!/usr/bin/env python3
"""Build ladder.svg: the five intervention steps as a staircase, with the trigger and the per-turn cost after each."""
BG, FG, DIM, GREEN, RED, AMBER, BLUE, LINE, CARD = "#0d1117", "#e6edf3", "#8b949e", "#3fb950", "#f85149", "#d29922", "#58a6ff", "#30363d", "#161b22"
W, H = 1000, 470
b = []
def t(x, y, s, size=13, col=FG, anchor="start", weight=400):
    b.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>')

t(30, 36, "One ladder, cheapest step first", 20, weight=700)
t(30, 58, "The governor moves up one step only when the step below did not fix the run.", 13, DIM)

# (name, colour, trigger, action, bar fraction of full price or None, bar label, note)
steps = [
 ("1  Warn",           AMBER, "3 identical calls",        "Names the pattern",        1.00, "1.00x", "price unchanged, loop ends sooner"),
 ("2  Lower effort",   BLUE,  "4 repeats, or costly progress", "Same model, cache kept", 0.45, "0.45x", "measured: max to medium effort"),
 ("3  Cap model tier", BLUE,  "still costly, and the switch pays back", "Router stays on a cheaper tier", 0.15, "0.15x", "down to 0.02x on the smallest model"),
 ("4  Pause",          RED,   "6 identical calls",        "Asks the developer",       None, "on hold", "no spend while a human decides"),
 ("5  Stop",           RED,   "budget ceiling reached",   "Ends the run",             None, "ended",   "the only hard limit"),
]
CW, GAP, CH, X0, YB, RISE = 178, 12, 215, 31, 175, 22
def wrap(s, n=24):
    line, lines = "", []
    for w in s.split():
        if line and len(line) + len(w) + 1 > n: lines.append(line); line = w
        else: line = (line + " " + w).strip()
    return lines + [line]
for i, (name, col, trig, act, frac, lab, note) in enumerate(steps):
    x, y = X0 + i * (CW + GAP), YB - i * RISE
    b.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{CH + i * RISE}" rx="10" fill="{CARD}" stroke="{LINE}" stroke-width="2"/>')
    b.append(f'<rect x="{x}" y="{y}" width="{CW}" height="6" rx="3" fill="{col}"/>')
    t(x + 14, y + 34, name, 17, col, weight=700)
    t(x + 14, y + 58, "WHEN", 10, DIM, weight=700)
    for j, ln in enumerate(wrap(trig)): t(x + 14, y + 75 + j * 16, ln, 12.5)
    t(x + 14, y + 115, "DOES", 10, DIM, weight=700)
    for j, ln in enumerate(wrap(act)): t(x + 14, y + 132 + j * 16, ln, 12.5)
    by = YB + CH - 52                                   # cost row sits on a common baseline
    t(x + 14, by - 8, "COST PER TURN AFTER", 10, DIM, weight=700)
    b.append(f'<rect x="{x + 14}" y="{by}" width="150" height="14" rx="4" fill="{LINE}"/>')
    if frac: b.append(f'<rect x="{x + 14}" y="{by}" width="{150 * frac:.0f}" height="14" rx="4" fill="{col}"/>')
    t(x + 14, by + 34, lab, 15, col if frac else DIM, weight=700)
    if i < 4:                                           # chevron to the next step
        t(x + CW + GAP / 2, y + 30, "&#8250;", 22, DIM, "middle")
# notes under the cards
for i, s in enumerate(steps):
    x = X0 + i * (CW + GAP)
    words, line, lines = s[6].split(), "", []
    for w in words:
        if len(line) + len(w) > 26: lines.append(line); line = w
        else: line = (line + " " + w).strip()
    lines.append(line)
    for j, ln in enumerate(lines): t(x + 14, YB + CH + 22 + j * 16, ln, 12, DIM)
t(30, H - 14, "Per-turn cost is relative to the start of the run (largest model, maximum effort), from small toy-repo runs.", 12, DIM)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">'
       f'<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>{"".join(b)}</svg>')
open("ladder.svg", "w").write(svg); print("ladder.svg", len(svg), "bytes")
