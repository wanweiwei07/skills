"""House style shared by every figure, slide and video.

* Text INSIDE figures 16 pt (about 8.5 pt in the paper).  Slide text: cover title 44 pt, slide titles
  32 pt, body 24 pt, secondary (sub-bullets, labels, captions) 20 pt.
* All lines 1.5 pt.  * Formulas typeset by LaTeX.
* Figures are made at the exact size they occupy on a 16:9 slide, either a
  HALF slide (one of two columns under the title) or a FULL slide (the whole
  area under the title). Try HALF first; use FULL when it does not fit.
* Videos default to 1280x720 (720p, 16:9).
* Design standard (references/design.md): ink on white, the colours of the
  logo by name (INK, GREY, RED, BLUE, YELLOW, GREEN, LIGHT), flat fills and
  square boxes. save() warns about everything that breaks it.

Matplotlib plots:

    import sys; sys.path.insert(0, r"<path to project-studio>/scripts")
    import figstyle
    fig, ax = figstyle.figure("half")          # or "full"
    ax.plot(t, q, label=r"$q_1(t)$")
    ax.set_xlabel(r"$t$ [s]")
    figstyle.save(fig, "../imgs/joint_traj.png")

Diagrams and tables:

    fig, ax = figstyle.canvas("full")                    # blank area, in inches
    cell = figstyle.cells("full", ncols=3, nrows=1)      # equal boxes on a grid
    a = figstyle.box(ax, *cell(0, 0), "Camera image")
    b = figstyle.box(ax, *cell(1, 0), "Object pose", emphasis=True)
    figstyle.link(ax, a, b)
    figstyle.save(fig, "../imgs/flow_full.png")
    fig, ax = figstyle.table([["", "Baseline", "Ours"], ["Success [%]", "81", "94"]], bold=[2])

Names of parts on a render or a photo (ink letters with a white glow, no box):

    ax.imshow(img); ax.axis("off")
    figstyle.label(ax, "Gripper", xy=(820, 410), xytext=(1100, 200))
"""
import re
import shutil

# ---- slide geometry (inches); must match slides.py ------------------------
SLIDE_W, SLIDE_H = 13.333, 7.5
MARGIN = 0.25
TITLE_H = 1.4             # title bar, tall enough for the logo on the right
GAP = 0.15
CONTENT_W = SLIDE_W - 2 * MARGIN                    # 12.833
CONTENT_H = SLIDE_H - TITLE_H - MARGIN              # 5.85
HALF_W = (CONTENT_W - GAP) / 2                      # 6.342

SIZES_IN = {
    "full": (CONTENT_W, CONTENT_H),
    "half": (HALF_W, CONTENT_H),
    "cover": (5.2, 6.0),      # picture on the right side of the cover slide
}
DPI = 200                       # pixels per inch for raster figures / renders
VIDEO_SIZE = (1280, 720)        # every video: 720p 16:9

FONT_PT = 16            # text inside figures (plots, diagrams)
SLIDE_COVER_PT = 44     # big title on the first slide
SLIDE_TITLE_PT = 32
SLIDE_BODY_PT = 24
SLIDE_SMALL_PT = 20
LINE_PT = 1.5

# ---- design standard: the house colours (references/design.md) ------------
# Ink on white paper and the colours of the lab logo, used only where they
# mean something. Figure scripts use these names, never a hex code of their
# own and never the colours of the plotting library.
INK = "#202020"       # text, axes, outlines and the first data series
GREY = "#707070"      # second-rank marks: a baseline, a reference line, earlier work
LIGHT = "#D9D9D9"     # fill of inactive parts, row lines of tables; never text or data lines
WHITE = "#FFFFFF"
RED = "#DC0000"       # emphasis (red of the logo): the result the figure is about
BLUE = "#0070C0"      # a second colour, when two things must be told apart
YELLOW = "#FFC000"    # highlight fill (helmet of the logo); a line only on a dark photo
GREEN = "#00B050"     # for what is green in reality or by convention (plants, a y axis)
PALETTE = {"INK": INK, "GREY": GREY, "LIGHT": LIGHT, "WHITE": WHITE,
           "RED": RED, "BLUE": BLUE, "YELLOW": YELLOW, "GREEN": GREEN}
SERIES = (INK, RED, BLUE, GREY)          # data series take these, in this order
LINESTYLES = ("-", "--", "-.", ":")      # series also differ in line style ...
MARKERS = ("o", "s", "^", "D")           # ... or marker shape, never in colour alone
SEQ, DIV = "Greys", "RdBu_r"             # colour maps: light to dark; around a meaningful zero
MIN_TEXT_CONTRAST = 4.5                  # text against its background
MIN_MARK_CONTRAST = 3.0                  # lines and markers against their background


def size_in(layout):
    return SIZES_IN[layout]


def size_px(layout, dpi=DPI):
    if layout == "video":
        return VIDEO_SIZE
    w, h = SIZES_IN[layout]
    return int(round(w * dpi)), int(round(h * dpi))


def apply_matplotlib():
    import matplotlib as mpl
    rc = {
        "font.size": FONT_PT, "axes.titlesize": FONT_PT, "axes.labelsize": FONT_PT,
        "xtick.labelsize": FONT_PT, "ytick.labelsize": FONT_PT,
        "legend.fontsize": FONT_PT, "figure.titlesize": FONT_PT,
        "legend.title_fontsize": FONT_PT, "figure.labelsize": FONT_PT,
        "lines.linewidth": LINE_PT, "axes.linewidth": LINE_PT,
        "patch.linewidth": LINE_PT, "hatch.linewidth": LINE_PT,
        "grid.linewidth": LINE_PT * 0.5,
        "xtick.major.width": LINE_PT, "ytick.major.width": LINE_PT,
        "xtick.minor.width": LINE_PT * 0.67, "ytick.minor.width": LINE_PT * 0.67,
        "lines.markeredgewidth": LINE_PT,
        "savefig.dpi": DPI, "figure.dpi": 100,
        # thin outer padding: the plot fills the picture
        "figure.constrained_layout.h_pad": 0.02, "figure.constrained_layout.w_pad": 0.02,
        "font.family": "sans-serif",
        "font.sans-serif": ["TeX Gyre Heros", "Arial", "Helvetica", "DejaVu Sans"],
        # design standard: series in ink, red, blue and grey; a legend
        # without a box; light grid lines
        "axes.prop_cycle": _series_cycle(),
        "legend.frameon": False, "legend.fancybox": False, "legend.shadow": False,
        "legend.framealpha": 1.0, "legend.edgecolor": INK,
        "grid.color": LIGHT,
    }
    if shutil.which("latex"):
        # formulas (and labels) typeset by real LaTeX, sans text like the slides
        # (matplotlib itself loads helvet for the sans-serif text)
        rc.update({
            "text.usetex": True,
            # tick numbers ($\mathdefault{..}$) in the sans text font, like all other text
            "text.latex.preamble": r"\usepackage{amsmath,amssymb,bm}"
                                   r"\renewcommand{\mathdefault}[1]{\text{#1}}",
            "font.sans-serif": ["Helvetica"],
        })
    else:
        rc.update({"mathtext.fontset": "cm"})
    mpl.rcParams.update(rc)


def _series_cycle():
    """Data series take ink, red, blue and grey in turn. (Only the colour is
    cycled: a cycled line style would also change lines that are given a
    colour by hand. series() and points() add the line style and the marker.)"""
    from cycler import cycler
    return cycler(color=list(SERIES))


def figure(layout="half", **kw):
    """plt.subplots() at the exact slide size of ``layout`` with house style."""
    import matplotlib.pyplot as plt
    apply_matplotlib()
    kw.setdefault("layout", "constrained")
    return plt.subplots(figsize=size_in(layout), **kw)


# first words that must stay as written (names spelled in lower case)
KEEP_LOWER = {"one", "e.g.", "i.e.", "vs.", "etc.", "pip", "numpy", "matplotlib", "python-pptx"}


def cap_first(text):
    """Capitalize the first letter of a label / caption / bullet ("joint angle"
    -> "Joint angle"). Left alone: text starting with math ($...$) or a LaTeX
    command, a number or symbol, a word with inner capitals (iPhone, mAP) or a
    word in KEEP_LOWER."""
    import re
    m = re.match(r"(\s*)([A-Za-z][\w.\-]*)", text)
    if not m:
        return text
    word = m.group(2)
    if word[0].isupper() or word.lower() in KEEP_LOWER or any(c.isupper() for c in word[1:]):
        return text
    i = m.start(2)
    return text[:i] + text[i].upper() + text[i + 1:]


def unify_text(fig, size=FONT_PT):
    """Every piece of text in the figure at one size (titles, labels, ticks,
    legends, annotations, colorbars, offset text). Returns what was changed."""
    from matplotlib.text import Text
    changed = []
    fig.draw_without_rendering()                    # create tick labels etc.
    for ax in fig.axes:                             # ticks are rebuilt on draw: set at the source
        for axis in (ax.xaxis, ax.yaxis):
            labels = axis.get_ticklabels(which="both")
            sizes = {round(l.get_fontsize(), 2) for l in labels if l.get_text()}
            if sizes - {float(size)}:
                changed.append((f"{axis.axis_name} ticks", f"{max(sizes - {float(size)}):g} pt"))
                ax.tick_params(axis=axis.axis_name, which="both", labelsize=size)
    ticks = {id(l) for ax in fig.axes for axis in (ax.xaxis, ax.yaxis)
             for l in axis.get_ticklabels(which="both")}
    for t in fig.findobj(Text):
        if not (t.get_visible() and t.get_text().strip()):
            continue
        if abs(t.get_fontsize() - size) > 0.01:
            changed.append((t.get_text()[:30], f"{t.get_fontsize():g} pt"))
            t.set_fontsize(size)
        if id(t) not in ticks:                      # labels, legends, annotations, titles
            new = cap_first(t.get_text())
            if new != t.get_text():
                changed.append((t.get_text()[:30], "capitalized"))
                t.set_text(new)
    return changed


# Arrows: open head drawn with two lines ("->"), never a filled black head.
#   ax.annotate("Contact", xy=(x, y), xytext=(tx, ty), arrowprops=figstyle.ARROW)
#   ax.annotate("", xy=end, xytext=start, arrowprops=figstyle.ARROW)   # arrow only
ARROW = dict(arrowstyle="->,head_length=0.6,head_width=0.3", lw=LINE_PT,
             color="#202020", shrinkA=2, shrinkB=2)


def unify_arrows(fig):
    """Turn every filled arrow head into the open two-line head ("->"), lines
    1.5 pt. Returns notes on what was changed (ax.arrow polygons cannot be
    converted: they are reported so they get redrawn with ARROW)."""
    from matplotlib.patches import ArrowStyle, FancyArrow, FancyArrowPatch
    A = ArrowStyle
    to_open = {A.CurveFilledB: "->", A.Simple: "->", A.Fancy: "->", A.Wedge: "->",
               A.CurveFilledA: "<-", A.CurveFilledAB: "<->"}
    from matplotlib.text import Annotation
    notes = []
    patches = fig.findobj(FancyArrowPatch)           # annotation arrows are not children
    patches += [a.arrow_patch for a in fig.findobj(Annotation) if a.arrow_patch is not None]
    for p in patches:
        style = p.get_arrowstyle()
        for cls, new in to_open.items():
            if type(style) is cls:
                p.set_arrowstyle(new + ",head_length=0.6,head_width=0.3")
                p.set_linewidth(LINE_PT)
                p.set_fill(False)
                notes.append(("arrow", "open head"))
                break
    n_poly = len(fig.findobj(FancyArrow))
    if n_poly:
        print(f"figstyle: WARNING {n_poly} ax.arrow() arrow(s) have filled heads; draw them with "
              f"ax.annotate('', xy=end, xytext=start, arrowprops=figstyle.ARROW)")
    return notes


# No large empty space: the content must reach close to two opposite edges
# (span) and cover most of the picture (area of its bounding box).
MIN_SPAN = 0.80
MIN_AREA = 0.65


def content_span(img, tol=8):
    """(width, height) of the non-background part of a picture, as fractions
    of the picture size. ``img`` is a path, a PIL image or an (H, W, 3) array;
    the background is the color of the corners."""
    import numpy as np
    from PIL import Image
    if isinstance(img, str):
        img = Image.open(img)
    if hasattr(img, "convert"):
        img = img.convert("RGB")
    a = np.asarray(img)[..., :3].astype(int)
    h, w = a.shape[:2]
    corners = np.array([a[0, 0], a[0, -1], a[-1, 0], a[-1, -1]])
    bg = np.median(corners, axis=0)
    mask = np.any(np.abs(a - bg) > tol, axis=2)
    if not mask.any():
        return 0.0, 0.0
    rows, cols = np.where(mask.any(1))[0], np.where(mask.any(0))[0]
    return (cols[-1] - cols[0] + 1) / w, (rows[-1] - rows[0] + 1) / h


def fill_problem(img):
    """None when the picture is well filled, else a short description of the
    empty space (used by save(), one_capture and slides.py)."""
    wf, hf = content_span(img)
    if max(wf, hf) < MIN_SPAN:
        return f"content is small ({wf:.0%} x {hf:.0%} of the picture)"
    if wf * hf < MIN_AREA:
        side = "left and right" if wf < hf else "top and bottom"
        return f"much empty space {side} (content {wf:.0%} x {hf:.0%} of the picture)"
    return None


# ---- design standard: colours ------------------------------------------------
_MADE = {}           # hex of a colour made by tint() / shades() / allow() -> where it came from
_PICTO = re.compile("[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u2712\u2715\u2716"
                    "\u2719-\u27BF\u2B00-\u2BFF\uFE0F]")
_RAINBOW = {"jet", "rainbow", "hsv", "gist_rainbow", "nipy_spectral", "gist_ncar", "turbo",
            "prism", "flag", "brg", "gnuplot", "gnuplot2"}


def _rgb(color):
    """(r, g, b) in 0..1 of "#RRGGBB", an (r, g, b[, a]) tuple or a matplotlib colour."""
    if isinstance(color, str):
        if re.fullmatch(r"#?[0-9A-Fa-f]{6}", color):
            h = color.lstrip("#")
            return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        from matplotlib.colors import to_rgb
        return to_rgb(color)
    return tuple(float(v) for v in color[:3])


def _hex(color):
    return "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in _rgb(color))


def luminance(color):
    lin = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(v) for v in _rgb(color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _grey(color):
    """Lightness (CIE L*, 0 black to 100 white) of a colour printed in grey."""
    y = luminance(color)
    return 116 * y ** (1 / 3) - 16 if y > 0.008856 else 903.3 * y


def contrast(a, b=WHITE):
    """Contrast ratio of two colours as WCAG defines it (1 to 21). Text needs
    4.5 against its background, lines and markers need 3."""
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def kind(color):
    """How a colour stands to the house palette: "neutral" (white, greys,
    black), "RED" / "BLUE" / "YELLOW" / "GREEN", "made" (from tint(), shades()
    or allow()), "pale" (a light tint of some hue) or "off"."""
    c = _rgb(color)
    if max(c) - min(c) <= 0.04:
        return "neutral"
    for name in ("RED", "BLUE", "YELLOW", "GREEN"):
        if max(abs(u - v) for u, v in zip(c, _rgb(PALETTE[name]))) <= 0.03:
            return name
    if _hex(c) in _MADE:
        return "made"
    return "pale" if min(c) >= 0.55 else "off"


def tint(color, amount=0.25):
    """``color`` mixed with white (``amount`` of the colour, 0..1): a solid
    light fill for a band around a curve or a span of the axis. It takes the
    place of transparency. Not for the background of a box, row or column."""
    c = _rgb(color)
    mixed = _hex(tuple(1 - amount * (1 - v) for v in c))
    _MADE[mixed] = _hex(c)
    return mixed


def shades(color, n, lightest=0.2):
    """``n`` solid steps of one colour from light to full, for things that have
    an order (time steps, levels, joints 1 to n)."""
    if n < 2:
        return [_hex(color)] * n
    return [tint(color, lightest + (1 - lightest) * i / (n - 1)) for i in range(n)]


def allow(*colors):
    """Let colours from outside the palette pass the design check. Only for the
    real colour of a thing that is shown (a part, a material, a liquid); the
    caption says what it is."""
    for c in colors:
        _MADE[_hex(c)] = None


def series(k=0):
    """Keyword arguments for ax.plot() of curve number ``k``: its colour and
    its own line style, so that curves stay apart in grey print (red, blue
    and grey print as the same grey). Sixteen different curves.

        ax.plot(t, q, label="Measured", **figstyle.series(1))"""
    n = len(SERIES)
    return dict(color=SERIES[k % n], linestyle=LINESTYLES[(k + k // n) % n])


def points(k=0, open=False, size=8):
    """Keyword arguments for ax.plot() of a series shown as points: series
    ``k`` takes its colour and its own marker shape. ``open=True`` leaves the
    markers hollow, which shows overlapping points without transparency.

        ax.plot(x, y, **figstyle.points(0, open=True))"""
    c = SERIES[k % len(SERIES)]
    return dict(linestyle="none", marker=MARKERS[k % len(MARKERS)], markersize=size, color=c,
                markeredgecolor=c, markerfacecolor="none" if open else c,
                markeredgewidth=LINE_PT)


def pictographs(text):
    """Emoji and other pictographs in ``text``, as "U+2705" codes (they belong
    on a web page, not in a document)."""
    return ["U+%04X" % ord(ch) for ch in dict.fromkeys(_PICTO.findall(text)) if ch != "\uFE0F"]


# ---- design standard: diagrams and tables -----------------------------------
def _label(text):
    """Text of a box, link or table cell: capital first letter, and with
    usetex the characters %, & and # (and _ outside math) written so that
    LaTeX prints them instead of choking or dropping the rest of the line."""
    import matplotlib as mpl
    text = cap_first(str(text))
    if not mpl.rcParams["text.usetex"]:
        return text
    parts = re.split(r"(\$[^$]*\$)", text)               # keep $...$ as written
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"(?<!\\)([%&#_])", r"\\\1", parts[i])
    return "".join(parts)


class Box:
    """What box() returns: the rectangle and the points where links attach."""

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    cx = property(lambda self: self.x + self.w / 2)
    cy = property(lambda self: self.y + self.h / 2)
    left = property(lambda self: (self.x, self.cy))
    right = property(lambda self: (self.x + self.w, self.cy))
    top = property(lambda self: (self.cx, self.y + self.h))
    bottom = property(lambda self: (self.cx, self.y))


def canvas(layout="full"):
    """Blank drawing area for a diagram or a table: a figure of the slide size
    whose axes are in inches, (0, 0) at the bottom left. Returns (fig, ax)."""
    import matplotlib.pyplot as plt
    apply_matplotlib()
    w, h = size_in(layout)
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def cells(layout="full", ncols=1, nrows=1, gap=0.55, margin=0.04):
    """Equal boxes on a grid that fills the picture. Returns a function
    cell(col, row, colspan=1, rowspan=1) -> (x, y, w, h) in inches, row 0 at
    the top. ``gap`` is the space between boxes, wide enough for one arrow
    (a pair gives the horizontal and the vertical gap). ``margin`` is the
    space kept free at the border: one number, or (left, bottom, right, top)
    to leave room for a group() frame or a label."""
    W, H = size_in(layout)
    gx, gy = gap if isinstance(gap, (tuple, list)) else (gap, gap)
    ml, mb, mr, mt = margin if isinstance(margin, (tuple, list)) else (margin,) * 4
    w = (W - ml - mr - gx * (ncols - 1)) / ncols
    h = (H - mb - mt - gy * (nrows - 1)) / nrows

    def cell(col, row, colspan=1, rowspan=1):
        return (ml + col * (w + gx), H - mt - (row + rowspan) * (h + gy) + gy,
                w * colspan + gx * (colspan - 1), h * rowspan + gy * (rowspan - 1))
    return cell


def box(ax, x, y, w, h, text="", emphasis=False, fill=None, kind="step", dashed=False):
    """A box of a diagram in the house form: white, 1.5 pt ink outline, square
    corners, centred text. ``emphasis=True`` fills it yellow: use it for the
    one box the figure is about. ``fill=LIGHT`` marks a part that is given or
    lies outside the method. ``kind="decision"`` draws a diamond.
    ``dashed=True`` is for an optional part. Returns a Box for link()."""
    from matplotlib.patches import Polygon, Rectangle
    style = dict(facecolor=YELLOW if emphasis else (fill or WHITE), edgecolor=INK,
                 linewidth=LINE_PT, linestyle="--" if dashed else "-", joinstyle="miter",
                 zorder=2, clip_on=False)
    if kind == "decision":
        p = Polygon([(x, y + h / 2), (x + w / 2, y + h), (x + w, y + h / 2), (x + w / 2, y)],
                    closed=True, **style)
    else:
        p = Rectangle((x, y), w, h, **style)
    ax.add_patch(p)
    t = ax.text(x + w / 2, y + h / 2, _label(text), ha="center", va="center", color=INK,
                linespacing=1.3, zorder=3)
    fig = ax.figure                 # save() checks that the text fits (a diamond holds less)
    room = 0.55 if kind == "decision" else 0.94
    fig._figstyle_boxes = getattr(fig, "_figstyle_boxes", []) + [(t, p, room)]
    return Box(x, y, w, h)


def _port(b, toward):
    """The middle of the side of Box ``b`` that faces the point ``toward``."""
    tx, ty = (toward.cx, toward.cy) if isinstance(toward, Box) else toward
    dx, dy = (tx - b.cx) / (b.w / 2), (ty - b.cy) / (b.h / 2)
    if abs(dx) >= abs(dy):
        return b.right if dx > 0 else b.left
    return b.top if dy > 0 else b.bottom


def _route(a, b):
    """Points of a link from Box ``a`` to Box ``b``: straight when they share
    a row or a column, else one right-angle bend."""
    ox = min(a.x + a.w, b.x + b.w) - max(a.x, b.x)
    oy = min(a.y + a.h, b.y + b.h) - max(a.y, b.y)
    if ox > 0.3 * min(a.w, b.w):                                  # same column
        x = max(a.x, b.x) + ox / 2
        return [(x, a.y), (x, b.y + b.h)] if a.y > b.y else [(x, a.y + a.h), (x, b.y)]
    if oy > 0.3 * min(a.h, b.h):                                  # same row
        y = max(a.y, b.y) + oy / 2
        return [(a.x + a.w, y), (b.x, y)] if a.x < b.x else [(a.x, y), (b.x + b.w, y)]
    start = a.right if b.cx > a.cx else a.left
    end = b.top if a.cy > b.cy else b.bottom
    return [start, (end[0], start[1]), end]


def link(ax, *route, label=None, both=False, dashed=False, color=None, side=1):
    """Arrow from one box to another: 1.5 pt, open head, horizontal and
    vertical segments only. ``link(ax, a, b)`` finds the way between two Box
    objects (straight, or one bend). For another way give the points it
    passes: ``link(ax, c, (c.cx, 3.8), (a.cx, 3.8), a)``. ``label`` is set next
    to the longest segment: above or to the right of it (``side=1``), on the
    other side (``side=-1``) or on the line itself (``side=0``, for a narrow
    gap). ``both=True`` draws a head at each end, ``dashed=True`` marks an
    optional or feedback path."""
    from matplotlib.lines import Line2D
    pts = list(route)
    if len(pts) < 2:
        raise ValueError("link() needs a start and an end")
    if len(pts) == 2 and isinstance(pts[0], Box) and isinstance(pts[1], Box):
        pts = _route(*pts)
    else:
        if isinstance(pts[0], Box):
            pts[0] = _port(pts[0], pts[1])
        if isinstance(pts[-1], Box):
            pts[-1] = _port(pts[-1], pts[-2])
    if any(isinstance(p, Box) for p in pts):
        raise ValueError("link(): only the first and the last item may be a Box")
    if any(abs(p[0] - q[0]) > 1e-6 and abs(p[1] - q[1]) > 1e-6 for p, q in zip(pts, pts[1:])):
        print("figstyle: WARNING link() got a slanted segment. Links between boxes run "
              "horizontally and vertically: pass the corner points.")
    color = color or INK
    ls = "--" if dashed else "-"
    if len(pts) > 2:
        xs, ys = zip(*pts[:-1])
        ax.add_line(Line2D(xs, ys, color=color, linewidth=LINE_PT, linestyle=ls,
                           solid_joinstyle="miter", solid_capstyle="projecting",
                           dash_joinstyle="miter", zorder=1, clip_on=False))
    head = ("<->" if both and len(pts) == 2 else "->") + ",head_length=0.6,head_width=0.3"
    ax.annotate("", xy=pts[-1], xytext=pts[-2], zorder=1, annotation_clip=False,
                arrowprops=dict(ARROW, arrowstyle=head, color=color, linestyle=ls,
                                shrinkA=0 if len(pts) > 2 else 2))
    if both and len(pts) > 2:
        ax.annotate("", xy=pts[0], xytext=pts[1], zorder=1, annotation_clip=False,
                    arrowprops=dict(ARROW, color=color, linestyle=ls, shrinkA=0))
    if label:
        k = max(range(len(pts) - 1), key=lambda i: abs(pts[i + 1][0] - pts[i][0])
                + abs(pts[i + 1][1] - pts[i][1]))
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        flat = abs(x1 - x0) >= abs(y1 - y0)
        mid = ((x0 + x1) / 2, (y0 + y1) / 2)
        if side == 0:                                     # on the line, which it interrupts
            t = ax.text(*mid, _label(label), ha="center", va="center", color=INK, zorder=3,
                        bbox=dict(boxstyle="square,pad=0.2", facecolor=WHITE, edgecolor="none"))
        else:
            t = ax.annotate(_label(label), xy=mid, color=INK, zorder=3, annotation_clip=False,
                            xytext=(0, 5 * side) if flat else (7 * side, 0),
                            textcoords="offset points",
                            ha="center" if flat else ("left" if side > 0 else "right"),
                            va=("bottom" if side > 0 else "top") if flat else "center")
        ax.figure._figstyle_labels = getattr(ax.figure, "_figstyle_labels", []) + [t]


def group(ax, boxes, label=None, pad=0.2):
    """Dashed grey frame around boxes that belong together (a stage, a
    subsystem), with its name on the top edge. This is how boxes are grouped:
    never by tinting them. Leave room with cells(margin=...). Returns a Box."""
    from matplotlib.patches import Rectangle
    x0, y0 = min(b.x for b in boxes) - pad, min(b.y for b in boxes) - pad
    x1, y1 = max(b.x + b.w for b in boxes) + pad, max(b.y + b.h for b in boxes) + pad
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor="none", edgecolor=GREY,
                           linewidth=LINE_PT, linestyle="--", zorder=0.5, clip_on=False))
    if label:
        ax.text(x0 + 0.2, y1, _label(label), ha="left", va="center", color=INK, zorder=4,
                bbox=dict(boxstyle="square,pad=0.25", facecolor=WHITE, edgecolor="none"))
    return Box(x0, y0, x1 - x0, y1 - y0)


def _bold(text):
    import matplotlib as mpl
    if mpl.rcParams["text.usetex"]:
        return r"\textbf{" + text + "}", {}
    return text, {"fontweight": "bold"}


def table(rows, layout="full", widths=None, bold=(), lines=True):
    """A table drawn as a figure in the house form: a rule above, one under
    the header row and one below; no vertical lines, no tinted cells. The
    rows fill the picture. ``rows[0]`` is the header. ``bold`` lists what to
    set in bold, as column numbers or (row, column) pairs: the value that
    matters, the column of the proposed method. Columns of numbers are set
    flush right. ``widths`` are relative column widths (default: by the
    longest entry). ``lines=False`` drops the light lines between the rows.
    Returns (fig, ax); save it with save()."""
    from matplotlib.lines import Line2D
    fig, ax = canvas(layout)
    W, H = size_in(layout)
    m = max(len(r) for r in rows)
    rows = [[str(c) for c in r] + [""] * (m - len(r)) for r in rows]
    n = len(rows)
    widths = widths or [max(len(r[j]) for r in rows) + 3 for j in range(m)]
    edges = [0.0]
    for v in widths:
        edges.append(edges[-1] + v * W / sum(widths))
    number = re.compile(r"\$?[-+\u2212]?\d[\d.,]*(?:e[-+]?\d+)?\s*%?\$?")
    numeric = [n > 1 and all(number.fullmatch(r[j].strip()) for r in rows[1:] if r[j].strip())
               and any(r[j].strip() for r in rows[1:]) for j in range(m)]
    pad, rh = 0.12, H / n
    for i, r in enumerate(rows):
        for j, c in enumerate(r):
            c, kw = _label(c), {}
            if c.strip() and (j in bold or (i, j) in bold):
                c, kw = _bold(c)
            ax.text(edges[j + 1] - pad if numeric[j] else edges[j] + pad, H - (i + 0.5) * rh, c,
                    ha="right" if numeric[j] else "left", va="center", color=INK, **kw)
    edge = LINE_PT / 72                                   # keep the outer rules inside the picture
    for y, color in ([(H - edge, INK), (H - rh, INK), (edge, INK)]
                     + [(H - i * rh, LIGHT) for i in range(2, n) if lines]):
        ax.add_line(Line2D([0, W], [y, y], color=color, linewidth=LINE_PT, gid="figstyle.rule",
                           zorder=1 if color == INK else 0.5, solid_capstyle="butt"))
    return fig, ax


# ---- design standard: labels on renders and photos --------------------------
GLOW_PT = 6.0          # the white glow of a label ends this far from the letters
GLOW_CORE_PT = 2.0     # and is solid white up to here


def glow(radius=GLOW_PT, core=GLOW_CORE_PT):
    """Path effects that give ink text a white glow, for text over a photo or
    a render:

        ax.text(x, y, "Before", path_effects=figstyle.glow())

    The glow is solid white up to ``core`` pt from the letters and fades out
    at ``radius`` pt. The words read on a dark and on a light picture, and
    they hide almost nothing of it. The glow takes the place of a white box
    under the text, which looks like a patch stuck on the picture. It is the
    one glow of the design standard."""
    import math
    from matplotlib import patheffects
    n = 12                                      # rings of equal width from the letters outwards
    want = []                                   # how opaque the white is in each ring
    for i in range(n):
        d = radius * (i + 0.5) / n
        want.append(1.0 if d <= core else
                    0.5 * (1 + math.cos(math.pi * (d - core) / (radius - core))))
    strokes = []                                # wide and faint strokes come first
    for i in reversed(range(n)):                # a stroke covers its ring and all rings inside it
        outside = want[i + 1] if i + 1 < n else 0.0
        alpha = 1.0 if want[i] >= 1 else (want[i] - outside) / (1 - outside)
        strokes.append(patheffects.Stroke(linewidth=2 * radius * (i + 1) / n, foreground=WHITE,
                                          alpha=alpha, joinstyle="round"))
        if alpha >= 1:
            break                               # nothing shows under the solid part
    return strokes + [patheffects.Normal()]


def _dark_picture(ax):
    """True when the picture shown in ``ax`` is dark, False when it is light,
    None when ``ax`` shows no picture. A picture is dark when the median of
    its grey values lies below 0.45."""
    import numpy as np
    for im in ax.images:
        a = np.asarray(im.get_array())
        if a.ndim < 2 or a.size == 0:
            continue
        step = max(1, max(a.shape[:2]) // 400)
        rgb = np.asarray(im.to_rgba(a[::step, ::step]))[..., :3]
        return bool(np.median(rgb @ np.array([0.299, 0.587, 0.114])) < 0.45)
    return None


def label(ax, text, xy, xytext=None, color=None, **kw):
    """Write the name of a part on a photo or a render. The letters are ink
    with a white glow (see glow()), and no box lies under them.

        ax.imshow(img); ax.axis("off")
        figstyle.label(ax, "Gripper", xy=(820, 410), xytext=(1100, 200))   # with a leader arrow
        figstyle.label(ax, "Before", (60, 50))                             # the words alone

    ``xy`` is the point that the label names, in the coordinates of ``ax``.
    With ``xytext`` the words stand there, and a leader arrow (ARROW) runs
    from them to ``xy``. All arrows of one picture have one colour. It is
    yellow on a dark picture, red on a light one and ink where there is no
    picture, and ``color`` sets another one. Further keywords go to
    ax.annotate(). Returns the annotation."""
    kw = {"ha": "center", "va": "center", "color": INK, "path_effects": glow(), **kw}
    if xytext is None:
        return ax.annotate(_label(text), xy=xy, **kw)
    if color is None:
        dark = _dark_picture(ax)
        color = INK if dark is None else (YELLOW if dark else RED)
    return ax.annotate(_label(text), xy=xy, xytext=xytext,
                       arrowprops=dict(ARROW, color=color), **kw)


def _patched(fig):
    """Texts of ``fig`` that sit on a filled box over a picture."""
    from matplotlib.colors import to_rgba
    from matplotlib.text import Text
    from matplotlib.transforms import Bbox
    found = [t for t in fig.findobj(Text)
             if t.get_visible() and t.get_text().strip() and t.get_bbox_patch() is not None
             and t.get_bbox_patch().get_visible() and to_rgba(t.get_bbox_patch().get_facecolor())[3] > 0
             and t.axes is not None and t.axes.images]
    if not found:
        return []
    fig.draw_without_rendering()                    # the boxes get their place when drawn
    renderer = fig.canvas.get_renderer()
    out = []
    for t in found:
        box = t.get_bbox_patch().get_window_extent(renderer)
        frame = t.axes.get_window_extent(renderer)
        shown = [Bbox.intersection(im.get_window_extent(renderer), frame) for im in t.axes.images]
        if any(s is not None and box.overlaps(s) for s in shown):
            out.append(t)
    return out


# ---- design standard: what save() fixes and what it warns about ---------------
def unify_shapes(fig):
    """Rounded boxes become square: text boxes of labels, legend frames and
    FancyBboxPatch shapes. The house form has square corners. Returns what
    was changed."""
    from matplotlib.patches import FancyBboxPatch
    from matplotlib.text import Text
    found = list(fig.findobj(FancyBboxPatch))
    found += [t.get_bbox_patch() for t in fig.findobj(Text) if t.get_bbox_patch() is not None]
    notes = []
    for p in {id(p): p for p in found}.values():
        style = p.get_boxstyle()
        if type(style).__name__ in ("Round", "Round4", "Roundtooth"):
            p.set_boxstyle("square", pad=getattr(style, "pad", 0.3))
            notes.append(("box", "square corners"))
    return notes


def design_problems(fig):
    """What in the figure breaks the design standard (references/design.md),
    as a list of sentences. It finds colours outside the house palette, pale
    tints, transparency, text and lines too faint to read, all four colours
    in one figure, rainbow colour maps, shadows, pie charts with many slices,
    a background that is not white, pictographs, text that overflows its box,
    and text on a filled box over a picture. Marks drawn over a photo or a
    render may be translucent and bright."""
    import numpy as np
    from matplotlib.collections import PathCollection
    from matplotlib.colors import to_rgba, to_rgba_array
    from matplotlib.legend import Legend
    from matplotlib.patches import Shadow, Wedge
    from matplotlib.text import Annotation, Text
    import matplotlib as mpl
    marks, cmaps, picto, cut, out = [], set(), [], [], []
    shadow = pie = dark = False

    def add(role, color, alpha, img):
        if color is None or (isinstance(color, str) and color.lower() in ("none", "auto")):
            return
        try:
            arr = np.atleast_2d(to_rgba_array(color))
        except (ValueError, TypeError):
            return
        for r, g, b, a in np.unique(np.round(arr, 3), axis=0)[:40]:
            a = a if alpha is None else min(a, alpha)
            if a > 0:
                marks.append((role, (float(r), float(g), float(b)), float(a), img))

    def line(l, img):
        if not l.get_visible() or l.get_gid() == "figstyle.rule":
            return
        if l.get_linestyle() not in ("None", "none", " ", ""):
            add("line", l.get_color(), l.get_alpha(), img)
        if l.get_marker() not in ("None", "none", " ", "", None):
            add("fill", l.get_markerfacecolor(), l.get_alpha(), img)
            if l.get_markeredgewidth() > 0:
                add("line", l.get_markeredgecolor(), l.get_alpha(), img)

    def patch(p, img):
        if not p.get_visible():
            return
        face, edge = p.get_facecolor(), p.get_edgecolor()
        add("fill", face, None, img)
        if p.get_linewidth() > 0 and not np.allclose(face, edge, atol=0.01):
            add("line", edge, None, img)          # an outline; a patch of one colour has none

    alike = None                # two legend entries that look the same in grey print
    for ax in fig.axes:
        img = bool(ax.images)
        for l in ax.lines:
            line(l, img)
        named = [l for l in ax.lines if l.get_visible() and not str(l.get_label()).startswith("_")]
        for i, a in enumerate(named):
            for b in named[i + 1:]:
                hollow = lambda l: str(l.get_markerfacecolor()).lower() == "none"
                same = (a.get_linestyle() == b.get_linestyle() and a.get_marker() == b.get_marker()
                        and hollow(a) == hollow(b))
                if same and alike is None and abs(_grey(a.get_color()) - _grey(b.get_color())) < 15:
                    alike = (str(a.get_label())[:20], str(b.get_label())[:20])
        for p in ax.patches:
            patch(p, img)
            shadow = shadow or isinstance(p, Shadow)
        for c in ax.collections:
            if not c.get_visible():
                continue
            if c.get_array() is not None:                 # coloured by a colour map
                cmaps.add(c.get_cmap().name)
                continue
            face, edge = c.get_facecolor(), c.get_edgecolor()
            add("fill", face, None, img)
            same = np.shape(face) == np.shape(edge) and np.allclose(face, edge, atol=0.01)
            if np.any(np.asarray(c.get_linewidth()) > 0) and (
                    isinstance(c, PathCollection) or len(face) == 0 or not same):
                add("line", edge, None, img)
        for im in ax.images:
            if np.ndim(im.get_array()) == 2:
                cmaps.add(im.get_cmap().name)
        pie = pie or sum(isinstance(p, Wedge) for p in ax.patches) > 5
        if ax.axison and ax.get_frame_on() and ax.patch.get_visible():
            r, g, b, a = to_rgba(ax.get_facecolor())
            dark = dark or (a > 0 and min(r, g, b) < 0.97)
    r, g, b, a = to_rgba(fig.get_facecolor())
    dark = dark or (a > 0 and min(r, g, b) < 0.97)
    for t in fig.findobj(Text):
        if t.get_visible() and t.get_text().strip():
            img = t.axes is not None and bool(t.axes.images)
            add("text", t.get_color(), t.get_alpha(), img)
            if t.get_bbox_patch() is not None:
                patch(t.get_bbox_patch(), img)
            picto += [p for p in pictographs(t.get_text()) if p not in picto]
            if mpl.rcParams["text.usetex"] and re.search(r"(?<!\\)%", t.get_text()):
                cut.append(t.get_text()[:25])
    for an in fig.findobj(Annotation):
        if an.arrow_patch is not None and an.get_visible():
            add("line", an.arrow_patch.get_edgecolor(), None,
                an.axes is not None and bool(an.axes.images))
    for leg in fig.findobj(Legend):
        if leg.get_frame_on():
            patch(leg.get_frame(), False)
        shadow = shadow or bool(getattr(leg, "shadow", False))
    for p in fig.patches:
        patch(p, False)
    for l in fig.lines:
        line(l, False)
    shadow = shadow or bool(fig.findobj(
        lambda a: any("Shadow" in type(e).__name__ for e in a.get_path_effects() or [])))

    off, pale, hues, faint_text, faint_line, clear = {}, {}, set(), {}, {}, 0
    for role, c, a, img in marks:
        k, h = kind(c), _hex(c)
        if k == "off":
            off[h] = True
        elif k == "pale":
            pale[h] = True
        elif k == "made" and _MADE.get(h):
            k2 = kind(_MADE[h])
            hues |= {k2} & set(PALETTE)
        elif k in PALETTE:
            hues.add(k)
        if img:
            continue
        clear += a < 0.999
        if luminance(c) > 0.85:                 # white marks sit on dark shapes
            continue
        if role == "text" and contrast(c) < MIN_TEXT_CONTRAST:
            faint_text[h] = contrast(c)
        if role == "line" and contrast(c) < MIN_MARK_CONTRAST and k != "GREEN":
            faint_line[h] = contrast(c)

    some = lambda d: ", ".join(list(d)[:4]) + (" and more" if len(d) > 4 else "")
    if off:
        out.append(f"{len(off)} colour(s) outside the house palette ({some(off)}). Use "
                   f"figstyle.INK, GREY, RED and BLUE for text and marks, and YELLOW, GREEN "
                   f"and LIGHT for fills.")
    if pale:
        out.append(f"pale tinted fill ({some(pale)}), the mark of a machine-made figure. "
                   f"Leave boxes, rows and columns white, name a group with figstyle.group() "
                   f"or a label, and highlight one thing with YELLOW.")
    if clear:
        out.append(f"{clear} translucent mark(s). Draw solid: open markers "
                   f"(figstyle.points(k, open=True)) show overlapping points, and "
                   f"figstyle.tint(color) is a solid light band.")
    if alike:
        out.append(f"the curves {alike[0]!r} and {alike[1]!r} have the same line style and "
                   f"marker, and their colours print as the same grey. Give each its own "
                   f"line style or marker (**figstyle.series(k), **figstyle.points(k)), or "
                   f"write the names next to the curves and drop the legend.")
    if len(hues) > 3:
        out.append("red, blue, yellow and green in one figure. Keep ink and grey, and give "
                   "colour only to the one or two things the text talks about.")
    for h, c in faint_text.items():
        out.append(f"text in {h} is hard to read on white (contrast {c:.1f}, it needs "
                   f"{MIN_TEXT_CONTRAST}). Text is INK, or RED or BLUE next to the mark it names.")
    for h, c in faint_line.items():
        out.append(f"lines or markers in {h} are too faint on white (contrast {c:.1f}, they "
                   f"need {MIN_MARK_CONTRAST:g}). YELLOW and LIGHT are fills: give the shape an "
                   f"INK outline, or draw the mark in INK, GREY, RED or BLUE.")
    for name in sorted(cmaps & (_RAINBOW | {n + "_r" for n in _RAINBOW})):
        out.append(f"rainbow colour map '{name}'. Use one ramp from light to dark "
                   f"(figstyle.SEQ, 'viridis', 'cividis'), or figstyle.DIV around a "
                   f"meaningful zero.")
    if shadow:
        out.append("a shadow effect. Figures are flat.")
    if pie:
        out.append("a pie chart with more than five slices. Use bars from zero, or a table.")
    if dark:
        out.append("the background is not white. Plots and diagrams are drawn on white.")
    if picto:
        out.append(f"pictograph(s) in the text ({', '.join(picto[:4])}). Say it in words.")
    patched = [repr(t.get_text()[:25]) for t in _patched(fig)]
    if patched:
        out.append(f"{len(patched)} text(s) on a filled box over a picture ({some(patched)}). "
                   f"The box looks like a patch stuck on the picture. Write the text with "
                   f"figstyle.label(), or pass path_effects=figstyle.glow() and no bbox, which "
                   f"gives ink letters a white glow.")
    for text in cut:
        out.append(f"the text {text!r} holds a bare % sign, and LaTeX drops the rest of "
                   f"that line. Write \\%.")
    boxes = getattr(fig, "_figstyle_boxes", [])
    if boxes:
        fig.draw_without_rendering()            # sizes at the figure's own resolution
        renderer = fig.canvas.get_renderer()
    for t, p, room in boxes:
        tb, pb = t.get_window_extent(renderer), p.get_window_extent(renderer)
        if tb.width > pb.width * room or tb.height > pb.height * room:
            out.append(f"text does not fit its box ({t.get_text()[:25]!r}). Use fewer words "
                       f"(two lines at most) or larger boxes.")
    for t in getattr(fig, "_figstyle_labels", []) if boxes else []:
        tb = t.get_window_extent(renderer).padded(1)      # touching a box counts
        if any(tb.overlaps(p.get_window_extent(renderer)) for _, p, _ in boxes):
            out.append(f"the label {t.get_text()[:25]!r} runs into a box. Widen the gap "
                       f"(figstyle.cells(gap=...)) or set the label on the line with side=0.")
    return out


def _checked(check, fig):
    """Run a design check. The checks only advise: an error inside one is
    reported in a line and never stops the figure from being saved."""
    try:
        return check(fig)
    except Exception as e:                                # noqa: BLE001
        print(f"figstyle: note, {check.__name__}() could not run ({type(e).__name__}: {e})")
        return []


def save(fig, path):
    """Save at the exact slide size. All text is forced to 16 pt first, so one
    figure never mixes big and small text; a note lists what was resized.
    Warns when the saved picture has large empty margins, and about anything
    that breaks the design standard (see design_problems())."""
    import os
    changed = unify_text(fig) + unify_arrows(fig) + _checked(unify_shapes, fig)
    if changed:
        print(f"figstyle: fixed {len(changed)} item(s) in {os.path.basename(path)} "
              f"(text {FONT_PT} pt with a capital first letter, open arrow heads, square "
              f"boxes): " + ", ".join(f"{t!r} ({what})" for t, what in changed[:8]))
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    fig.savefig(path, dpi=DPI)        # no bbox "tight": keep the exact slide size
    problem = fill_problem(path)
    if problem:
        print(f"figstyle: WARNING {os.path.basename(path)}: {problem}. Fill the figure: "
              f"drop aspect='equal' or fixed limits that shrink the plot, use HALF "
              f"instead of FULL, or put two panels side by side.")
    for problem in _checked(design_problems, fig):
        print(f"figstyle: WARNING {os.path.basename(path)}: {problem}")
    return os.path.abspath(path)
