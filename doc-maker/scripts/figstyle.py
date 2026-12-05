"""House style shared by every figure, slide and video.

* Text INSIDE figures 16 pt (about 8.5 pt in the paper).  Slide text: cover title 44 pt, slide titles
  32 pt, body 24 pt, secondary (sub-bullets, labels, captions) 20 pt.
* All lines 1.5 pt.  * Formulas typeset by LaTeX.
* Figures are made at the exact size they occupy on a 16:9 slide, either a
  HALF slide (one of two columns under the title) or a FULL slide (the whole
  area under the title). Try HALF first; use FULL when it does not fit.
* Videos default to 1280x720 (720p, 16:9).

Matplotlib plots:

    import sys; sys.path.insert(0, r"<path to doc-maker>/scripts")
    import figstyle
    fig, ax = figstyle.figure("half")          # or "full"
    ax.plot(t, q, label=r"$q_1(t)$")
    ax.set_xlabel(r"$t$ [s]")
    figstyle.save(fig, "../imgs/joint_traj.png")
"""
import shutil

# ---- slide geometry (inches); must match slides.py ------------------------
SLIDE_W, SLIDE_H = 13.333, 7.5
MARGIN = 0.25
TITLE_H = 1.1             # title bar, tall enough for the logo on the right
GAP = 0.15
CONTENT_W = SLIDE_W - 2 * MARGIN                    # 12.833
CONTENT_H = SLIDE_H - TITLE_H - MARGIN              # 6.15
HALF_W = (CONTENT_W - GAP) / 2                      # 6.342

SIZES_IN = {
    "full": (CONTENT_W, CONTENT_H),
    "half": (HALF_W, CONTENT_H),
}
DPI = 200                       # pixels per inch for raster figures / renders
VIDEO_SIZE = (1280, 720)        # every video: 720p 16:9

FONT_PT = 16            # text inside figures (plots, diagrams)
SLIDE_COVER_PT = 44     # big title on the first slide
SLIDE_TITLE_PT = 32
SLIDE_BODY_PT = 24
SLIDE_SMALL_PT = 20
LINE_PT = 1.5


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
        # Times New Roman, like the slides and the paper
        "font.family": "serif",
        "font.serif": ["Times New Roman", "TeX Gyre Termes", "Times", "Nimbus Roman",
                       "Liberation Serif", "DejaVu Serif"],
    }
    if shutil.which("latex"):
        # formulas (and labels) typeset by real LaTeX in Times (matplotlib
        # loads mathptmx for the "Times" serif font: Times text and math)
        rc.update({
            "text.usetex": True,
            # tick numbers ($\mathdefault{..}$) in the text font, like all other text
            "text.latex.preamble": r"\usepackage{amsmath,amssymb,bm}"
                                   r"\renewcommand{\mathdefault}[1]{\text{#1}}",
            "font.serif": ["Times"],
        })
    else:
        rc.update({"mathtext.fontset": "stix"})          # Times-style math
    mpl.rcParams.update(rc)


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


def save(fig, path):
    """Save at the exact slide size. All text is forced to 16 pt first, so one
    figure never mixes big and small text; a note lists what was resized.
    Warns when the saved picture has large empty margins."""
    import os
    changed = unify_text(fig) + unify_arrows(fig)
    if changed:
        print(f"figstyle: fixed {len(changed)} item(s) in {os.path.basename(path)} "
              f"(text {FONT_PT} pt with a capital first letter, open arrow heads): "
              + ", ".join(f"{t!r} ({what})" for t, what in changed[:8]))
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    fig.savefig(path, dpi=DPI)        # no bbox "tight": keep the exact slide size
    problem = fill_problem(path)
    if problem:
        print(f"figstyle: WARNING {os.path.basename(path)}: {problem}. Fill the figure: "
              f"drop aspect='equal' or fixed limits that shrink the plot, use HALF "
              f"instead of FULL, or put two panels side by side.")
    return os.path.abspath(path)
