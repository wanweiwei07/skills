r"""Build 16:9 slides with python-pptx in the house style (see figstyle.py):
cover title 44 pt, slide titles 32 pt, body text 24 pt, secondary text
(sub-bullets, labels, captions) 20 pt; formulas typeset by LaTeX at the size of
the text around them (never PowerPoint's equation editor); pictures sized for a
HALF or FULL slide and placed as large as possible. (16 pt is only for text
*inside* figures.)

    import sys; sys.path.insert(0, r"<path to project-studio>/scripts")
    from slides import Deck
    deck = Deck(math_dir="../imgs/math")
    deck.title("Grasp Planning with one", "Lab meeting · 2026-11-22",
               scene="industry")         # "garden" | "lab" | "kitchen" | None (no figure)
    deck.image("../imgs/scene_full.png", title="Scene")                 # FULL figure
    deck.image_text("../imgs/grasp_half.png", title="Antipodal grasp",  # HALF figure + text
                    items=["contacts on opposite faces",
                           r"friction cone: $\|f_t\| \le \mu f_n$"])
    deck.images(["../imgs/a.png", "../imgs/b.png"], title="Before / after",
                labels=["before", "after"])                             # two HALF figures
    deck.bullets("Resolved rates", [r"$\dot q = J^{+}(q)\, v$",        # 24 pt
                                    ["sub-point, 20 pt", "another"]])   # list = sub-bullets
    deck.equation(r"\min_{q} \; \tfrac12 \|q - q_0\|^2", title="Objective")
    deck.video("../videos/orbit.mp4", title="Orbit view")               # poster = orbit.png
    deck.save("../slides/talk.pptx")                                    # then pptx_to_pdf.py

Any text containing ``$...$`` is typeset by LaTeX as a whole line.

Logo: every slide except the cover carries the lab logo (``assets/logo.png``,
transparent background) in the top-right corner of the title bar.
``Deck(logo="path.png")`` swaps it, ``Deck(logo=None)`` turns it off.

Design standard (references/design.md): shapes drawn by hand on a slide are
plain rectangles, lines and ellipses in the house colours, without shadow:

    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    box.fill.solid(); box.fill.fore_color.rgb = rgb(figstyle.WHITE)
    box.line.color.rgb = rgb(figstyle.INK); box.line.width = Pt(1.5)
    box.shadow.inherit = False

``deck.save()`` warns about everything else (see design_problems()).
"""
import math
import os

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

import figstyle as fs
import latex_math

W, H = Inches(fs.SLIDE_W), Inches(fs.SLIDE_H)
MARGIN = Inches(fs.MARGIN)
TITLE_H = Inches(fs.TITLE_H)
GAP = Inches(fs.GAP)
COVER_PT = fs.SLIDE_COVER_PT
TITLE_PT, BODY_PT, SMALL_PT = fs.SLIDE_TITLE_PT, fs.SLIDE_BODY_PT, fs.SLIDE_SMALL_PT


def line_h(size_pt):
    return Pt(size_pt * 1.25)
TEXT_COLOR = RGBColor(0x20, 0x20, 0x20)
EMU_PER_PT = 12700
DEFAULT_LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "logo.png")
MAX_ROWS = 6            # bullet rows (incl. sub-bullets) per slide
MAX_WORDS = 40          # words of text per slide (a CJK character counts 1/2)
ACCENT = RGBColor(0xFF, 0xC0, 0x00)      # yellow of the logo's helmet
COVER_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "cover")
COVER_BAND = int(Inches(0.56))           # hazard stripe at the bottom of background.png
SCENES = ("industry", "garden", "lab", "kitchen")       # Workman figures in assets/cover
LOGO_H = Inches(1.1)                    # logo height = two lines of 32 pt title
LOGO_TOP = Inches(0.22)                 # gap above the logo
LOGO_RIGHT = Inches(0.4)                # gap right of the logo (= title's left inset)


def rgb(color):
    """A house colour of figstyle ("#DC0000") as a python-pptx RGBColor, for
    shapes drawn by hand: ``shape.line.color.rgb = rgb(figstyle.RED)``."""
    return RGBColor.from_string(color.lstrip("#").upper())


class Deck:
    def __init__(self, math_dir="../imgs/math", font="Arial", logo=DEFAULT_LOGO):
        self.logo = os.path.abspath(logo) if logo and os.path.exists(logo) else None
        self.warnings = []          # wordy slides, short last lines (printed by save())
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = W, H
        self.font = font
        self.math_dir = math_dir

    # ================================================================ slides
    def title(self, title, subtitle=None, authors=None, scene=None, image=None):
        """Cover: drawing-paper background with a hazard stripe, big title,
        yellow rule, author list and subtitle (venue, date), left-aligned. No
        logo here, the Workman figure of the logo takes its place.

        ``scene`` puts the Workman at work on the right. Choose it from the
        content of the talk: "industry" (drilling), "garden" (pruning), "lab"
        (pipetting) or "kitchen" (cutting food). None: no figure, for a theory
        talk or a subject outside these fields.
        ``image`` shows a picture of your own there instead (white background,
        OffscreenCapture(base, layout="cover")).

        Lines are broken by balance_lines(): when the title or the author list
        needs two lines, both lines get about the same length (never one
        author or one word left alone on the last line). Authors break only
        between names. ``authors`` is a list of names or one string."""
        if scene is not None and scene not in SCENES:
            raise ValueError(f"scene must be one of {SCENES} or None, not {scene!r}")
        s = self._blank()
        s.shapes.add_picture(os.path.join(COVER_DIR, "background.png"), 0, 0, W, H)
        floor = H - COVER_BAND                         # top of the hazard stripe
        x, tw = Inches(0.8), W - Inches(1.6)
        if image:
            iw, ih = (Inches(v) for v in fs.SIZES_IN["cover"])
            tw = W - x - Inches(0.3) - iw - MARGIN
            self._fit_picture(s, image, W - MARGIN - iw, (floor - ih) / 2, iw, ih)
        elif scene:
            path = os.path.join(COVER_DIR, scene + ".png")
            iw, ih = Image.open(path).size
            fw = Inches(6.3)
            fh = int(fw * ih / iw)
            s.shapes.add_picture(path, int(W - fw), int(floor - fh), fw, fh)
            tw = Inches(6.7)                           # up to the figure's elbow
        max_pt = tw / EMU_PER_PT * 0.95
        gray = RGBColor(0x55, 0x55, 0x55)
        blocks = [(balance_lines(title, COVER_PT, max_pt, bold=True), COVER_PT, True, TEXT_COLOR)]
        if authors:
            if not isinstance(authors, str):
                authors = ", ".join(authors[:-1]) + (" and " if len(authors) > 1 else "") + authors[-1]
            blocks.append((balance_lines(authors, BODY_PT, max_pt, units="names"),
                           BODY_PT, False, TEXT_COLOR))
        if subtitle:
            blocks.append((balance_lines(subtitle, BODY_PT, max_pt), BODY_PT, False, gray))
        gap, rule_gap = Inches(0.3), Inches(0.2)       # rule_gap: above and below the rule
        heights = [line_h(size) * len(lines) for lines, size, _, _ in blocks]
        y = (floor - sum(heights) - 2 * rule_gap - gap * max(0, len(blocks) - 2)) / 2
        for n, ((lines, size, bold, color), h) in enumerate(zip(blocks, heights)):
            self._text(s, "\n".join(lines), x, y, tw, h, size=size, bold=bold, color=color)
            y += h
            if n == 0:
                self._rect(s, x, y + rule_gap, Inches(1.5), Inches(0.08), ACCENT)
                y += 2 * rule_gap + Inches(0.08)
            else:
                y += gap
        return s

    def bullets(self, title, items):
        s = self._blank()
        top = self._title(s, title)
        self._flow(s, items, MARGIN + Inches(0.3), top + GAP,
                   W - 2 * MARGIN - Inches(0.6), H - top - MARGIN)
        return s

    def equation(self, latex, title=None, caption=None):
        """One display formula, centered on the slide (24 pt, LaTeX)."""
        s = self._blank()
        top = self._title(s, title) if title else self._top_no_title(s)
        png, w_pt, h_pt = latex_math.render(latex, self.math_dir, display=True,
                                            size_pt=BODY_PT, max_width_in=fs.CONTENT_W)
        w, h = Emu(int(w_pt * EMU_PER_PT)), Emu(int(h_pt * EMU_PER_PT))
        y = top + (H - top - MARGIN - h) / 2
        s.shapes.add_picture(png, int((W - w) / 2), int(y), w, h)
        if caption:
            self._caption(s, caption)
        return s

    def image(self, path, title=None, caption=None):
        """A FULL-slide figure, as large as the area under the title allows."""
        return self.images([path], title=title, caption=caption)

    def images(self, paths, title=None, caption=None, labels=None):
        """1 picture = FULL, 2 = two HALF columns, 3-4 = grid; each fills its cell."""
        s = self._blank()
        top, bottom = self._area(s, title, caption)
        n = len(paths)
        cols, rows = (n, 1) if n <= 3 else (2, 2)
        lab_h = line_h(SMALL_PT) if labels else 0
        cw = (W - 2 * MARGIN - (cols - 1) * GAP) / cols
        ch = (bottom - top - (rows - 1) * GAP) / rows - lab_h
        for i, p in enumerate(paths):
            r, c = divmod(i, cols)
            x, y = MARGIN + c * (cw + GAP), top + r * (ch + lab_h + GAP)
            self._fit_picture(s, p, x, y, cw, ch)
            if labels:
                self._text(s, labels[i], x, y + ch, cw, lab_h, size=SMALL_PT, center=True)
        if caption:
            self._caption(s, caption)
        return s

    def image_text(self, path, items, title=None, side="left"):
        """A HALF-slide figure next to a column of text / formulas."""
        s = self._blank()
        top, bottom = self._area(s, title, None)
        half = (W - 2 * MARGIN - GAP) / 2
        img_x = MARGIN if side == "left" else MARGIN + half + GAP
        txt_x = MARGIN + half + GAP if side == "left" else MARGIN
        self._fit_picture(s, path, img_x, top, half, bottom - top)
        self._flow(s, items, txt_x + Inches(0.1), top, half - Inches(0.1), bottom - top,
                   center_v=True)
        return s

    def video(self, path, title=None, caption=None, poster=None):
        """A video (720p) scaled to fill the slide. ``poster`` defaults to the
        .png written next to it by one_capture.record(); PowerPoint shows it
        before playback and in the exported PDF."""
        s = self._blank()
        top, bottom = self._area(s, title, caption)
        poster = poster or os.path.splitext(path)[0] + ".png"
        iw, ih = Image.open(poster).size
        x, y, w, h = _fit(iw, ih, MARGIN, top, W - 2 * MARGIN, bottom - top)
        s.shapes.add_movie(os.path.abspath(path), x, y, w, h,
                           poster_frame_image=os.path.abspath(poster), mime_type="video/mp4")
        if caption:
            self._caption(s, caption)
        return s

    def arrow(self, x1, y1, x2, y2, label=None, both=False):
        """Arrow on the slide just added, from (x1, y1) to (x2, y2) in inches
        from the top-left corner: 1.5 pt line with an open two-line head (never
        a filled triangle). ``label`` (20 pt) is placed at the tail end."""
        from pptx.enum.shapes import MSO_CONNECTOR
        from pptx.oxml import parse_xml
        s = self.prs.slides[-1]
        c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                   Inches(x2), Inches(y2))
        c.line.width = Pt(fs.LINE_PT)
        c.line.color.rgb = TEXT_COLOR
        ln = c.line._get_or_add_ln()
        ns = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
        if both:
            ln.append(parse_xml(f'<a:headEnd {ns} type="arrow" w="lg" len="lg"/>'))
        ln.append(parse_xml(f'<a:tailEnd {ns} type="arrow" w="lg" len="lg"/>'))
        c._element.spPr.append(parse_xml(f'<a:effectLst {ns}/>'))   # no shadow from the theme
        if label:
            w = Inches(3)
            self._text(s, label, Inches(x1) - w / 2, Inches(y1) - line_h(SMALL_PT) - Inches(0.05),
                       w, line_h(SMALL_PT), size=SMALL_PT, center=True)
        return c

    def notes(self, text):
        """Speaker notes for the slide just added: the place for the full
        sentences and details that do not belong on the slide."""
        self.prs.slides[-1].notes_slide.notes_text_frame.text = text

    def save(self, path):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self.prs.save(path)
        try:                            # the design check only advises, it never stops a save
            design = [f"slide {no}: {msg}" for no, msg in design_problems(self.prs)]
        except Exception as e:                            # noqa: BLE001
            design = [f"the design check could not run ({type(e).__name__}: {e})"]
        for w in self.warnings + design:
            print("WARNING:", w)
        return os.path.abspath(path)

    # ============================================================ internals
    def _blank(self):
        return self.prs.slides.add_slide(self.prs.slide_layouts[6])

    def _rect(self, s, x, y, w, h, color):
        from pptx.enum.shapes import MSO_SHAPE
        r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, int(x), int(y), int(w), int(h))
        r.fill.solid()
        r.fill.fore_color.rgb = color
        r.line.fill.background()
        r.shadow.inherit = False

    def _logo(self, s):
        """Logo in the top-right corner of the title bar; returns its width."""
        if not self.logo:
            return 0
        iw, ih = Image.open(self.logo).size
        lw = int(LOGO_H * iw / ih)
        s.shapes.add_picture(self.logo, int(W - LOGO_RIGHT - lw), int(LOGO_TOP), lw, LOGO_H)
        return lw

    def _title(self, s, title):
        lw = self._logo(s)
        right = lw + LOGO_RIGHT + Inches(0.3) if lw else Inches(0.4)
        self._text(s, title, Inches(0.4), LOGO_TOP, W - Inches(0.4) - right, LOGO_H,
                   size=TITLE_PT, bold=True)
        return TITLE_H

    def _top_no_title(self, s):
        """Slide without a title: still show the logo; content starts below it."""
        return TITLE_H if self._logo(s) else MARGIN

    def _area(self, s, title, has_caption):
        top = self._title(s, title) if title else self._top_no_title(s)
        bottom = H - MARGIN - (line_h(SMALL_PT) + Inches(0.05) if has_caption else 0)
        return top, bottom

    def _caption(self, s, caption):
        if "$" not in caption and _text_width_pt(caption, SMALL_PT) > (W - 2 * MARGIN) / EMU_PER_PT:
            self._warn(f"caption longer than one line, shorten it: {caption[:50]!r}")
        self._line(s, caption, MARGIN, H - MARGIN - line_h(SMALL_PT), W - 2 * MARGIN,
                   size=SMALL_PT, center=True)

    def _fit_picture(self, s, path, x, y, w, h):
        iw, ih = Image.open(path).size
        px, py, pw, ph = _fit(iw, ih, x, y, w, h)
        s.shapes.add_picture(os.path.abspath(path), px, py, pw, ph)
        name = os.path.basename(path)
        if pw * ph < 0.8 * w * h:
            self._warn(f"{name} covers only {pw * ph / (w * h):.0%} of its place on the slide: "
                       f"make it at the HALF / FULL size (figstyle) so it fills the area")
        problem = fs.fill_problem(path)
        if problem:
            self._warn(f"{name}: {problem}; fill the picture (see figstyle / one_capture)")

    def _flow(self, s, items, x, y, w, h, center_v=False):
        """Stack bullet rows top-down. A str item is a 24 pt bullet; a list item
        holds 20 pt sub-bullets. Rows with $...$ are LaTeX images."""
        rows = []
        for it in items:
            subs = it if isinstance(it, (list, tuple)) else None
            for t in (subs or [it]):
                t = fs.cap_first(t)
                if _colon_form(t):
                    self._warn(f"bullet in the 'Label: explanation' form, write one short phrase "
                               f"without a colon: {t[:50]!r}")
                if t.count(",") + t.count("，") >= 2:
                    self._warn(f"bullet chains clauses with commas, keep it one short phrase: "
                               f"{t[:50]!r}")
                if _semicolon_form(t):
                    self._warn(f"bullet joins clauses with a semicolon, split it or keep one "
                               f"phrase: {t[:50]!r}")
                size, mark, indent = (SMALL_PT, "– ", Inches(0.4)) if subs else (BODY_PT, "• ", 0)
                rw = w - indent
                if "$" in t:
                    png, w_pt, h_pt = latex_math.render(mark + t, self.math_dir, size_pt=size,
                                                        max_width_in=rw / 914400)
                    self._check_runt(png, h_pt, size, t)
                    n = max(1, round(h_pt / (size * 1.25)))
                    rows.append(("img", png, indent, Emu(int(w_pt * EMU_PER_PT)),
                                 Emu(int(h_pt * EMU_PER_PT)), size))
                else:
                    n = max(1, math.ceil(_text_width_pt(mark + t, size) / (rw / EMU_PER_PT)))
                    rows.append(("txt", mark + t, indent, rw, line_h(size) * n + Pt(4), size))
                if n > 2:
                    self._warn(f"bullet runs to {n} lines, cut it to a short phrase "
                               f"(1 line, at most 2; details go to deck.notes()): {t[:50]!r}")
        if len(rows) > MAX_ROWS:
            self._warn(f"{len(rows)} bullet rows, keep at most {MAX_ROWS} (split the slide "
                       f"or move details to deck.notes())")
        words = sum(_word_count(t) for it in items
                    for t in (it if isinstance(it, (list, tuple)) else [it]))
        if words > MAX_WORDS:
            self._warn(f"about {words} words of text, keep it under {MAX_WORDS}: use "
                       f"keywords, not sentences")
        space = Pt(10)
        total = sum(r[4] for r in rows) + space * (len(rows) - 1)
        cy = y + ((h - total) / 2 if center_v and total < h else 0)
        for kind, content, indent, rw, rh, size in rows:
            if kind == "img":
                s.shapes.add_picture(content, int(x + indent), int(cy), rw, rh)
            else:
                self._text(s, content, x + indent, cy, rw, rh, size=size, anchor=MSO_ANCHOR.TOP)
            cy += rh + space

    def _warn(self, msg):
        self.warnings.append(f"slide {len(self.prs.slides)}: {msg}")

    def _check_runt(self, png, h_pt, size, text):
        """A LaTeX row that wrapped and left only a few words on its last line
        is recorded in self.warnings (printed by save())."""
        if h_pt < size * 1.25 * 1.6:            # one line: nothing to check
            return
        frac = _last_line_frac(png[:-4] + ".pdf")
        if frac is not None and frac < 1 / 2:
            self._warn(f"last line only {frac:.0%} full, reword to pull it up: {text[:60]!r}")

    def _line(self, s, text, x, y, w, size=BODY_PT, center=False, bold=False):
        text = fs.cap_first(text)
        if "$" in text:
            if bold:
                text = r"\textbf{" + text + "}"
            png, w_pt, h_pt = latex_math.render(text, self.math_dir, size_pt=size,
                                                max_width_in=w / 914400)
            self._check_runt(png, h_pt, size, text)
            iw, ih = Emu(int(w_pt * EMU_PER_PT)), Emu(int(h_pt * EMU_PER_PT))
            ix = x + (w - iw) / 2 if center else x
            s.shapes.add_picture(png, int(ix), int(y), iw, ih)
        else:
            self._text(s, text, x, y, w, line_h(size), size=size, center=center, bold=bold)

    def _text(self, s, text, x, y, w, h, size=BODY_PT, bold=False, center=False,
              color=TEXT_COLOR, anchor=MSO_ANCHOR.MIDDLE):
        text = fs.cap_first(text)
        if "$" in text:
            ly = y + max(0, (h - line_h(size)) / 2) if anchor == MSO_ANCHOR.MIDDLE else y
            return self._line(s, text, x, ly, w, size=size, center=center, bold=bold)
        tf = s.shapes.add_textbox(int(x), int(y), int(w), int(h)).text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = text
        if center:
            p.alignment = PP_ALIGN.CENTER
        for r in p.runs:
            r.font.size, r.font.bold, r.font.name = Pt(size), bold, self.font
            r.font.color.rgb = color


# shapes that only decorate (names of PowerPoint's preset geometries)
_ORNAMENTS = ("star", "heart", "cloud", "sun", "moon", "smileyFace", "lightningBolt", "ribbon",
              "ellipseRibbon", "wave", "doubleWave", "irregularSeal", "horizontalScroll",
              "verticalScroll", "bevel", "plaque", "foldedCorner")


def design_problems(prs):
    """(slide number, message) for what breaks the design standard
    (references/design.md) on the slides of a python-pptx Presentation:
    colours outside the house palette, tinted, gradient or theme-coloured
    fills, rounded and ornamental shapes, shadows and other effects, text
    that is too faint, pictographs. Pictures and videos are not looked at,
    and everything Deck places itself passes. Nothing is changed."""
    from lxml import etree
    from pptx.oxml.ns import nsmap, qn
    ns = nsmap("a", "p")
    xp = lambda node, path: etree._Element.xpath(node, path, namespaces=ns)
    theme_ok = {"bg1", "lt1", "tx1", "dk1"}                 # white and black of the theme
    out = []
    for no, slide in enumerate(prs.slides, 1):
        said = set()

        def note(msg):
            if msg not in said:
                said.add(msg)
                out.append((no, msg))

        def colour(val, role):
            hx = "#" + val.upper()
            k = fs.kind(hx)
            if k == "off":
                note(f"colour {hx} is outside the house palette. Use the figstyle names: "
                     f"rgb(figstyle.INK), GREY, RED and BLUE, and YELLOW, GREEN and LIGHT "
                     f"for fills.")
            elif k == "pale":
                note(f"pale tinted fill {hx}, the mark of a machine-made slide. Leave the "
                     f"shape white, or highlight one thing with rgb(figstyle.YELLOW).")
            elif (role == "text" and fs.luminance(hx) < 0.85
                  and fs.contrast(hx) < fs.MIN_TEXT_CONTRAST):
                note(f"text in {hx} is hard to read on white (contrast {fs.contrast(hx):.1f}, "
                     f"it needs {fs.MIN_TEXT_CONTRAST}). Text is INK, or RED or BLUE for the "
                     f"one phrase that matters.")

        for el in slide._element.iter(qn("p:sp"), qn("p:cxnSp")):
            sp = el.find(qn("p:spPr"))
            if sp is None:
                continue
            style = el.find(qn("p:style"))
            themed = lambda ref: style is not None and bool(xp(style, f"./a:{ref}[@idx!='0']"))
            geom = (xp(sp, "./a:prstGeom/@prst") or [""])[0]
            if "round" in geom.lower() or geom in ("flowChartAlternateProcess",
                                                   "flowChartTerminator"):
                note("rounded shape. Boxes have square corners (MSO_SHAPE.RECTANGLE).")
            elif geom.startswith(_ORNAMENTS):
                note(f"ornamental shape ({geom}). Slides carry no stars, ribbons or badges.")
            fill = xp(sp, "./a:solidFill|./a:gradFill|./a:pattFill|./a:noFill|./a:blipFill"
                          "|./a:grpFill")
            if not fill:
                if themed("fillRef"):
                    note("a shape takes its fill from the theme, which is blue. Set it: "
                         "shape.fill.solid(), then shape.fill.fore_color.rgb = "
                         "rgb(figstyle.WHITE).")
            elif fill[0].tag == qn("a:gradFill"):
                note("gradient fill. Fills are flat.")
            elif fill[0].tag == qn("a:solidFill"):
                for val in xp(fill[0], "./a:srgbClr/@val"):
                    colour(val, "fill")
                if set(xp(fill[0], "./a:schemeClr/@val")) - theme_ok:
                    note("a fill uses a colour of the theme. Use a house colour, for example "
                         "rgb(figstyle.YELLOW).")
            ln = sp.find(qn("a:ln"))
            lfill = (xp(ln, "./a:solidFill|./a:gradFill|./a:noFill|./a:pattFill")
                     if ln is not None else [])
            if not lfill:
                if themed("lnRef"):
                    note("a shape or connector takes its line colour from the theme, which "
                         "is blue. Set shape.line.color.rgb = rgb(figstyle.INK).")
            elif lfill[0].tag == qn("a:solidFill"):
                for val in xp(lfill[0], "./a:srgbClr/@val"):
                    colour(val, "line")
                if set(xp(lfill[0], "./a:schemeClr/@val")) - theme_ok:
                    note("a line uses a colour of the theme. Use a house colour, for example "
                         "rgb(figstyle.INK).")
            fancy = xp(sp, "./a:effectLst/*|./a:scene3d|./a:sp3d")
            if fancy or (not xp(sp, "./a:effectLst") and themed("effectRef")):
                note("shadow or another effect on a shape. Slides are flat: set "
                     "shape.shadow.inherit = False.")
            for val in xp(el, ".//a:rPr/a:solidFill/a:srgbClr/@val"):
                colour(val, "text")
            if set(xp(el, ".//a:rPr/a:solidFill/a:schemeClr/@val")) - theme_ok:
                note("text uses a colour of the theme. Text is INK, or RED or BLUE for the "
                     "one phrase that matters.")
            found = fs.pictographs("".join(xp(el, ".//a:t/text()")))
            if found:
                note(f"pictograph(s) in the text ({', '.join(found[:4])}). Say it in words.")
    return out


_FONT = None
_WEAK_END = {"a", "an", "the", "of", "for", "and", "or", "in", "on", "with", "to", "by",
             "from", "via", "at", "as"}


def balance_lines(text, size, max_pt, bold=False, units="words"):
    """Break ``text`` into the fewest lines that fit ``max_pt``, with the
    lines as equal in length as possible (no lone word or author on the last
    line). ``units="names"`` breaks an author list only between names
    ("A, B, C and D"). Text that already holds "\\n" is kept as written."""
    import re
    if "\n" in text:
        return text.split("\n")
    text = " ".join(text.split())
    if units == "names":
        spans = [m.span() for m in re.finditer(r"(?:and )?[^,，、]+?(?:[,，、]|(?= and )|$)", text)]
    else:
        # words; Chinese / Japanese has no spaces, so every character is a unit
        # (closing punctuation stays with the character before it)
        cjk = r"\u3040-\u30ff\u3400-\u9fff"
        spans = [m.span() for m in re.finditer(
            rf"[{cjk}][，。、：；！？）」』】》ー]*|[^\s{cjk}]+", text)]
    toks = [text[a:b].strip() for a, b in spans]
    line = lambda a, b: text[spans[a][0]:spans[b - 1][1]].strip()
    k = 1.07 if bold else 1.0                      # bold Arial is a little wider
    width = lambda a, b: _text_width_pt(line(a, b), size) * k
    n_tok = len(toks)
    for n in range(1, n_tok + 1):
        # best[i][j]: (cost, breaks) for toks[:i] in j lines; cost = squared
        # distance of every line from the average length (so neither the first
        # nor the last line is left with one short word), plus a penalty for a
        # line ending in a weak word ("of", "and") and a small bonus for a
        # break after a comma or colon (between phrases)
        mean = width(0, n_tok) / n
        best = {(0, 0): (0.0, [])}
        for j in range(1, n + 1):
            for i in range(j, n_tok + 1):
                cand = None
                for h in range(j - 1, i):
                    if (h, j - 1) not in best:
                        continue
                    w = width(h, i)
                    if w > max_pt and i - h > 1:
                        continue
                    end = toks[i - 1] if i < n_tok and units == "words" else ""
                    bonus = (0.04 if end.lower() in _WEAK_END else             # "... of"
                             -0.01 if end[-1:] in ",:;" and units == "words" else 0)
                    c = best[(h, j - 1)][0] + ((w - mean) / max_pt) ** 2 + bonus
                    if cand is None or c < cand[0]:
                        cand = (c, best[(h, j - 1)][1] + [i])
                if cand:
                    best[(i, j)] = cand
        if (n_tok, n) in best:
            cuts = [0] + best[(n_tok, n)][1]
            return [line(a, b) for a, b in zip(cuts, cuts[1:])]
    return [text]


def _text_width_pt(s, size):
    """Rendered width in pt: measured with Arial (or a metric-compatible font);
    CJK characters count as 1 em."""
    global _FONT
    if _FONT is None:
        from PIL import ImageFont
        _FONT = False
        for name in ("arial.ttf", "Arial.ttf", "LiberationSans-Regular.ttf",
                     "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                     "/Library/Fonts/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"):
            try:
                _FONT = ImageFont.truetype(name, 100)
                break
            except OSError:
                pass
    cjk = sum(1 for ch in s if ord(ch) > 0x2E80)
    latin = "".join(ch for ch in s if ord(ch) <= 0x2E80)
    if _FONT:
        w_latin = _FONT.getlength(latin) / 100 * size
    else:
        w_latin = len(latin) * size * 0.5
    return w_latin + cjk * size


def _last_line_frac(pdf):
    """How full the last line of a LaTeX-rendered row is (0..1). Rows are
    words grouped by vertical overlap, so sub/superscripts stay in their line."""
    import fitz
    with fitz.open(pdf) as doc:
        words = doc[0].get_text("words")
    rows = []
    for x0, y0, x1, y1, *_ in sorted(words, key=lambda w: (w[1] + w[3]) / 2):
        for r in rows:
            if y0 < r[3] - (r[3] - r[1]) * 0.3 and y1 > r[1] + (r[3] - r[1]) * 0.3:
                r[0], r[1], r[2], r[3] = min(r[0], x0), min(r[1], y0), max(r[2], x1), max(r[3], y1)
                break
        else:
            rows.append([x0, y0, x1, y1])
    if len(rows) < 2:
        return None
    rows.sort(key=lambda r: r[1])
    left = min(r[0] for r in rows)
    width = max(r[2] for r in rows) - left
    return (rows[-1][2] - rows[-1][0]) / width if width > 0 else None


def _colon_form(text):
    """True for 'Label: explanation' bullets (a short lead phrase, a colon, more
    text). Colons inside math and times like 10:30 do not count."""
    import re
    plain = re.sub(r"\$[^$]*\$", "M", text)
    m = re.match(r"\s*([^:：]{1,40})[:：]\s*\S", plain)
    return bool(m) and not re.search(r"\d[:：]\d", plain)


def _semicolon_form(text):
    """True when a semicolon (outside math) joins two clauses."""
    import re
    return bool(re.search(r"\S\s*[;；]\s*\S", re.sub(r"\$[^$]*\$", "M", text)))


def _word_count(text):
    """Words, ignoring LaTeX math; two CJK characters count as one word."""
    import re
    text = re.sub(r"\$[^$]*\$", " x ", text)
    cjk = sum(1 for ch in text if ord(ch) > 0x2E80)
    latin = "".join(" " if ord(ch) > 0x2E80 else ch for ch in text)
    return len(latin.split()) + (cjk + 1) // 2


def _fit(iw, ih, x, y, w, h):
    """Largest (x, y, w, h) with the image's aspect ratio inside the box, centered."""
    scale = min(w / iw, h / ih)
    pw, ph = int(iw * scale), int(ih * scale)
    return Emu(int(x + (w - pw) / 2)), Emu(int(y + (h - ph) / 2)), Emu(pw), Emu(ph)
