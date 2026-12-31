<div align="center">

# Claude Skills

[English](README.md) · [日本語](README.ja.md) · **中文**

</div>

本仓库收集实验室使用的 [Claude Code](https://claude.com/claude-code) skill。skill 是一个
装有说明和脚本的文件夹，用来教 Claude 按固定流程工作。安装后，只要你的要求和它对得上，
Claude 就会自动使用。

| Skill | 功能 |
|---|---|
| [project-studio](project-studio/)（项目工作室） | 制作幻灯片（PowerPoint + PDF）和论文（LaTeX）。图片和视频用机器人库 [one](https://github.com/wanweiwei07/one) 渲染，所有东西放进一个带日期的文件夹，在 VS Code 里随时查看结果。 |

## 1. 安装

Claude Code 会从你的 **用户主文件夹**（属于你这个用户账号的文件夹）里的
`.claude/skills` 文件夹读取个人 skill：

| 系统 | 用户主文件夹 | skills 文件夹 |
|---|---|---|
| Windows | `C:\Users\<你的用户名>` | `C:\Users\<你的用户名>\.claude\skills` |
| Linux（Ubuntu） | `/home/<你的用户名>`（简写为 `~`） | `/home/<你的用户名>/.claude/skills` |
| macOS | `/Users/<你的用户名>`（简写为 `~`） | `/Users/<你的用户名>/.claude/skills` |

`.claude` 和 `skills` 文件夹可能还不存在，没关系，下面的命令会自动建好。

### Windows

1. 打开 **PowerShell**（开始菜单里输入 `PowerShell`）。
2. 粘贴并运行：

   ```powershell
   git clone https://github.com/wanweiwei07/skills "$env:USERPROFILE\.claude\skills"
   ```

   `$env:USERPROFILE` 是 Windows 自带的变量，每台电脑都有，永远指向你的用户主文件夹，
   例如 `C:\Users\taro`。运行 `echo $env:USERPROFILE` 可以看到你自己的。
3. 检查：运行 `dir "$env:USERPROFILE\.claude\skills\project-studio"`，能看到 `SKILL.md` 就装好了。
   （也可以在资源管理器的地址栏输入 `%USERPROFILE%\.claude\skills` 打开。）

### Linux（Ubuntu）/ macOS

1. 打开 **终端**（Ubuntu：`Ctrl+Alt+T`）。
2. 粘贴并运行：

   ```bash
   git clone https://github.com/wanweiwei07/skills ~/.claude/skills
   ```

   `~` 就是你的用户主文件夹，例如 `/home/taro`。运行 `echo ~` 可以看到你自己的。
3. 检查：运行 `ls ~/.claude/skills/project-studio`，能看到 `SKILL.md` 就装好了。
   `.claude` 以点开头，是 **隐藏文件夹**：用 `ls -a ~` 查看，或在 Ubuntu 文件管理器里按
   `Ctrl+H` 显示。

如果没有 `git`，Windows 上用 `winget install Git.Git` 安装，Ubuntu 上用 `sudo apt install git` 安装。
也可以在 GitHub 页面点 **Code → Download ZIP**，解压后把 `project-studio` 文件夹复制到上表的
skills 文件夹里（文件夹不存在就自己建）。

**已经有 `skills` 文件夹**、里面有你自己的 skill？那 `git clone` 会失败。请 clone 到别处，
再只把 `project-studio` 文件夹复制进你的 skills 文件夹。

**更新**：

```powershell
git -C "$env:USERPROFILE\.claude\skills" pull      # Windows
```

```bash
git -C ~/.claude/skills pull                       # Linux / macOS
```

安装或更新后请重启 Claude Code。

`project-studio`（项目工作室）在 2026 年 12 月之前叫 `doc-maker`。在那之前做的文档，脚本里还指向旧文件夹。
把这些文档 `scripts/*.py` 里 `sys.path` 那一行的 `doc-maker` 改成 `project-studio`，或者让 Claude 来改。

## 2. 使用

在想放文档的文件夹里打开终端（或者用 VS Code 打开这个文件夹，再启动 Claude Code），
直接提要求即可，例如：

- 「做一份关于 bunny 抓取规划的 PPT，加一段机器人的视频」
- 「从正面和顶部各渲染一张机器人的图，放在同一页幻灯片里」
- 「写一篇这个实验的论文初稿，图用 one 来做」

Claude 会在当前文件夹下建 `YYYYMMDD_<名字>/`（没给名字就是 `YYYYMMDD_document`）：

```
20261122_grasp_planning/
├── scripts/   生成每张图、每段视频的 one 程序（重新运行即可重新生成）
├── imgs/      截图（不弹窗口渲染，自动取景，让目标物体尽量大）
├── videos/    动画（.mp4）以及每段视频的封面图
├── slides/    <名字>.pptx 和导出的 <名字>.pdf
├── tex/       main.tex（论文源文件）、refs.bib 和 main.pdf
└── citations/ 每篇引用论文的 PDF（<bibkey>.pdf）和清单 index.md
```

PDF 可以一直在 VS Code 里开着：幻灯片每次修改后会重新导出，LaTeX 的 PDF 在每次保存
`main.tex` 时自动重新编译。

### 统一样式

所有文档都遵守同一套规则，实验室的幻灯片看起来风格一致。

- 封面大标题 **44 pt**，每页标题 **32 pt**，正文 **24 pt**，次要文字（子项、图下标注、图注）**20 pt**。
- 幻灯片和图里的字体用 **Arial**。由 LaTeX 排版的文字用 Helvetica，看起来和 Arial 一样。
- 图里的文字一律 **16 pt**，放进论文后约为 8.5 pt。同一张图里所有文字的大小和字体都统一，保存图时会自动统一。
- 幻灯片文字简明扼要。用关键词和短语，不写大段文字，每条一行，每页最多 6 条、约 40 个词。完整的说明放到备注里。
- 图里的标注、图例、指示文字、图注和每条要点，首字母一律大写。程序保存图片时写进画面的字无法自动修改，出图时把它裁掉，再按同样的规定重新写一遍。
- 箭头用两条线组成的开口箭头，不用实心黑三角箭头。
- 同一篇文档里，同一个物体在各张图里大小一致。需要看细节的放大图用固定的 ×2、×3 或 ×4 倍，并在图注里写明倍数。
- 曲线、坐标轴和箭头的线宽统一为 **1.5 pt**。
- 文字用完整的句子写，不用“短语：解释”的形式，也不用“一句话加分号，再紧跟一小句解释”的形式。一句话用句号结束，下一句重新从主语讲起。幻灯片上的要点是一个不带冒号的短语。
- 摘要和正文里的句子简短、简单，一句只讲一件事。标题、作者列表和参考文献不受这条限制。不用逗号把一个又一个分句串在一起，`check_style.py` 会列出太长或太复杂的句子。
- 标题或作者列表需要换行时，各行长度大致相等，并在自然的地方断开。最后一行不会只剩一个作者。
- 段落或条目的最后一行不能只剩几个字。Claude 会精简措辞，把这几个字收回到上一行，并用 `check_lines.py` 自动检查。
- 图里不留大片空白。内容尽量铺满画面，并占满它在幻灯片上的位置，这一点也会自动检查。
- 不能有“机器生成”的样子。图、表和幻灯片都是白底墨色，形状是直角矩形。logo 的颜色（红、黄、绿，再加一种蓝）只用在有含义的地方。不使用浅色底的框、圆角、半透明的点、阴影、渐变和表情符号。
- 每张图最多强调一处。曲线除了颜色还用线型或标记区分，所以灰度打印也能看清。表格只有三条横线，单元格不加底色，重要的数值用粗体。
- 照片和渲染图上的部件名称用带白色发光的黑字来写，并用引线箭头指向部件。标注下面不垫白色方块，那样看起来像在图上打了补丁。
- 保存图片和幻灯片时会自动检查这套设计标准，`check_design.py` 检查做好的幻灯片和 LaTeX 源文件。完整的标准在 [`project-studio/references/design.md`](project-studio/references/design.md)。
- 每篇引用的论文都把 PDF 存进 `citations/` 文件夹，文件名是 `<bibkey>.pdf`。Claude 会先征求你的同意，再下载开放获取的版本（arXiv 等合法来源）。需要付费的论文，Claude 会给出 DOI 链接，请你用学校的权限下载后放进这个文件夹。
- 报告属于四个领域之一时，封面右边会放正在干活的 Workman 小人。工业是打螺钉，农业是修剪枝叶，生物和化学是移液，做饭和家务是切菜。Claude 会根据报告内容自动选择。纯理论或其他主题的报告用同样的封面，但不放小人。
- 除封面外，每页右上角放实验室 logo。想换成自己的，就把 `project-studio/assets/logo.png` 换成透明背景的 PNG。
- 公式一律用 **LaTeX** 排版，幻灯片里也一样。不用 PowerPoint 自带的公式编辑器。
- 图按 16:9 幻灯片的 **半页** 尺寸做，半页放不下就按 **整页** 尺寸做。
- 视频默认 **1280×720（720p，16:9）**。不合适时 Claude 会先问你。

## 3. 环境要求

开始时 Claude 会先运行检查脚本（`project-studio/scripts/check_env.py`）。缺什么它会给出安装命令，
并且 **安装前一定先征求你的同意**。你也可以自己装：

| 用途 | Windows | Linux（Ubuntu） | macOS |
|---|---|---|---|
| Python ≥ 3.12 | python.org 或 `winget install Python.Python.3.12` | `sudo apt install python3.12 python3.12-venv` | `brew install python@3.12` |
| one | 见下文 | 见下文 | 见下文 |
| VS Code | `winget install Microsoft.VisualStudioCode` | `sudo snap install code --classic` | `brew install --cask visual-studio-code` |
| Python 包 | `pip install python-pptx pillow imageio imageio-ffmpeg pymupdf matplotlib pywin32` | `pip install python-pptx pillow imageio imageio-ffmpeg pymupdf matplotlib` | 同 Linux |
| 幻灯片 → PDF | **Microsoft PowerPoint**（需自行安装），或 LibreOffice：`winget install TheDocumentFoundation.LibreOffice` | **LibreOffice**：`sudo apt install libreoffice-impress` | LibreOffice：`brew install --cask libreoffice` |
| LaTeX（论文和幻灯片公式） | MiKTeX `winget install MiKTeX.MiKTeX` 或 TeX Live | `sudo apt install texlive-xetex texlive-lang-cjk latexmk` | `brew install --cask mactex-no-gui` |
| VS Code 扩展 | `code --install-extension james-yu.latex-workshop` 和 `code --install-extension tomoki1207.pdf` | 同左 | 同左 |

说明：

- **Linux 上的 Office**：请用 LibreOffice。WPS 虽然能打开 .pptx，但不能被脚本调用，
  没法自动导出 PDF。
- **没有桌面的 Linux（SSH、服务器）**：渲染需要 OpenGL 显示环境。装上 `xvfb`
  （`sudo apt install xvfb`）后，Claude 会用 `xvfb-run` 运行出图脚本。
- PowerPoint 只能你自己装，其他的东西经你同意后 Claude 都可以帮你装。

### 手动安装 one

```bash
git clone https://github.com/wanweiwei07/one.git
cd one
python -m venv venv                # 可选，推荐
venv\Scripts\activate              # Windows（Linux/macOS：source venv/bin/activate）
pip install -e .
```

和 Claude 一起工作时请使用同一个 Python（或 venv），保证 `import one` 能成功。
检查方法：`python -c "import one; print(one.__file__)"`。

## 4. 常见问题

| 问题 | 解决办法 |
|---|---|
| Claude 没有用这个 skill | 确认 `SKILL.md` 在 `<skills 文件夹>/project-studio/SKILL.md`（没有多套一层文件夹），然后重启 Claude Code。也可以直接说“用 project-studio skill”。 |
| `import one` 失败 | 激活装了 one 的 venv，或告诉 Claude 该用哪个 Python。 |
| 导出 PDF 失败 | 先关掉在 PowerPoint / LibreOffice 里打开的这份幻灯片，再让 Claude 重试。 |
| Linux 上图片是黑的或空白 | 更新显卡驱动，或用 `xvfb-run` 运行。 |

## 添加新的 skill（维护者）

在 `project-studio/` 旁边新建一个文件夹并放入 `SKILL.md`，在三份 README 开头的表格里加上它，
然后 commit、push。学生 `git pull` 就能拿到。
