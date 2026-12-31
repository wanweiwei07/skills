# Design standard

This is the long form of the design rows in `SKILL.md`. Read it before the
first figure, diagram, table or slide of a document. It adds to the house
style and changes none of it. The text sizes, the font, the 1.5 pt lines, the
open arrow heads, the cover and the logo stay as `SKILL.md` gives them.

## 1. The look

A document from the lab looks like an engineer's drawing. It is ink on white
paper, with square shapes and plain lines. The colours of the logo appear
only where they mean something. Renders and photos bring the colour, and what
is drawn over them stays quiet.

A generated document gives itself away by decoration that carries no meaning.
The table lists the habits to avoid. Each one has a house way that does the
same job.

| Machine-made habit | House way |
|---|---|
| Boxes tinted pale blue, peach or mint to mark the stages of a method | White boxes. A dashed grey frame with a name (`figstyle.group`) or a label beside the row marks the stage |
| Rounded boxes, pills and cards | Square corners (`figstyle.box`) |
| Blue, orange and green of the plotting library, or hex codes picked for one figure | The house colours by name (section 3) |
| A different colour for every series, bar or row, although the axis already names them | Ink for all of them. Colour only for what the text talks about |
| Translucent dots, bands and fills | Open markers, and a solid `figstyle.tint()` band |
| A tinted column for the proposed method, zebra rows | Three rules. Bold for the value that matters |
| Emoji, check-mark emoji, icons, stars, badges | Words. A render or a photo when a picture is needed |
| Shadows, gradients, glow, 3D bars | Flat fills |
| A label on a white patch over a photo or a render | Ink letters with a white glow (`figstyle.label`) |
| Words that a program stamped on a saved picture, such as a legend in lower-case letters, a status line or a time stamp | Cut the words away and write them again in the figure (section 7) |
| A headline or a takeaway banner inside the figure | The caption or the slide title |
| A legend in a rounded box | Names next to the curves, or a legend without a frame |
| Rainbow colour map | One ramp from light to dark |
| Pie or donut chart | Bars from zero, or a table |
| Grey or tinted plot background, heavy grid | White background, no grid or light hairlines |
| Mid-grey or pale text | Ink |
| Coloured words and boxed "key insight" paragraphs in the paper | Plain text, with `\emph` or `\textbf` for one phrase |

## 2. Rules in order of weight

When two rules pull in different directions, the earlier one wins.

1. **Legible.** Text has a contrast of at least 4.5 against its background.
   Lines and markers have at least 3. Nothing is told apart by colour alone.
   Curves also differ in line style or marker, or they carry their name next
   to them. Red and green are never the only difference between two things.
   The figure must still read when it is printed in grey.
2. **Meaningful.** A colour appears only when it carries a meaning, and the
   caption, the legend or a label states that meaning. Colour never decorates
   and never groups. Position, a frame, a rule or a label do that.
3. **Consistent.** The same thing has the same colour, marker and line style
   in every figure and on every slide of a document. Colours come from the
   house palette by name. The boxes of one diagram have one size, and the
   gaps between them are equal.
4. **One emphasis.** At most one thing per figure or slide is emphasised. It
   is the result or the new step that the text is about. When everything is
   highlighted, nothing is.
5. **Ordered.** Shapes sit on a grid. Links run horizontally and vertically
   and do not cross. A diagram reads from left to right and from top to bottom.
6. **The right form.** The form of a figure follows the question it answers
   (section 9). A render or photo of the real thing is better than boxes that
   repeat the text.
7. **Flat.** There is no transparency, gradient, shadow, glow or 3D effect,
   and there are no pictographs. The one glow is the white glow of a label
   over a picture (section 7).

## 3. Colours

| Name in `figstyle` | Value | Draws | Stands for |
|---|---|---|---|
| `INK` | `#202020` | Text, axes, outlines, lines, markers | Everything by default, and the first data series |
| `GREY` | `#707070` | Lines, markers | What stands back, such as a baseline, a reference line or earlier work |
| `RED` | `#DC0000` | Lines, markers, a word next to them | The emphasis, which is the result or the proposed method |
| `BLUE` | `#0070C0` | Lines, markers, a word next to them | A second thing that must be told apart from the red one |
| `YELLOW` | `#FFC000` | Fills with an ink outline | The highlight, which is the one box or region to look at |
| `GREEN` | `#00B050` | Fills, the y axis of a coordinate frame | What is green in reality or by convention |
| `LIGHT` | `#D9D9D9` | Fills, the row lines of a table | Parts that are given, inactive or outside the method |
| `WHITE` | `#FFFFFF` | Fills | The fill of every box by default |

Red, yellow and green are the colours of the lab logo, and the blue is the
standard blue of the same family. Data series take ink, red, blue and grey in
this order.

- Scripts write `figstyle.RED`. They never write `"#DC0000"`, `"tab:red"`,
  `"C1"` or a hex code of their own.
- A figure uses ink and grey, and at most two colours. A third colour is for
  a third category of the same kind. All four colours in one figure show that
  colour is being used as decoration.
- Yellow and light grey are too faint for text and thin lines on white. Their
  contrast is 1.6 and 1.4. Green reaches 2.9, which is enough for the y axis
  of a frame and for nothing thinner. On a dark photo yellow is the right
  colour for an arrow or an outline.
- Red, blue and grey print as the same grey. Curves in these colours need
  different line styles or markers, and `figstyle.series(k)` and
  `figstyle.points(k)` give both. Ink and red alone stay apart in grey print.
- A light tint has two uses. `figstyle.tint(color)` is a solid band around a
  curve or a span of the axis, in place of transparency.
  `figstyle.shades(color, n)` gives the steps of something that has an order,
  such as time steps, levels or joints 1 to n. A tint is never the background
  of a box, a row or a column.
- Data shown as an image uses one ramp from light to dark. This is
  `figstyle.SEQ`, or `viridis` or `cividis` when ink labels sit on it. Data
  with a meaningful zero uses `figstyle.DIV`. Rainbow maps such as `jet`,
  `hsv` and `turbo` are not used.
- The real colour of a thing may be used when the figure is about that thing,
  for example a part or a liquid. Pass it to `figstyle.allow()` and say in the
  caption what it is.
- Renders, photos, the cover and the logo keep their own colours.

## 4. Plots

```python
fig, ax = figstyle.figure("half")
ax.plot(t, q_des, label="Desired", **figstyle.series(0))        # ink, solid
ax.plot(t, q, label="Measured", **figstyle.series(1))           # red, dashed
ax.fill_between(t, lo, hi, color=figstyle.tint(figstyle.RED))   # solid band, no alpha
ax.plot(x, y, **figstyle.points(0, open=True))                  # hollow points show overlap
ax.legend()                                                     # no frame
```

- The background is white and the frame is the plain box that `figstyle`
  draws. There is no headline inside the plot. A panel label such as
  "(a) Before" is fine.
- With two curves, ink and red are enough. With more, every curve gets its
  own line style from `figstyle.series(k)`, or its name next to it.
- Groups that the axis already names are all ink. Trials of three conditions
  side by side need no three colours. The median line may be red.
- Overlapping points are hollow. They are never translucent.
- Bars start at zero. They are solid ink or grey, and the bar the text is
  about is red. A yellow or green bar gets an ink outline.
- A spread is shown by error bars in the colour of the series, or by a tint
  band behind the curve.
- The legend has no frame and sits in an empty corner. Names at the ends of
  the curves are better when there is room.
- There is no grid by default. `ax.grid(True)` draws light lines when values
  must be read off the plot.
- Two quantities with different units go into two panels above each other
  with a shared time axis. They do not share a plot with two y axes.

## 5. Diagrams

```python
fig, ax = figstyle.canvas("full")                                        # blank area, in inches
cell = figstyle.cells("full", ncols=3, nrows=2, gap=0.9)                 # equal boxes that fill the picture
a = figstyle.box(ax, *cell(0, 0), "Camera image", fill=figstyle.LIGHT)   # given
b = figstyle.box(ax, *cell(1, 0), "Object pose")
c = figstyle.box(ax, *cell(2, 0), "Reachable?", kind="decision")
d = figstyle.box(ax, *cell(2, 1), "Grasp planning", emphasis=True)       # the one new step
e = figstyle.box(ax, *cell(1, 1), "Motion planning")
f = figstyle.box(ax, *cell(0, 1), "Next object", dashed=True)            # optional
for start, end in ((a, b), (b, c), (d, e), (e, f)):
    figstyle.link(ax, start, end)
figstyle.link(ax, c, d, label="Yes")
figstyle.link(ax, f, a, dashed=True)                                     # back to the start
figstyle.save(fig, "../imgs/flow_full.png")
```

- A box is white with a 1.5 pt ink outline and square corners. Its text is
  centred and has two lines at most. `figstyle.save()` warns when the text
  does not fit.
- All boxes of a diagram have one size. `figstyle.cells()` places them on a
  grid that fills the picture, with equal gaps that leave room for one arrow.
- One box may be yellow (`emphasis=True`). It is the step that is new. A
  given input or a part outside the method is light grey
  (`fill=figstyle.LIGHT`). An optional part has a dashed outline. A decision
  is a diamond.
- Boxes that belong together get a dashed grey frame with a name,
  `figstyle.group(ax, [b, c], "Perception")`. Leave room for it with
  `cells(margin=...)`. Boxes are never grouped by a tint.
- Links run horizontally and vertically. `link(ax, a, b)` goes straight or
  with one bend. A longer way is given by its corner points, as in
  `link(ax, c, (c.cx, 3.0), (a.cx, 3.0), a)`. Links do not cross, and a
  feedback path is dashed. A label sits beside the line, or on the line with
  `side=0` when the gap is narrow.
- A method with three steps in a row needs no diagram. Say it in a sentence.
  Draw a diagram when there is a branch, a loop or more than four steps.
- A physical process is shown with renders or photos in panels
  (`deck.images`), not with boxes of text.

## 6. Tables

```python
fig, ax = figstyle.table([["", "Baseline", "Ours"],
                          ["Success rate [%]", "81.0", "94.5"],
                          ["Time per grasp [s]", "12.4", "9.8"]], layout="half", bold=[2])
figstyle.save(fig, "../imgs/results_half.png")
```

- A table has three horizontal rules, which stand above the header, under the
  header and below the last row. It has no vertical lines.
- No cell, row or column is tinted. The value that matters is bold, and so is
  the column of the proposed method. At most one value per row or column is bold.
- Columns of numbers are set flush right with the same number of decimals.
  The unit stands in the header. Columns of text are set flush left. The
  header is not bold.
- On slides the table is a figure made by `figstyle.table()`. In the paper it
  is a LaTeX table with `\toprule`, `\midrule` and `\bottomrule`, without
  `\hline` and without `|` in the column list.
- A slide table has about eight rows and five columns at most. A larger one
  is split, or it stays in the paper.
- Two to four numbers need no table and no chart. Say them in the text.

## 7. Labels on renders and photos

```python
ax.imshow(img); ax.axis("off")
figstyle.label(ax, "Gripper", xy=(820, 410), xytext=(1100, 200))   # the name, with a leader arrow to the part
figstyle.label(ax, "Before", (60, 50))                             # the words alone
```

- Labels stand in the white margin where there is one, and a leader arrow
  (`figstyle.ARROW`) points at the part.
- Text over a picture is ink with a white glow. `figstyle.label()` writes it
  and draws the leader arrow. Other text over a picture gets the glow with
  `path_effects=figstyle.glow()`.
- The glow is solid white for 2 pt around the letters and fades out at 6 pt.
  The words read on a dark and on a light picture, and they hide almost
  nothing of it.
- Text over a picture never sits on a white or tinted box. A box hides the
  picture and looks like a patch stuck on it. `figstyle.save()` warns when it
  finds one.
- The glow belongs to text over a picture. Lines, shapes and text on white
  have none.
- On a dark photo the arrows and outlines are yellow or white. On a light one
  they are ink or red. One picture uses one of these colours.
  `figstyle.label()` chooses yellow or red from the picture, and `color=`
  sets another one.
- A region is marked with an outline of 1.5 pt, not with a translucent
  overlay. A mask over a photo, such as a segmentation result, is the one
  place where transparency is right.
- A picture that a program saved can carry words of its own, such as a legend
  in a corner, a status line or a time stamp. These words are pixels, so
  `figstyle.save()` cannot give them a capital first letter, the house
  typeface or the glow, and they stay in one language. Cut the part with the
  words away, or take the picture without them, and write the words again
  with `figstyle.label()`. A mark that a word explains can be drawn into the
  picture the way the program draws it. When the program is yours, change it
  as well, so that the words in its next pictures start with a capital
  letter. Numbers that mark things in the picture can stay.

## 8. Slides and paper

- A slide is white with ink text. `Deck` already makes it so. Slides carry no
  colour bands, panels, cards, rows of icons, tags or ornaments.
- The emphasis of a slide is its figure. Words are not coloured.
- Shapes drawn by hand with python-pptx are rectangles, lines and ellipses in
  the house colours (`slides.rgb(figstyle.RED)`), 1.5 pt wide, with
  `shape.shadow.inherit = False`. A shape that is left as python-pptx makes it
  is blue with a shadow.
- The paper has no coloured words, no boxed or tinted paragraphs and no
  tinted table cells. Emphasis is `\emph`, or `\textbf` for one phrase.

## 9. Which form for which question

| The figure answers | Use | Not |
|---|---|---|
| How does a quantity change over time or over steps? | A line plot, with markers only when the samples are few | Bars for many points |
| How do a few conditions compare? | Bars from zero, horizontal when the names are long | Pie, 3D bars, an axis that does not start at zero |
| How do repeated trials spread? | Every trial as a hollow point, with a line at the median. A box plot above about fifty trials | A bar of the mean alone |
| How many of n trials succeeded? | A table, or the counts in the text | A chart of three numbers |
| What share of a whole is each part? | One stacked bar, or a table | A pie with more than five slices, a donut |
| How are two quantities related? | A scatter plot | Two y axes |
| How do two quantities with different units change together? | Two panels above each other with a shared time axis | Two y axes |
| What is the value over a plane or an image? | An image with one ramp from light to dark and a colour bar | A rainbow map |
| What does the thing look like, and where are its parts? | A render or photo with ink labels | A box diagram about it |
| How does the method proceed? | A box diagram when there is a branch, a loop or more than four steps. Otherwise a sentence, or panels of renders | Boxes that repeat the bullet list |
| How do signals and data flow through the system? | A block diagram with square boxes | Icons and clip art |

## 10. Check before delivery

`figstyle.save()`, `deck.save()` and `check_design.py <doc>` find what a
program can find. They cannot judge whether a colour means something, so look
at every picture once more with this list.

1. Every colour in a figure has a meaning that the caption or a label states,
   and it has the same meaning in the other figures.
2. Each figure and each slide emphasises one thing at most.
3. No box, row, column or background is tinted. Boxes are white and square.
4. Nothing is translucent, except a mask over a photo.
5. Curves that share a plot differ in line style or marker, or they carry
   their names.
6. Each figure still reads in grey. Look at `Image.open(path).convert("L")`
   when in doubt.
7. There are no pictographs, shadows, gradients or headlines inside figures.
8. Text over a picture is ink with a white glow, no label sits on a box, and
   no words that a program stamped on the picture are left in it.
9. Tables have three rules, and bold marks the value that matters.
10. The three checks print no warning.
11. The renders and photos are the most colourful things in the document.

## 11. Where the rules come from

The order of the rules and several of the rules follow the rule categories of
the [ui-ux-pro-max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)
skill for interface design, which has an MIT licence. These are legibility
before style, never colour alone, a small palette with named roles, the chart
chosen by the kind of data, no pictographs in place of icons, and a check
before delivery. The contrast values 4.5 and 3 are those of WCAG 2.2. The
colours are those of the lab logo. The forms are those of the lab's own
slides, which use square white boxes, ink lines and red for the emphasis.
