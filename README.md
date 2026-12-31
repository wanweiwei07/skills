<div align="center">

# Claude Skills

**English** · [日本語](README.ja.md) · [中文](README.zh.md)

</div>

Skills for [Claude Code](https://claude.com/claude-code) used in our lab. A skill
is a folder of instructions and scripts that teaches Claude a workflow. Once
it is installed, Claude uses it automatically when your request matches.

| Skill | What it does |
|---|---|
| [project-studio](project-studio/) | Makes slides (PowerPoint + PDF) and papers (LaTeX). Figures and videos are rendered with the [one](https://github.com/wanweiwei07/one) robotics library, everything goes into one dated folder, and you watch the results update in VS Code. |

## 1. Install

Claude Code reads personal skills from a folder named `.claude/skills` inside
your **home folder** (the folder that belongs to your user account):

| OS | Home folder | Skills folder |
|---|---|---|
| Windows | `C:\Users\<your user name>` | `C:\Users\<your user name>\.claude\skills` |
| Linux (Ubuntu) | `/home/<your user name>` (written `~`) | `/home/<your user name>/.claude/skills` |
| macOS | `/Users/<your user name>` (written `~`) | `/Users/<your user name>/.claude/skills` |

The `.claude` and `skills` folders may not exist yet — that is fine, the
command below creates them.

### Windows

1. Open **PowerShell** (Start menu → type `PowerShell`).
2. Paste and run:

   ```powershell
   git clone https://github.com/wanweiwei07/skills "$env:USERPROFILE\.claude\skills"
   ```

   `$env:USERPROFILE` is a built-in Windows variable that always points to
   your home folder, e.g. `C:\Users\taro`. Run `echo $env:USERPROFILE` to see
   yours.
3. Check: `dir "$env:USERPROFILE\.claude\skills\project-studio"` should list `SKILL.md`.
   (In Explorer, type `%USERPROFILE%\.claude\skills` in the address bar.)

### Linux (Ubuntu) / macOS

1. Open a **Terminal** (Ubuntu: `Ctrl+Alt+T`).
2. Paste and run:

   ```bash
   git clone https://github.com/wanweiwei07/skills ~/.claude/skills
   ```

   `~` means your home folder, e.g. `/home/taro`. Run `echo ~` to see yours.
3. Check: `ls ~/.claude/skills/project-studio` should list `SKILL.md`.
   `.claude` starts with a dot, so it is **hidden**: use `ls -a ~`, or press
   `Ctrl+H` in the Ubuntu file manager to see it.

If you have no `git`, install it with `winget install Git.Git` on Windows or `sudo apt install git` on Ubuntu.
Or click **Code → Download ZIP** on GitHub, unzip, and copy the `project-studio`
folder into the skills folder from the table above (create the folders if needed).

**Already have a `skills` folder** with your own skills? Then `git clone` will
refuse. Clone somewhere else and copy the `project-studio` folder into your skills folder.

**Update** later:

```powershell
git -C "$env:USERPROFILE\.claude\skills" pull      # Windows
```

```bash
git -C ~/.claude/skills pull                       # Linux / macOS
```

Restart Claude Code after installing or updating.

The skill `project-studio` was named `doc-maker` until December 2026. A
document made before that has scripts that still point to the old folder. In
the `sys.path` line of its `scripts/*.py`, replace `doc-maker` by
`project-studio`, or ask Claude to do it.

## 2. Use

Open a terminal in the folder where the document should be created (or open
that folder in VS Code and start Claude Code there) and just ask, e.g.

- "Make slides about antipodal grasp planning on the bunny, with a video of the robot."
- "Render the robot from the front and from the top and put both in a slide."
- "Write a paper draft about this experiment, with figures made with one."

Claude creates `YYYYMMDD_<name>/` in the current folder (`YYYYMMDD_document`
if you give no name):

```
20261122_grasp_planning/
├── scripts/   one programs that produce each figure / video (re-run to regenerate)
├── imgs/      screenshots (rendered off screen, auto-framed so the subject is big)
├── videos/    animations (.mp4) + a poster image for each
├── slides/    <name>.pptx and the exported <name>.pdf
├── tex/       main.tex (paper source), refs.bib and main.pdf
└── citations/ the PDF of every cited paper (<bibkey>.pdf) and index.md
```

Keep the PDFs open in VS Code: slides are re-exported after each change, and
the LaTeX PDF is rebuilt every time you save `main.tex`.

### House style

Every document follows the same rules, so all slides from the lab look alike.

- The cover title is **44 pt**, slide titles are **32 pt**, body text is **24 pt**, and secondary text (sub-bullets, labels, captions) is **20 pt**.
- The font is **Arial** on slides and in figures. Text typeset by LaTeX uses Helvetica, which looks the same.
- Text inside figures is **16 pt**, which prints at about 8.5 pt in the paper. All text in one figure has the same size and typeface, and this is enforced when the figure is saved.
- Slides are concise. They use keywords and short phrases instead of paragraphs, with one-line bullets, at most 6 bullets and about 40 words per slide. Full sentences go into the speaker notes.
- Every label, legend entry, annotation, caption and bullet starts with a capital letter. Words that a program stamped on a saved picture are cut away and written again by the same rule.
- Arrows use an open head made of two lines, never a filled black triangle.
- The same object has the same size in every figure of a document. Close-ups use a fixed ×2, ×3 or ×4 zoom, and the caption states it.
- All lines are **1.5 pt** wide, including plot curves, axes and arrows.
- Text is written in full sentences, not in the "Label: explanation" form and not as a sentence followed by a semicolon and a short add-on clause. A sentence ends with a period, and the next one starts again with a subject ("It ...", "The robot ..."). On slides a bullet is one short phrase without a colon.
- In the abstract and the body text, sentences are short and simple, with one idea each. Claude does not chain clause after clause with commas, and `check_style.py` lists the sentences that are too long or complex.
- A title or author list that needs two or more lines is broken into lines of about equal length, at a natural place. One author is never left alone on the last line.
- A paragraph or bullet never ends with a line holding only a word or two. Claude rewords it so the words move up into the line above, and `check_lines.py` checks this automatically.
- Figures have no large empty space. The content reaches close to the edges and fills its place on the slide, and this is checked automatically.
- Nothing may look machine-made. Figures, tables and slides are ink on white with square shapes. The colours of the logo (red, yellow and green, plus one blue) appear only where they mean something. There are no pastel boxes, rounded corners, translucent dots, shadows, gradients or emoji.
- At most one thing per figure is emphasised. Curves also differ in line style or marker, so a figure still reads when it is printed in grey. Tables have three rules and no tinted cells, and bold marks the value that matters.
- The name of a part on a photo or a render is written in ink letters with a white glow, and a leader arrow points at the part. A label never sits on a white box, which would look like a patch stuck on the picture.
- This design standard is checked when a figure or a deck is saved, and `check_design.py` checks the finished deck and the LaTeX source. The full standard is in [`project-studio/references/design.md`](project-studio/references/design.md).
- The PDF of every cited paper is saved in `citations/` as `<bibkey>.pdf`. Claude downloads the open-access copies (arXiv and other legal open-access sources) after asking you. For a paywalled paper it gives you the DOI link, and you save the PDF there yourself with your library access.
- The cover shows the lab's Workman at work when the talk fits one of four fields. He drills for industry, prunes a plant for agriculture, pipettes for biology and chemistry, and cuts food for cooking and housework. Claude chooses the figure from the content of the talk. Theory talks and other subjects get the same cover without a figure.
- The lab logo sits in the top-right corner of every slide except the cover. To use your own, replace `project-studio/assets/logo.png` with a transparent PNG.
- Formulas are typeset by **LaTeX**, also on slides. PowerPoint's equation editor is never used.
- Figures are made at the size of **half** a 16:9 slide, or of a **full** slide when half is too small.
- Videos are **1280×720 (720p, 16:9)** by default. Claude asks you if that does not fit.

## 3. Requirements

At the start Claude runs a check (`project-studio/scripts/check_env.py`). For anything
missing it shows the install command and **asks you before installing**. You
can also install things yourself:

| Needed for | Windows | Linux (Ubuntu) | macOS |
|---|---|---|---|
| Python ≥ 3.12 | python.org or `winget install Python.Python.3.12` | `sudo apt install python3.12 python3.12-venv` | `brew install python@3.12` |
| one | see below | see below | see below |
| VS Code | `winget install Microsoft.VisualStudioCode` | `sudo snap install code --classic` | `brew install --cask visual-studio-code` |
| Python packages | `pip install python-pptx pillow imageio imageio-ffmpeg pymupdf matplotlib pywin32` | `pip install python-pptx pillow imageio imageio-ffmpeg pymupdf matplotlib` | same as Linux |
| Slides → PDF | **Microsoft PowerPoint** (install it yourself), or LibreOffice: `winget install TheDocumentFoundation.LibreOffice` | **LibreOffice**: `sudo apt install libreoffice-impress` | LibreOffice: `brew install --cask libreoffice` |
| LaTeX (paper + formulas on slides) | MiKTeX `winget install MiKTeX.MiKTeX` or TeX Live | `sudo apt install texlive-xetex texlive-lang-cjk latexmk` | `brew install --cask mactex-no-gui` |
| VS Code extensions | `code --install-extension james-yu.latex-workshop` and `code --install-extension tomoki1207.pdf` | same | same |

Notes:

- **Office on Linux:** use LibreOffice. WPS can open the .pptx but cannot be
  driven from scripts, so it cannot export the PDF automatically.
- **Linux without a desktop (SSH / server):** rendering needs an OpenGL display.
  Install `xvfb` with `sudo apt install xvfb`, and Claude then runs the figure
  scripts with `xvfb-run`.
- Claude cannot install PowerPoint. It can install everything else, with your OK.

### Installing one manually

```bash
git clone https://github.com/wanweiwei07/one.git
cd one
python -m venv venv                # optional but recommended
venv\Scripts\activate              # Windows   (Linux/macOS: source venv/bin/activate)
pip install -e .
```

Use the same Python (or venv) when you work with Claude, so that `import one`
works. Check with `python -c "import one; print(one.__file__)"`.

## 4. Troubleshooting

| Problem | Fix |
|---|---|
| Claude does not use the skill | Check that `SKILL.md` is at `<skills folder>/project-studio/SKILL.md` (not nested one level deeper), then restart Claude Code. You can also say "use the project-studio skill". |
| `import one` fails | Activate the venv where one is installed, or tell Claude which Python to use. |
| PDF export fails | Close the deck if it is open in PowerPoint / LibreOffice and ask again. |
| Black or empty images on Linux | Update the GPU driver, or run under `xvfb-run`. |

## Adding a new skill (maintainers)

Create a new folder next to `project-studio/` with its own `SKILL.md`, add it to the
table at the top of all three READMEs, commit and push. Students get it with
`git pull`.
