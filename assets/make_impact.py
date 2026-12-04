#!/usr/bin/env python3
"""Build impact.svg: cost of the same verified bug fix under four settings (toy-repo runs, 2 runs per setting)."""
BG, FG, DIM, GREEN, RED, LINE = "#0d1117", "#e6edf3", "#8b949e", "#3fb950", "#f85149", "#30363d"
W, H = 1000, 330
rows = [("Largest model, maximum effort", "where an unmanaged run starts", 1.000, "baseline", RED),
        ("Largest model, medium effort",  "lower effort only",             0.449, "55% lower", GREEN),
        ("Mid-size model, medium effort", "lower effort + smaller model",  0.148, "85% lower", GREEN),
        ("Smallest model, medium effort", "lower effort + smallest model", 0.016, "98% lower", GREEN)]
b = []
def t(x, y, s, size=13, col=FG, anchor="start", weight=400):
    b.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>')
t(30, 36, "Cost of the same verified bug fix", 20, weight=700)
t(30, 58, "Every run below finished the task and passed an independent check. Only the settings changed.", 13, DIM)
BX, BW = 300, 520
for i, (name, sub, frac, lab, col) in enumerate(rows):
    y = 90 + i * 54
    t(30, y + 16, name, 14.5, weight=600); t(30, y + 34, sub, 12, DIM)
    b.append(f'<rect x="{BX}" y="{y}" width="{BW}" height="34" rx="6" fill="{LINE}"/>')
    b.append(f'<rect x="{BX}" y="{y}" width="{max(BW * frac, 6):.0f}" height="34" rx="6" fill="{col}"/>')
    t(BX + BW + 18, y + 16, lab, 17, col if i else DIM, weight=700)
    t(BX + BW + 18, y + 33, f"{frac:.2f}x cost", 12, DIM)
t(30, H - 16, "Claude Opus 5.5, Sonnet 5.5 and Haiku 5.5 on a toy repository, 2 runs per setting. Direction, not a benchmark.", 12, DIM)
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">'
       f'<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>{"".join(b)}</svg>')
open("impact.svg", "w").write(svg); print("impact.svg", len(svg), "bytes")
