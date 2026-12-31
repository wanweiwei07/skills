---
name: project-studio
description: Make documents (slides / PowerPoint decks, papers, reports) whose figures and videos are rendered with the `one` robotics library, inside a dated project folder viewed in VS Code. Use when the user asks to make, write or prepare slides, a presentation, a PPT, a paper, a report or a document, especially about robots, grasping, motion planning or anything shown with `one`. Also use when they ask for a figure, screenshot, animation or video of a `one` scene for a document. The skill is also called 项目工作室 (project studio), and it was named doc-maker before.
---

# project-studio

Produces a document folder in the user's **current working directory**:

```
YYYYMMDD_<name>/          e.g. 20261122_grasp_planning   (no name given → YYYYMMDD_document)
├── scripts/   one programs that generate every picture and video (re-runnable)
├── imgs/      screenshots rendered by those scripts
├── videos/    animations recorded by those scripts (+ a .png poster per video)
├── slides/    <name>.pptx built from imgs/ + videos/, and its exported <name>.pdf
├── tex/       LaTeX source of the paper (main.tex, refs.bib) and the compiled main.pdf
├── citations/ the PDF of every cited paper (<bibkey>.pdf) and index.md
└── .vscode/   settings so LaTeX Workshop rebuilds the PDF on every save
```

Everything for one document lives in this one folder. Helper scripts are in the
`scripts/` folder **next to this SKILL.md** (call it `SKILL_SCRIPTS` below;
usually `%USERPROFILE%\.claude\skills\project-studio\scripts`). Resolve it to an
absolute path once and reuse it.

The skill was named doc-maker until December 2026. The scripts of a document
made before that point to a `...\skills\doc-maker\scripts` folder. When you
work on such a document, change that path to `SKILL_SCRIPTS`.

Talk to the user in the language they use.

## 1. Check the environment first

Find a Python that can `import one` (try `python`, then `py -3.12`, then `py`).
Run:

```
<python> SKILL_SCRIPTS/check_env.py            # or --slides / --paper for just one part
```

For every `MISSING` line:

- **VS Code, Python packages, LaTeX, VS Code extensions**: tell the user what is
  missing, show the printed install command, and **ask whether you should
  install it**. Install only after they say yes; then re-run the check.
- **one**: same — explain it is the lab's robotics library
  (https://github.com/wanweiwei07/one), ask where to clone it, and with their
  OK run the printed `git clone … && pip install -e .`.
- **PowerPoint / LibreOffice** (needed to export slides to PDF): on Windows
  PowerPoint is preferred, but you cannot install it — ask the user to install
  Microsoft PowerPoint themselves, or offer to install LibreOffice instead. On
  Linux / macOS use LibreOffice (offer the printed install command; `sudo`
  needs the user). WPS cannot be driven from scripts, so it does not count.
- **Linux without a desktop** (SSH, servers): `one`'s off-screen rendering still
  needs an OpenGL display. Run figure scripts with `xvfb-run -a <python> …`
  (offer `sudo apt install xvfb` if missing).

`OPTION` lines are nice to have (e.g. the VS Code PDF viewer extension, needed
to view slide PDFs inside VS Code); offer them the same way.

Use the Python that passed the check for every later step.

## 2. Create the document folder

```
<python> SKILL_SCRIPTS/new_doc.py "<name>"          # add --tex when a paper is needed
```

- Name: from the user's request (short, e.g. "grasp planning"); spaces become
  `_`. If they gave none, omit it → `YYYYMMDD_document`.
- If the folder already exists the script reuses it — keep working in it, do not
  make a second one.
- Then open it in VS Code so they can watch files appear: `code <folder>`.

## 3. House style (always)

| Rule | Value |
|---|---|
| Slide text | Cover title **44 pt**; slide titles **32 pt**; body text **24 pt**; secondary text (sub-bullets, labels under pictures, captions) **20 pt**. Formulas on slides are typeset at the size of the text they belong to |
| Font | **Arial** on slides and in figures. Text that LaTeX typesets (figure labels, formulas on slides) uses Helvetica or TeX Gyre Heros, which have the same letter widths and look the same. Formulas keep LaTeX math letters. Do not switch to another font |
| Text inside figures | **16 pt, one size and one typeface for all text in a figure**: titles, axis labels, ticks, legends, annotations, colorbars, labels drawn into diagrams or renders. No big title over small ticks, no tiny annotations. `figstyle.save()` forces every text item to 16 pt and prints what it changed; never pass `fontsize=` / `labelsize=`. Only formulas use the LaTeX math font |
| Concise slides | Slides carry **keywords and short phrases, not paragraphs**: each bullet one line (at most two), at most **6** bullet rows and about **40 words** per slide, captions one line. Full sentences, explanations and numbers to say aloud go into speaker notes (`deck.notes(...)`). If there is more to show, split it over two slides or replace the text with a figure. `deck.save()` warns when a slide breaks these limits; fix every warning |
| Capital first letter | Every label, legend entry, annotation, axis label, caption, bullet and title **starts with a capital letter** ("Joint angle [rad]", not "joint angle [rad]"). `figstyle.save()` and `Deck` fix it automatically; still write it that way. Variables go in math (`$x$`, `$q_1$`) so they are not capitalized; the library name `one` stays lower case. Words that a program stamped on a saved picture, such as a legend or a status line, are pixels that `save()` cannot change. Cut them away and write them again with `figstyle.label()` |
| Line width | **1.5 pt** for every line: plot curves, axes, ticks, arrows / connectors drawn on slides |
| Arrows | **Open arrow head made of two lines** (`->`), never a filled black triangle. In plots: `ax.annotate("Contact", xy=..., xytext=..., arrowprops=figstyle.ARROW)` (`figstyle.save()` converts filled heads; do not use `ax.arrow()`). On slides: `deck.arrow(x1, y1, x2, y2, label=...)` (inches from the top-left corner) |
| Cover | Drawing-paper background with a hazard stripe, title block on the left, and the lab's Workman figure on the right **only when the talk fits its field**. Decide this yourself from the content of the deck, do not ask: `scene="industry"` for assembly, screwing, drilling, machining, factory or warehouse work; `scene="garden"` for agriculture, plants, pruning, harvesting; `scene="lab"` for liquids, materials, chemistry, biology, medical or laboratory automation; `scene="kitchen"` for cooking, cutting food, housework, home or care robots. For pure theory (kinematics, optimization, learning methods, surveys) or any other subject pass no `scene`, and the cover has no figure. Judge by what the robot does in the talk, not by a single word. When two fields fit, take the one of the main experiment. A render of the user's own robot goes there only on request: `image=` with `OffscreenCapture(base, layout="cover")` and `frame(..., group=None)` |
| Logo | On **every slide except the cover**: the lab logo (`assets/logo.png`, transparent background) sits in the top-right corner of the title bar, 1.1 in tall (two lines of the 32 pt title, so its lettering is close to the 16 pt figure text), 0.22 in from the top and 0.4 in from the right edge (the same inset as the title on the left). Keep that corner free. The cover has no logo. `Deck(logo=None)` only if the user asks for no logo, `Deck(logo="path.png")` for another logo |
| Formulas | Typeset by **LaTeX** — in slides too. Never use PowerPoint's equation editor or Unicode pseudo-math |
| Figure size | Made at the exact size of a **HALF** slide (6.34 × 5.85 in) or a **FULL** slide (12.83 × 5.85 in) of a 16:9 deck. Try HALF first; use FULL only when the content does not fit legibly in half |
| Videos | **1280 × 720 (720p, 16:9)** by default |
| No short dangling lines | A paragraph / bullet / caption must not end with a line holding only a word or two and mostly blank. **Reword** it (cut a redundant word, use a shorter phrase, or merge two short sentences) so the leftover pulls up into the line above. Slides: a wrapped line must be at least **half** full; paper: the last line of a paragraph at least **one third** full. Never fix it by shrinking the font, changing margins, or `\vspace` |
| Sentences, not "Label: explanation" or "...; add-on" | In the paper, captions, speaker notes and any prose, write full sentences. Do not open with a phrase and a colon followed by the explanation ("Grasp planning: we sample ..."); write "We plan grasps by sampling ... It then ...". End the sentence with a period and start the next one again with a subject. On slides a bullet is one short phrase without a colon ("Antipodal grasp sampling", not "Grasp: antipodal sampling"). Likewise never join a short explanatory clause to a sentence with a semicolon ("The grasp is stable; the friction is high."). Make it a sentence of its own ("The grasp is stable. It has high friction.") or join it with a real connective (because, so, and). Lists of definitions in a table are fine. `deck.save()` warns about bullets in the colon or semicolon form |
| Short, simple sentences | Applies to the abstract and the body text (and speaker notes). The title, author list, affiliations, headings, captions and the reference list are not checked. One idea per sentence. Do not chain clause after clause with commas ("The robot picks the bunny, which lies on the table, rotates it, and places it in the box, as shown in Fig. 2."). Split it into short sentences ("The robot picks the bunny from the table. It rotates the bunny and places it in the box (Fig. 2)."). Aim for at most two commas and about 25 words per sentence. `check_style.py` lists the sentences to simplify, and `deck.save()` warns about bullets with two or more commas |
| Balanced title and author lines | When the title or the author list needs more than one line, break it so the lines are about equal and the break falls at a natural place: between phrases in a title, between names in an author list. Never leave one author or one word alone on the last line. On slides `deck.title(title, subtitle, authors=[...])` does this automatically. In LaTeX `\author{}` does not wrap, so break it by hand with `\\` between names, and break a long title between phrases. `check_lines.py` flags centered lines whose last line is less than half the one above, and lines that run off the page |
| Figures filled, no large empty space | The content of every figure reaches close to its edges: no wide blank margins, no small subject in a big empty frame, no plot squeezed into the middle by `aspect='equal'` or fixed limits. Fix it with a better view, `zoom=2` on the part that matters (caption says "x2"), HALF instead of FULL, or two panels / views side by side, never by breaking the scale group. `figstyle.save()`, `one_capture.snapshot()` and `deck.save()` print a `WARNING` for pictures with large empty areas or that do not fill their place on the slide |

The sizes and fonts live in `SKILL_SCRIPTS/figstyle.py`; `slides.py`,
`one_capture.py` and `latex_math.py` already follow them — use the helpers
rather than hand-placing things, so the rules hold automatically. Because a
figure is made at the size it is shown, 16 pt in the figure is 16 pt on the
slide (smaller than the 20–24 pt slide text, as it should be); do not rescale figures afterwards. Paper figures reuse the same files.

If a video cannot reasonably be 720p 16:9 (e.g. a tall robot that would be
tiny in a wide frame, or the user wants a different size), explain the problem
and ask the user what they prefer before recording at another `size=`.

### Design standard (nothing may look machine-made)

A reader spots a generated document by its decoration. The usual signs are
boxes tinted pale blue, peach and mint, rounded corners and translucent dots.
A new colour for every series, emoji and shadows are further signs. A
document from the lab looks like an engineer's drawing instead. It is ink on
white paper with square shapes, and the colours of the logo appear only where
they mean something. **Read `references/design.md` (next to this SKILL.md)
before the first figure, diagram, table or slide of a document.** The rows
below are its short form. They add to the house style above and change none
of it.

| Rule | Value |
|---|---|
| Ink first | Text, axes, outlines and the main data are ink on white. A colour appears only when it carries a meaning that the caption or a label states, and it keeps that meaning in every figure of the document. Colour never decorates and never groups. Stages, rows, columns and boxes are told apart by position, a label or a frame (`figstyle.group`) |
| House colours | `figstyle.INK`, `GREY`, `RED` and `BLUE` draw text, lines and markers, and data series take them in this order. `YELLOW`, `GREEN` and `LIGHT` are fills. Yellow highlights, green is for what is green in reality, and light grey marks given or inactive parts. Scripts use these names and never write a hex code or a colour of the plotting library. A figure uses ink, grey and at most two colours. Renders, photos, the cover and the logo keep their own colours |
| One emphasis | At most one thing per figure or slide is emphasised, which is the result or the new step. It is the `RED` curve, the `YELLOW` box (`figstyle.box(..., emphasis=True)`) or the bold value in a table. Everything else stays ink and grey |
| Flat and solid | No transparency, gradient, shadow, glow or 3D effect. The one glow is the white glow of a label over a picture. Overlapping points are hollow markers (`figstyle.points(k, open=True)`). A band or a span is a solid `figstyle.tint(color)`. Ordered steps use `figstyle.shades(color, n)`. A light tint has only these two uses and is never the background of a box, row or column |
| Square shapes on a grid | A box is a white rectangle with a 1.5 pt ink outline and square corners. The boxes of a diagram have one size and sit on a grid with equal gaps (`figstyle.canvas`, `cells`, `box`). Links run horizontally and vertically (`figstyle.link`). No rounded boxes, pills or cards. `figstyle.save()` squares rounded boxes |
| Never colour alone | Curves in one plot also differ in line style or marker (`**figstyle.series(k)`, `**figstyle.points(k)`), or carry their name next to them, because red, blue and grey print as the same grey. Text needs a contrast of 4.5 against its background, and lines and markers need 3. Red and green are never the only difference between two things |
| The right form | A trend is a line plot. A comparison of a few conditions is bars from zero. Repeated trials are all points with a line at the median. Two to four numbers go into the text or a table, not into a chart. A physical process is shown with renders or photos, not with boxes of text. No pie with more than five slices, no rainbow colour map, no headline inside a figure |
| Tables | A table has three horizontal rules and no vertical lines. No cell, row or column is tinted. The value that matters is bold. Numbers are set flush right with the unit in the header. On slides use `figstyle.table(rows, bold=...)`, and in the paper `booktabs` |
| No pictographs | No emoji, icons, clip art, stars or badges in figures, on slides or in the paper. A picture of a thing is a render or a photo of the real thing with ink labels |
| Labels on pictures | The name of a part on a render or a photo is ink text with a white glow and a leader arrow, `figstyle.label(ax, "Gripper", xy, xytext)`. Other text over a picture takes `path_effects=figstyle.glow()`. Text over a picture never sits on a white box, which looks like a patch stuck on the picture. The arrows of one picture have one colour, yellow on a dark picture and red on a light one, and `label()` chooses it |
| Checks | `figstyle.save()` and `deck.save()` print a `WARNING` for each break of these rules, and `check_design.py <doc>` checks the deck and the LaTeX source. Fix every warning. A program cannot judge whether a colour means something, so also look at each picture with the check list at the end of `references/design.md` |

## 4. Figures and videos

For every picture or video write a script in `<doc>/scripts/` (e.g.
`scripts/fig_grasp_bunny.py`) and run it **from `<doc>/scripts/`** so the
relative output paths `../imgs/…` and `../videos/…` work.

### Scenes rendered with `one`

Never call `base.run()` and always create the World with `visible=False` —
nothing should pop up on the screen.

```python
import sys; sys.path.insert(0, r"SKILL_SCRIPTS")      # absolute path
from one import ovw, ossop, osso, ouc
from one_capture import OffscreenCapture

base = ovw.World(win_size=(1280, 720), visible=False)
obj = osso.SceneObject.from_file("bunny.stl")
obj.attach_to(base.scene)
ossop.frame().attach_to(base.scene)

cap = OffscreenCapture(base, layout="half")   # "half" or "full" slide size
cap.frame(obj, view="auto")                   # camera fits the target, see below
cap.snapshot("../imgs/bunny_half.png")

def step(i):                                  # move robot / objects / camera per frame
    base.camera.orbit(angle_rad=0.02)
cap.record("../videos/bunny_orbit.mp4", n_frames=180, fps=30, step=step)
# 1280x720, re-framed for 16:9; also writes ../videos/bunny_orbit.png (poster)
```

Learn the scene API from the `one` repo itself (its `CLAUDE.md`,
`docs/API_INDEX.md`, and `examples/`) instead of guessing names. Example
scripts call `base.run()` — keep their scene setup, drop the `run()`.

### Framing rules — make the subject big

The subject the user wants to show must **fill the picture**. A far-away camera
with a tiny robot in the middle of a white image is a failure.

- Always call `cap.frame(targets, view=...)` before `snapshot`/`record`.
  `targets` = the objects / robots that matter (not the whole scene, not the
  floor or a large table unless it is the point). `fill=0.92` is the default.
- Choose `view` for what must be seen: `"auto"` picks the diagonal view with the
  largest silhouette; `"front"`, `"back"`, `"left"`, `"right"`, `"top"`,
  `"iso"`, or a 3-vector from the target toward the camera. E.g. a grasp →
  look so both fingers and the contact are visible; a planar layout → `"top"`.
- If two things must be compared, frame both together (`targets=[a, b]`).
- A tall subject suits `layout="half"` (nearly square); a wide scene suits
  `"full"`. `cap.resize(*figstyle.size_px("full"))` switches size and re-frames.
- For videos, frame on the whole motion: call `frame()` on the targets at the
  pose where they are spread out most (or frame a list of the start and end
  poses' objects), so nothing leaves the picture during the clip.
### Consistent scale across all figures of a document

The same robot / object must look **the same size in every figure** of a paper
or deck: not huge in one figure and tiny in the next. `cap.frame()` does this
automatically through a scale group (`group="main"` by default) stored in
`<doc>/imgs/view_scale.json`:

- Every picture in the group shows the same world height across the image, so
  HALF, FULL and video frames of the same subject match on the slide and in the
  paper. The group grows to fit the largest subject; when it grows, it prints
  which earlier figure scripts to **re-run** — do it, then check the set again.
- Use one group per kind of subject when sizes differ by a lot (e.g.
  `group="cell"` for the whole work cell, `group="gripper"` for hand-object
  scenes). Inside a group never frame freely (`group=None`) just to make one
  picture fill up.
- Close-ups for detail: `cap.frame(detail_target, zoom=2)` (or 3, 4) — a fixed
  multiple of the group scale, never an arbitrary zoom. Say the factor in the
  caption ("Contact region, ×2"), and keep the zoom factors in one document to
  as few values as possible.
- Before finishing, put all renders side by side (tile the PNGs scaled to slide
  size) and look: the same object must have the same size everywhere except in
  marked close-ups.

- **Look at every image you produce** (open the PNG) before using it. If the
  subject is small, cut off, hidden behind something, or the view does not show
  what the user asked about, change the view / targets and re-render.

### Plots and diagrams (matplotlib)

```python
import sys; sys.path.insert(0, r"SKILL_SCRIPTS")
import figstyle
fig, ax = figstyle.figure("half")             # 16 pt, 1.5 pt lines, LaTeX labels
ax.plot(t, q, label=r"$q_1(t)$")
ax.set_xlabel(r"$t$ [s]")
figstyle.save(fig, "../imgs/joint_traj_half.png")   # keeps the exact slide size
```

Do not override the font sizes or line widths. For many subplots use
`figstyle.figure("full", ncols=2)` etc. Keep text in figures short too
(axis label, unit, a few-word legend entry); explanations belong on the slide
or in the caption, not inside the plot.

Colours and curve styles come from `figstyle` (design standard):

```python
ax.plot(t, q_des, label="Desired", **figstyle.series(0))        # ink, solid
ax.plot(t, q, label="Measured", **figstyle.series(1))           # red, dashed
ax.fill_between(t, lo, hi, color=figstyle.tint(figstyle.RED))   # solid light band, no alpha
ax.plot(x, y, **figstyle.points(0, open=True))                  # hollow points show overlap
```

To put labels or arrows on a `one` render or a photo, do not draw text with
PIL. Show the picture in a figstyle figure, name its parts with
`figstyle.label()` and `figstyle.save()` it, so the labels are 16 pt like
every other figure:

```python
fig, ax = figstyle.figure("half")
ax.imshow(img); ax.axis("off")
figstyle.label(ax, "Gripper", xy=(820, 410), xytext=(1100, 200))   # ink letters with a white glow, and a leader arrow
figstyle.label(ax, "Before", (60, 50))                             # the words alone
figstyle.save(fig, "../imgs/gripper_parts_half.png")
```

`xy` and `xytext` are in the pixels of the picture. The label has no box
under it, because a white box over a picture looks like a patch stuck on it.
`save()` warns about such a box.

A picture that a program saved may already carry words, for example a legend
in lower-case letters or a status line. `save()` cannot change them, because
they are pixels of the picture. Cut that part of the picture away and write
the words again with `figstyle.label()`, so that they start with a capital
letter and follow the language of the document.

### Diagrams and tables

Boxes, links and tables are drawn with the `figstyle` helpers, so that they
come out in the house form (white, square, 1.5 pt ink, one yellow box at
most). Do not build them from `FancyBboxPatch` or tinted rectangles.

```python
fig, ax = figstyle.canvas("full")                                        # blank area, in inches
cell = figstyle.cells("full", ncols=3, nrows=2, gap=0.9)                 # equal boxes that fill the picture
a = figstyle.box(ax, *cell(0, 0), "Camera image", fill=figstyle.LIGHT)   # given input
b = figstyle.box(ax, *cell(1, 0), "Object pose")
c = figstyle.box(ax, *cell(2, 0), "Reachable?", kind="decision")
d = figstyle.box(ax, *cell(2, 1), "Grasp planning", emphasis=True)       # the one new step
e = figstyle.box(ax, *cell(1, 1), "Motion planning")
f = figstyle.box(ax, *cell(0, 1), "Next object", dashed=True)            # optional part
for start, end in ((a, b), (b, c), (d, e), (e, f)):
    figstyle.link(ax, start, end)
figstyle.link(ax, c, d, label="Yes")                                     # side=0 sets a label on the line
figstyle.link(ax, f, a, dashed=True)                                     # back to the start
figstyle.save(fig, "../imgs/flow_full.png")

fig, ax = figstyle.table([["", "Baseline", "Ours"],
                          ["Success rate [%]", "81.0", "94.5"],
                          ["Time per grasp [s]", "12.4", "9.8"]], layout="half", bold=[2])
figstyle.save(fig, "../imgs/results_half.png")
```

`figstyle.group(ax, [b, c], "Perception")` frames boxes that belong together
(leave room for the frame with `cells(margin=0.3)`).
`figstyle.link(ax, c, (c.cx, 3.0), (a.cx, 3.0), a)` takes a way given by its
corner points. `references/design.md` has the full rules.

## 5. Slides

Build the deck with a script `<doc>/scripts/make_slides.py` using the helper,
then export the PDF:

```python
import sys; sys.path.insert(0, r"SKILL_SCRIPTS")
from slides import Deck
deck = Deck(math_dir="../imgs/math")       # LaTeX formula images are cached here
deck.title("Screw Fastening with one", "Lab meeting · 2026-11-22",
           authors=["Alice Smith", "Bob Lee"],   # title and authors in balanced lines
           scene="industry")                     # field of the talk, or leave out: see "Cover"
deck.image("../imgs/scene_full.png", title="Scene")                  # one FULL figure
deck.image_text("../imgs/grasp_half.png", title="Antipodal grasp",   # HALF figure + text
                items=["contacts on opposite faces",
                       r"friction cone: $\|f_t\| \le \mu f_n$"])
deck.images(["../imgs/a_half.png", "../imgs/b_half.png"], title="Before / after",
            labels=["before", "after"])                              # two HALF figures
deck.bullets("Method", ["plain text, 24 pt", r"update: $\dot q = J^{+}(q)\,v$",
                        ["sub-bullet, 20 pt", "another"]])          # list = sub-bullets
deck.equation(r"\min_q \tfrac12\|q-q_0\|^2", title="Objective")      # display formula
deck.video("../videos/bunny_orbit.mp4", title="Orbit view")          # poster = .png
deck.notes("What to say on this slide, in full sentences.")          # speaker notes
deck.save("../slides/<name>.pptx")          # prints WARNING lines: fix them all
```

```
<python> SKILL_SCRIPTS/pptx_to_pdf.py <doc>/slides/<name>.pptx
```

- Any text with `$...$` (titles, bullets, labels, captions) is typeset by LaTeX
  as a whole line at that text's size (32 / 24 / 20 pt), so formulas look like the paper. Write normal LaTeX
  math; Chinese / Japanese text in the same line works.
- Use HALF figures with `image_text` / `images([a, b])`; FULL figures with
  `image`. Do not put a FULL-size figure into a half cell (it shrinks and the
  16 pt figure text becomes smaller) — re-make it at the right size instead.
- If you draw shapes / arrows on a slide directly with python-pptx, set
  `shape.line.width = Pt(1.5)` and use the slide text sizes above.
- Such shapes follow the design standard. They are plain rectangles, lines
  and ellipses in the house colours (`slides.rgb(figstyle.INK)`), white or
  without fill, with `shape.shadow.inherit = False`. A shape left as
  python-pptx makes it is blue with a shadow. `deck.save()` prints a
  `WARNING` for rounded, tinted, theme-coloured or shadowed shapes, for
  colours outside the palette and for pictographs in the text. Fix them all.
- Videos play in the .pptx; in the PDF they appear as their poster still.
- `pptx_to_pdf.py` uses PowerPoint on Windows and LibreOffice otherwise, both in
  the background (no window). After every change to the deck, re-run
  `make_slides.py` and `pptx_to_pdf.py` so the PDF opened in VS Code is
  current. If the PDF is open in another program that locks it, ask the user
  to close it.
- Check the result: render the PDF pages to PNG with PyMuPDF
  (`fitz.open(pdf)[i].get_pixmap(dpi=60).save(...)`) and look at them; fix
  overlaps, overflowing text or small pictures.
- Short dangling lines: `deck.save()` prints a `WARNING` for every LaTeX row
  (text with `$...$`) whose last line is less than half full, and
  `<python> SKILL_SCRIPTS/check_lines.py <doc>/slides/<name>.pdf` lists the
  plain-text ones. Reword each listed bullet / caption, rebuild, and repeat
  until both are clean. A one-line bullet is never a problem.

## 6. Paper (LaTeX)

- `new_doc.py --tex` writes a **two-column** `tex/main.tex` with
  `\graphicspath{{../imgs/}}` and two figure macros. Paper figures are the
  **same files** as the slide figures — never make separate paper versions:

  | Slide figure | In the paper | Macro |
  |---|---|---|
  | HALF-slide figure | one column (`figure`, `width=\columnwidth`) | `\halffig{bunny_half.png}{Caption.}{fig:bunny}` |
  | FULL-slide figure | across both columns (`figure*`, `width=\textwidth`) | `\fullfig{scene_full.png}{Caption.}{fig:scene}` |

  Never put a HALF figure across two columns or squeeze a FULL figure into one
  column; if a figure needs the other placement, re-make it at the other size.
  (Scaled to the column / text width, the 16 pt figure text prints at about
  8.5 pt, a little smaller than the 10 pt body text, as figure text should be.)
- If the user's venue template is single-column, use `width=\linewidth` for both
  and keep HALF figures at about half the text width (`width=0.5\linewidth`).
- Write the paper source in `tex/`. Split a long paper into `sections/*.tex`
  with `\input`. The bibliography goes in `tex/refs.bib`.
- Cited papers: the PDF of every cited paper goes into `<doc>/citations/`,
  named `<bibkey>.pdf`. Cite only real papers, and give each bib entry its
  `doi` (and `eprint` for arXiv papers) when known. Then run
  `<python> SKILL_SCRIPTS/fetch_refs.py <doc>/tex/refs.bib --cited`.
  It downloads open-access copies only (arXiv, and the open-access locations
  OpenAlex lists), checks each file is a PDF, and writes
  `citations/index.md`. Downloading files needs the user's OK. Before the
  first run, run it with `--check` and show the user which PDFs would be
  downloaded and from where, then ask once. Never use shadow libraries or
  any other unauthorized source. For a paper with no open-access copy, give
  the user its DOI link and ask them to download it with their library
  access and save it as `citations/<bibkey>.pdf`. An entry reported as
  "not found" may be wrong or may not exist. Fix or remove it before
  finishing. The same applies to papers cited on slides.
- Compile: `latexmk -xelatex -interaction=nonstopmode main.tex` inside `tex/`.
  For Chinese text uncomment `\usepackage[UTF8]{ctex}` (needs xelatex).
- With the LaTeX Workshop extension the `.vscode/settings.json` makes VS Code
  rebuild and refresh the PDF tab on every save — tell the user to open
  `tex/main.tex` and use "View LaTeX PDF" once.
- Fix every compile error before finishing; read `main.log` when needed.
- Short dangling lines: after compiling run
  `<python> SKILL_SCRIPTS/check_lines.py <doc>/tex/main.pdf`. It lists every
  paragraph whose last line is less than a third full (page and text). Reword
  those paragraphs so the leftover words move up into the line above (the
  template already loads `microtype`, which helps), recompile, and repeat until
  it reports no short lines. It also lists an unbalanced title or author block
  (a lone author or word on the last line) and lines that run off the page.
  Fix those by placing `\\` by hand so the lines are about equal.
- Hard-to-read sentences: run
  `<python> SKILL_SCRIPTS/check_style.py <doc>/tex/main.tex`. It reads only
  the abstract and the body text, and lists every sentence with 3 or more commas, more than 30 words, a semicolon, or the
  "Label: explanation" colon. Rewrite each one as short, simple sentences and
  run it again until it reports none. An item list ("a, b and c") may stay
  when it really reads better.
- For the design standard, tables use the `booktabs` rules (`\toprule`, `\midrule`,
  `\bottomrule`) with no vertical lines, no `\hline` and no tinted cells. The
  text has no coloured words and no boxed or tinted paragraphs. Run
  `<python> SKILL_SCRIPTS/check_design.py <doc>` and clear its list. It checks
  the deck in `slides/` in the same run.

## 7. Finish

Before telling the user, run `<python> SKILL_SCRIPTS/check_design.py <doc>`
once more, and go through the check list at the end of `references/design.md`
with every figure open.

Tell the user what was produced (paths of the .pptx / .pdf / main.pdf and the
scripts), and that any figure can be regenerated by re-running its script in
`scripts/`.
