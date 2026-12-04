#!/usr/bin/env python3
"""Build architecture.svg: the governor on the tool-call layer, the router on the model-request layer."""
BG, FG, DIM, GREEN, BLUE, LINE, CARD = "#0d1117", "#e6edf3", "#8b949e", "#3fb950", "#58a6ff", "#30363d", "#161b22"
W, H = 1000, 400
b = []
def box(x, y, w, h, title, sub="", stroke=LINE, fill=CARD, tcol=FG, size=17):
    b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
    ty = y + h / 2 + (-4 if sub else size * 0.35)
    b.append(f'<text x="{x + w / 2}" y="{ty}" font-size="{size}" font-weight="700" fill="{tcol}" text-anchor="middle">{title}</text>')
    if sub: b.append(f'<text x="{x + w / 2}" y="{ty + 21}" font-size="13" fill="{DIM}" text-anchor="middle">{sub}</text>')
def arrow(x1, y1, x2, y2, col=DIM, dash=False):
    d = ' stroke-dasharray="6 5"' if dash else ""
    b.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="2.5"{d} marker-end="url(#a{col[1:]})"/>')
def label(x, y, s, col=DIM, anchor="middle", size=13, weight=400):
    b.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>')

label(30, 36, "Where the governor sits", FG, "start", 20, 700)
label(30, 58, "Solid arrows: the normal path of a request. Dashed arrows: what the governor adds.", DIM, "start")

# top row: the normal request path
Y = 90
box(30, Y, 150, 70, "Developer", "gives the task")
box(260, Y, 190, 70, "Coding agent", "plans, calls tools")
box(560, Y, 170, 70, "Model router", "picks the model")
box(815, Y - 34, 160, 38, "Frontier model", size=14)
box(815, Y + 16, 160, 38, "Mid-size model", size=14)
box(815, Y + 66, 160, 38, "Open-weight model", size=14)
arrow(180, Y + 35, 252, Y + 35)
arrow(450, Y + 35, 552, Y + 35); label(505, Y + 24, "model request")
for dy in (-15, 35, 85): arrow(730, Y + 35, 807, Y + dy)

# bottom row: the governor
GY = 260
box(260, GY, 190, 90, "TCOpilot governor", "progress x cost, ladder", GREEN, "#12261a", GREEN)
box(30, GY + 10, 150, 70, "Budget", "session, day, project")
arrow(180, GY + 45, 252, GY + 45, GREEN, True)
arrow(325, Y + 70, 325, GY - 8, GREEN, True);  label(315, 205, "1. sees every", GREEN, "end"); label(315, 222, "tool call", GREEN, "end")
arrow(385, GY, 385, Y + 78, GREEN, True);      label(395, 205, "2. warn, ask", GREEN, "start"); label(395, 222, "or block", GREEN, "start")
b.append(f'<path d="M450 {GY + 45} H645 V{Y + 78}" fill="none" stroke="{GREEN}" stroke-width="2.5" stroke-dasharray="6 5" marker-end="url(#a{GREEN[1:]})"/>')
label(655, 240, "3. cap the", GREEN, "start"); label(655, 257, "model tier", GREEN, "start")
label(560, GY + 78, "Runs on the developer's machine. It never rewrites a request.", DIM, "start", 12)

markers = "".join(f'<marker id="a{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>' for c in (DIM, GREEN))
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">'
       f'<defs>{markers}</defs><rect width="{W}" height="{H}" rx="12" fill="{BG}"/>{"".join(b)}</svg>')
open("architecture.svg", "w").write(svg); print("architecture.svg", len(svg), "bytes")
