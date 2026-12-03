"""Draw assets/banner.svg, the blueprint title sheet at the top of the README.

GitHub shows README images without web fonts, so each letter is drawn as an outline
of osifont, the ISO 3098 lettering that hyrivera.com uses.

Usage:
    uv run --with fonttools scripts/banner.py path/to/osifont-lgpl3fe.ttf

The font is at https://github.com/hikikomori82/osifont (LGPL 3 with the GPL font exception).
"""

import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FIELD = "#0a1f44"
LINE = "#e4ecf7"
MARK = "#ffd23f"

W, H = 1200, 420
OUTER = 12
INNER = 40

font = TTFont(sys.argv[1])
glyphs = font.getGlyphSet()
cmap = font.getBestCmap()
upm = font["head"].unitsPerEm
cap = font["OS/2"].sCapHeight / upm


def width(text: str, size: float, tracking: float = 0) -> float:
    advance = sum(glyphs[cmap[ord(c)]].width for c in text) * size / upm
    return advance + tracking * size * (len(text) - 1)


def lettering(text: str, x: float, y: float, size: float, *, tracking: float = 0,
              anchor: str = "start", fill: str = LINE, opacity: float = 1) -> str:
    """One <path> for a line of text. (x, y) is the baseline at the anchor."""
    if anchor == "middle":
        x -= width(text, size, tracking) / 2
    elif anchor == "end":
        x -= width(text, size, tracking)
    scale = size / upm
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in text:
        glyph = glyphs[cmap[ord(c)]]
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += glyph.width * scale + tracking * size
    extra = f' fill-opacity="{opacity}"' if opacity != 1 else ""
    return f'<path fill="{fill}"{extra} d="{pen.getCommands()}"/>'


def line(x1, y1, x2, y2, *, stroke=LINE, w=1.2, opacity=1.0) -> str:
    extra = f' stroke-opacity="{opacity}"' if opacity != 1 else ""
    return f'<path stroke="{stroke}" stroke-width="{w}"{extra} d="M{x1} {y1}L{x2} {y2}"/>'


def arrow(x: float, y: float, direction: int) -> str:
    """Filled dimension arrowhead with its tip at (x, y). direction 1 points right."""
    back = x - 13 * direction
    return f'<path fill="{MARK}" d="M{x} {y}L{back} {y - 3.6}L{back} {y + 3.6}Z"/>'


parts: list[str] = []

# Sheet border, with zone marks between the two frames.
parts.append(f'<rect x="{OUTER}" y="{OUTER}" width="{W - 2 * OUTER}" height="{H - 2 * OUTER}" '
             f'fill="none" stroke="{LINE}" stroke-width="1" stroke-opacity=".45"/>')
parts.append(f'<rect x="{INNER}" y="{INNER}" width="{W - 2 * INNER}" height="{H - 2 * INNER}" '
             f'fill="none" stroke="{LINE}" stroke-width="2.4"/>')

COLS, ROWS = 8, 4
col_w = (W - 2 * INNER) / COLS
row_h = (H - 2 * INNER) / ROWS
for i in range(1, COLS):
    x = INNER + i * col_w
    parts.append(line(x, OUTER, x, INNER, opacity=0.45, w=1))
    parts.append(line(x, H - INNER, x, H - OUTER, opacity=0.45, w=1))
for i in range(1, ROWS):
    y = INNER + i * row_h
    parts.append(line(OUTER, y, INNER, y, opacity=0.45, w=1))
    parts.append(line(W - INNER, y, W - OUTER, y, opacity=0.45, w=1))
for i in range(COLS):
    x = INNER + (i + 0.5) * col_w
    label = str(COLS - i)
    parts.append(lettering(label, x, OUTER + 20, 14, anchor="middle", opacity=0.6))
    parts.append(lettering(label, x, H - OUTER - 8, 14, anchor="middle", opacity=0.6))
for i in range(ROWS):
    y = INNER + (i + 0.5) * row_h + 5
    label = "DCBA"[i]
    parts.append(lettering(label, OUTER + 14, y, 14, anchor="middle", opacity=0.6))
    parts.append(lettering(label, W - OUTER - 14, y, 14, anchor="middle", opacity=0.6))

# Name, with dimension A drawn across it.
NAME = "HECTOR RIVERA"
NAME_X, NAME_Y, NAME_SIZE, NAME_TRACK = 84, 216, 112, 0.035
name_w = width(NAME, NAME_SIZE, NAME_TRACK)
name_top = NAME_Y - cap * NAME_SIZE
parts.append(lettering(NAME, NAME_X, NAME_Y, NAME_SIZE, tracking=NAME_TRACK))

DIM_Y = 92
DIM_TEXT = "A  IN SERVICE SINCE 2017"
dim_w = width(DIM_TEXT, 17, 0.09)
dim_mid = NAME_X + name_w / 2
for x in (NAME_X, NAME_X + name_w):
    parts.append(line(x, DIM_Y - 9, x, name_top - 10, stroke=MARK, w=1.1))
parts.append(line(NAME_X + 2, DIM_Y, dim_mid - dim_w / 2 - 16, DIM_Y, stroke=MARK, w=1.1))
parts.append(line(dim_mid + dim_w / 2 + 16, DIM_Y, NAME_X + name_w - 2, DIM_Y, stroke=MARK, w=1.1))
parts.append(arrow(NAME_X, DIM_Y, -1))
parts.append(arrow(NAME_X + name_w, DIM_Y, 1))
parts.append(lettering(DIM_TEXT, dim_mid, DIM_Y + 6, 17, tracking=0.09, anchor="middle", fill=MARK))

parts.append(lettering("SOFTWARE ENGINEER", NAME_X, 274, 40, tracking=0.2))
parts.append(lettering("SYSTEMS DRAWN FIRST.  BUILT TO SPEC.  CHECKED BEFORE MERGE.",
                       NAME_X, 336, 17, tracking=0.09, opacity=0.72))

# Compass mark from hyrivera.com. The yellow arc is drawn once when the image loads, on top of
# a faint arc that stays in view if a renderer stops the animation at its first frame.
ARC = "M9.8 43.4Q24 49.5 38.2 43.4"
MARK_SCALE = 3.5
mark_x = 1062 - 24 * MARK_SCALE
mark_y = 64
parts.append(
    f'<g transform="translate({mark_x} {mark_y}) scale({MARK_SCALE})" fill="none" stroke="{LINE}" '
    f'stroke-width=".9" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M24 2v4"/><circle cx="24" cy="9" r="3"/>'
    '<path d="M22.6 11.7 11 40M25.4 11.7 37 40"/><path d="M17 25.5h14"/>'
    '<path d="M11 40l-1.2 3.4M37 40l1.2 3.4"/>'
    f'<path stroke-opacity=".35" d="{ARC}"/>'
    f'<path class="arc" pathLength="1" stroke="{MARK}" stroke-width="1.1" d="{ARC}"/>'
    '</g>'
)

# Title block, in the lower right corner of the frame.
TB_X, TB_Y = 790, 268
TB_R, TB_B = W - INNER, H - INNER
TB_MID = TB_X + 238
ROW = (TB_B - TB_Y) / 2
parts.append(f'<path fill="none" stroke="{LINE}" stroke-width="1.6" '
             f'd="M{TB_X} {TB_B}V{TB_Y}H{TB_R}M{TB_X} {TB_Y + ROW}H{TB_R}M{TB_MID} {TB_Y}V{TB_B}"/>')
cells = [
    (TB_X, TB_Y, "TITLE", "GITHUB PROFILE"),
    (TB_MID, TB_Y, "DRAWN", "H. RIVERA"),
    (TB_X, TB_Y + ROW, "LOCATION", "GREATER ORLANDO, FL"),
    (TB_MID, TB_Y + ROW, "SHEET", "1 OF 1"),
]
for x, y, label, value in cells:
    parts.append(lettering(label, x + 10, y + 17, 11, tracking=0.12, opacity=0.6))
    parts.append(lettering(value, x + 10, y + 42, 17, tracking=0.07))

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Hector Rivera, software engineer</title>
<desc id="d">A blueprint title sheet. Systems drawn first. Built to spec. Checked before merge. Greater Orlando, Florida.</desc>
<style>
.arc{{stroke-dasharray:1;animation:sweep 1.4s cubic-bezier(.62,.04,.18,1) .5s both}}
@keyframes sweep{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
@media (prefers-reduced-motion:reduce){{.arc{{animation:none}}}}
</style>
<rect width="{W}" height="{H}" fill="{FIELD}"/>
{chr(10).join(parts)}
</svg>
"""

out = Path(__file__).resolve().parent.parent / "assets" / "banner.svg"
out.parent.mkdir(exist_ok=True)
out.write_text(svg)
print(f"{out} {len(svg) / 1024:.1f} kB, name width {name_w:.0f}")
