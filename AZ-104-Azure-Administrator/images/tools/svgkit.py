"""Tiny SVG drawing kit used by build_diagrams.py.

Every diagram in this course is drawn with these helpers so the whole
deck shares one visual language (colors, fonts, arrows, boxes).
"""
import html
import os

FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "Consolas, 'Cascadia Mono', 'Courier New', monospace"
INK = "#201F1E"
BODY = "#323130"
MUTED = "#605E5C"

# name: (strong stroke / solid fill, light fill)
C = {
    "blue": ("#0078D4", "#EFF6FC"),
    "navy": ("#243A5E", "#E9EDF4"),
    "teal": ("#00786B", "#E5F4F2"),
    "green": ("#107C10", "#EAF5EA"),
    "red": ("#C50F1F", "#FDECEE"),
    "orange": ("#C04E0C", "#FDF1E8"),
    "purple": ("#5C2E91", "#F3EEF9"),
    "gray": ("#605E5C", "#F5F4F3"),
    "gold": ("#8A6100", "#FFF6D6"),
}


def esc(s):
    return html.escape(str(s), quote=True)


def col(c):
    if c in C:
        return C[c][0]
    return {"white": "#FFFFFF", "ink": INK, "body": BODY, "muted": MUTED}.get(c, c)


def tw(text, size, mono=False):
    """Rough text width estimate in px."""
    return len(str(text)) * size * (0.61 if mono else 0.54)


class D:
    def __init__(self, name, w, h, title):
        self.name, self.w, self.h, self.title = name, w, h, title
        self.p = []

    # ---------- primitives ----------
    def add(self, s):
        self.p.append(s)

    def rect(self, x, y, w, h, color="blue", rx=10, dash=False, sw=2, solid=False, fill=None):
        st, lt = C[color]
        f = st if solid else (fill or lt)
        d = ' stroke-dasharray="9 6"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" stroke="{st}" stroke-width="{sw}"{d}/>')

    def line(self, pts, color="gray", sw=2, dash=False):
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        da = ' stroke-dasharray="7 6"' if dash else ""
        self.add(f'<path d="{d}" fill="none" stroke="{col(color)}" stroke-width="{sw}"{da} stroke-linejoin="round"/>')

    def text(self, x, y, t, size=18, weight=400, color="ink", anchor="middle", mono=False,
             italic=False, halo=False, rot=None, lh=1.28):
        lines = list(t) if isinstance(t, (list, tuple)) else str(t).split("\n")
        fam = MONO if mono else FONT
        extra = ' font-style="italic"' if italic else ""
        if halo:
            extra += ' paint-order="stroke" stroke="#FFFFFF" stroke-width="6" stroke-linejoin="round"'
        if mono:
            extra += ' xml:space="preserve"'
        if rot is not None:
            extra += f' transform="rotate({rot} {x} {y})"'
        spans = []
        for i, ln in enumerate(lines):
            dy = "0" if i == 0 else f"{lh}em"
            spans.append(f'<tspan x="{x}" dy="{dy}">{esc(ln) if ln else chr(160)}</tspan>')
        self.add(f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
                 f'fill="{col(color)}" text-anchor="{anchor}"{extra}>{"".join(spans)}</text>')

    def box(self, x, y, w, h, title="", lines=(), color="blue", ts=20, ls=15, solid=False, rx=10,
            sw=2, dash=False, sub=None, align="middle", mono=False, valign="middle", lcolor=None):
        self.rect(x, y, w, h, color, rx=rx, solid=solid, sw=sw, dash=dash)
        if isinstance(lines, str):
            lines = lines.split("\n")
        lines = list(lines)
        tl = title.split("\n") if title else []
        subl = [sub] if sub else []
        hgt = len(tl) * ts * 1.2 + len(subl) * (ls + 2) * 1.3 + (len(lines) * ls * 1.32 + (6 if lines else 0))
        top = y + (h - hgt) / 2 if valign == "middle" else y + 16
        tx = x + w / 2 if align == "middle" else x + 16
        tcol = "white" if solid else C[color][0]
        bcol = "white" if solid else (lcolor or BODY)
        cy = top
        for t in tl:
            self.text(tx, cy + ts * 0.9, t, ts, 700, tcol, align)
            cy += ts * 1.2
        for s in subl:
            self.text(tx, cy + (ls + 2) * 0.95, s, ls + 2, 600, tcol if solid else INK, align)
            cy += (ls + 2) * 1.3
        if lines:
            cy += 6
            for ln in lines:
                self.text(tx, cy + ls * 0.95, ln, ls, 400, bcol, align, mono=mono)
                cy += ls * 1.32

    def group(self, x, y, w, h, label, color="gray", dash=True, ls=15, fill="#FFFFFF", sw=2):
        st, lt = C[color]
        d = ' stroke-dasharray="9 6"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{st}" stroke-width="{sw}"{d}/>')
        lw = tw(label, ls) + 24
        self.add(f'<rect x="{x + 16}" y="{y - 14}" width="{lw}" height="28" rx="14" fill="{st}"/>')
        self.text(x + 16 + lw / 2, y + 5, label, ls, 600, "white")

    def arrow(self, pts, color="gray", label=None, dash=False, both=False, sw=2.5, lpos=None,
              ls=14, lcolor=None, head=True, lanchor="middle", lweight=600):
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        da = ' stroke-dasharray="8 6"' if dash else ""
        me = f' marker-end="url(#ah-{color})"' if head else ""
        ms = f' marker-start="url(#ah-{color})"' if both else ""
        self.add(f'<path d="{d}" fill="none" stroke="{col(color)}" stroke-width="{sw}"{da}{me}{ms} stroke-linejoin="round"/>')
        if label:
            if lpos is None:
                (x1, y1), (x2, y2) = pts[0], pts[1]
                lpos = ((x1 + x2) / 2, (y1 + y2) / 2 - 9)
            self.text(lpos[0], lpos[1], label, ls, lweight, lcolor or color, lanchor, halo=True)

    def pill(self, cx, cy, t, color="blue", size=15, solid=True, w=None, weight=600, mono=False):
        w = w or tw(t, size, mono) + 28
        h = size * 2
        st, lt = C[color]
        f = st if solid else lt
        self.add(f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{h / 2}" fill="{f}" stroke="{st}" stroke-width="1.5"/>')
        self.text(cx, cy + size * 0.36, t, size, weight, "white" if solid else st, mono=mono)
        return w

    def badge(self, cx, cy, n, color="blue", r=16, size=17):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col(color)}"/>')
        self.text(cx, cy + size * 0.36, str(n), size, 700, "white")

    def plus(self, cx, cy, color="gray", size=40):
        self.text(cx, cy + size * 0.35, "+", size, 700, color)

    # ---------- glyphs ----------
    def person(self, cx, cy, s=1.0, color="purple"):
        c = col(color)
        self.add(f'<circle cx="{cx}" cy="{cy - 9 * s}" r="{8 * s}" fill="{c}"/>')
        self.add(f'<path d="M{cx - 14 * s},{cy + 16 * s} a{14 * s},{14 * s} 0 0 1 {28 * s},0 z" fill="{c}"/>')

    def server(self, cx, cy, s=1.0, color="navy"):
        c = col(color)
        w, h = 34 * s, 44 * s
        x, y = cx - w / 2, cy - h / 2
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{4 * s}" fill="#FFFFFF" stroke="{c}" stroke-width="2"/>')
        for i in range(3):
            yy = y + (10 + i * 12) * s
            self.add(f'<line x1="{x + 6 * s}" y1="{yy}" x2="{x + w - 12 * s}" y2="{yy}" stroke="{c}" stroke-width="2"/>')
            self.add(f'<circle cx="{x + w - 7 * s}" cy="{yy}" r="{2 * s}" fill="{c}"/>')

    def vm(self, cx, cy, s=1.0, color="blue"):
        c = col(color)
        w, h = 46 * s, 32 * s
        x, y = cx - w / 2, cy - h / 2 - 4 * s
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{3 * s}" fill="{c}"/>')
        self.add(f'<rect x="{x + 4 * s}" y="{y + 4 * s}" width="{w - 8 * s}" height="{h - 8 * s}" rx="{2 * s}" fill="#FFFFFF" opacity="0.25"/>')
        self.add(f'<rect x="{cx - 4 * s}" y="{y + h}" width="{8 * s}" height="{6 * s}" fill="{c}"/>')
        self.add(f'<rect x="{cx - 14 * s}" y="{y + h + 6 * s}" width="{28 * s}" height="{3 * s}" rx="1" fill="{c}"/>')

    def cyl(self, cx, cy, w=24, h=30, color="teal"):
        c = col(color)
        lt = C[color][1] if color in C else "#FFFFFF"
        rx, ry = w / 2, w / 6
        top, bot = cy - h / 2, cy + h / 2
        self.add(f'<path d="M{cx - rx},{top} L{cx - rx},{bot} A{rx},{ry} 0 0 0 {cx + rx},{bot} L{cx + rx},{top}" fill="{lt}" stroke="{c}" stroke-width="2"/>')
        self.add(f'<ellipse cx="{cx}" cy="{top}" rx="{rx}" ry="{ry}" fill="{c}"/>')

    def globe(self, cx, cy, r=26, color="blue"):
        c = col(color)
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FFFFFF" stroke="{c}" stroke-width="2.5"/>')
        self.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{r * 0.45}" ry="{r}" fill="none" stroke="{c}" stroke-width="2"/>')
        self.add(f'<line x1="{cx - r}" y1="{cy}" x2="{cx + r}" y2="{cy}" stroke="{c}" stroke-width="2"/>')
        self.add(f'<path d="M{cx - r * 0.87},{cy - r * 0.5} H{cx + r * 0.87} M{cx - r * 0.87},{cy + r * 0.5} H{cx + r * 0.87}" stroke="{c}" stroke-width="1.5"/>')

    def lock(self, cx, cy, s=1.0, color="orange"):
        c = col(color)
        self.add(f'<path d="M{cx - 8 * s},{cy - 2 * s} v{-7 * s} a{8 * s},{8 * s} 0 0 1 {16 * s},0 v{7 * s}" fill="none" stroke="{c}" stroke-width="{3 * s}"/>')
        self.add(f'<rect x="{cx - 13 * s}" y="{cy - 2 * s}" width="{26 * s}" height="{20 * s}" rx="{3 * s}" fill="{c}"/>')

    def check(self, cx, cy, color="green", r=14):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col(color)}"/>')
        self.add(f'<path d="M{cx - r * 0.45},{cy} l{r * 0.32},{r * 0.35} l{r * 0.6},{-r * 0.7}" fill="none" stroke="#FFFFFF" stroke-width="{r * 0.22}" stroke-linecap="round" stroke-linejoin="round"/>')

    def cross(self, cx, cy, color="red", r=14):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col(color)}"/>')
        k = r * 0.38
        self.add(f'<path d="M{cx - k},{cy - k} L{cx + k},{cy + k} M{cx + k},{cy - k} L{cx - k},{cy + k}" stroke="#FFFFFF" stroke-width="{r * 0.22}" stroke-linecap="round"/>')

    # ---------- output ----------
    def save(self, outdir):
        markers = []
        for k, (st, _) in C.items():
            markers.append(
                f'<marker id="ah-{k}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="4.2" markerHeight="4.2" '
                f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{st}"/></marker>')
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
            f'role="img" aria-labelledby="t">\n<title id="t">{esc(self.title)}</title>\n'
            f'<defs>{"".join(markers)}</defs>\n'
            f'<rect width="{self.w}" height="{self.h}" fill="#FFFFFF"/>\n' + "\n".join(self.p) + "\n</svg>\n"
        )
        path = os.path.join(outdir, self.name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
        return path
