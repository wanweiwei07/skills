<div align="center">

# Claude Skills

[English](README.md) · **日本語** · [中文](README.zh.md)

</div>

研究室で使う [Claude Code](https://claude.com/claude-code) 用のスキル集です。スキルとは、
Claude に作業手順を教える説明書とスクリプトのフォルダです。インストールしておくと、
依頼内容に合うときに Claude が自動で使います。

| スキル | 内容 |
|---|---|
| [project-studio](project-studio/) | スライド（PowerPoint + PDF）と論文（LaTeX）を作成します。図と動画はロボットライブラリ [one](https://github.com/wanweiwei07/one) でレンダリングし、すべてを日付付きの 1 つのフォルダにまとめ、VS Code で結果を随時確認できます。 |

## 1. インストール

Claude Code は、**ホームフォルダ**（自分のユーザーアカウントのフォルダ）の中にある
`.claude/skills` フォルダから個人スキルを読み込みます：

| OS | ホームフォルダ | スキルフォルダ |
|---|---|---|
| Windows | `C:\Users\<ユーザー名>` | `C:\Users\<ユーザー名>\.claude\skills` |
| Linux（Ubuntu） | `/home/<ユーザー名>`（`~` と書く） | `/home/<ユーザー名>/.claude/skills` |
| macOS | `/Users/<ユーザー名>`（`~` と書く） | `/Users/<ユーザー名>/.claude/skills` |

`.claude` や `skills` フォルダはまだ無いかもしれませんが、問題ありません。下のコマンドで自動的に作られます。

### Windows

1. **PowerShell** を開く（スタートメニューで `PowerShell` と入力）。
2. 次を貼り付けて実行：

   ```powershell
   git clone https://github.com/wanweiwei07/skills "$env:USERPROFILE\.claude\skills"
   ```

   `$env:USERPROFILE` は Windows に最初からある変数で、常に自分のホームフォルダ
   （例：`C:\Users\taro`）を指します。`echo $env:USERPROFILE` で確認できます。
3. 確認：`dir "$env:USERPROFILE\.claude\skills\project-studio"` で `SKILL.md` が表示されれば OK。
   （エクスプローラーならアドレスバーに `%USERPROFILE%\.claude\skills` と入力。）

### Linux（Ubuntu）/ macOS

1. **端末（ターミナル）** を開く（Ubuntu：`Ctrl+Alt+T`）。
2. 次を貼り付けて実行：

   ```bash
   git clone https://github.com/wanweiwei07/skills ~/.claude/skills
   ```

   `~` はホームフォルダ（例：`/home/taro`）のことです。`echo ~` で確認できます。
3. 確認：`ls ~/.claude/skills/project-studio` で `SKILL.md` が表示されれば OK。
   `.claude` はドットで始まるため **隠しフォルダ** です。`ls -a ~` を使うか、
   Ubuntu のファイルマネージャーで `Ctrl+H` を押すと表示されます。

`git` がない場合：Windows は `winget install Git.Git`、Ubuntu は `sudo apt install git`。
または GitHub の **Code → Download ZIP** でダウンロード・解凍し、`project-studio` フォルダを
上の表のスキルフォルダにコピーします（フォルダがなければ作成）。

**すでに `skills` フォルダがあり**、自分のスキルが入っている場合は `git clone` が失敗します。
別の場所に clone して、`project-studio` フォルダだけをスキルフォルダにコピーしてください。

**更新**：

```powershell
git -C "$env:USERPROFILE\.claude\skills" pull      # Windows
```

```bash
git -C ~/.claude/skills pull                       # Linux / macOS
```

インストール・更新後は Claude Code を再起動してください。

`project-studio` は 2026 年 12 月まで `doc-maker` という名前でした。それ以前に作った文書の
スクリプトは古いフォルダを参照しています。`scripts/*.py` の `sys.path` の行にある `doc-maker` を
`project-studio` に書き換えるか、Claude に依頼してください。

## 2. 使い方

文書を作りたいフォルダでターミナルを開く（または VS Code でそのフォルダを開いて
Claude Code を起動する）だけで、あとは普通に依頼します。例：

- 「bunny の把持計画についてのスライドを作って。ロボットの動画も入れて」
- 「ロボットを正面と真上から描画して、1 枚のスライドに並べて」
- 「この実験の論文の下書きを書いて。図は one で作って」

Claude はカレントフォルダに `YYYYMMDD_<名前>/` を作ります（名前がなければ `YYYYMMDD_document`）：

```
20261122_grasp_planning/
├── scripts/   各図・動画を生成する one のプログラム（再実行で作り直せる）
├── imgs/      スクリーンショット（ウィンドウを出さずに描画し、対象が大きく写るよう自動フレーミング）
├── videos/    アニメーション（.mp4）と各動画のポスター画像
├── slides/    <名前>.pptx と書き出した <名前>.pdf
├── tex/       main.tex（論文ソース）、refs.bib、main.pdf
└── citations/ 引用した各論文の PDF（<bibkey>.pdf）と一覧 index.md
```

PDF は VS Code で開いたままにしておけます。スライドは変更のたびに書き出し直され、
LaTeX の PDF は `main.tex` を保存するたびに再ビルドされます。

### 共通スタイル

研究室のスライドがそろって見えるよう、すべての文書が同じルールに従います。

- 表紙タイトルは **44 pt**、各ページのタイトルは **32 pt**、本文は **24 pt**、補足（サブ項目・ラベル・キャプション）は **20 pt** です。
- スライドと図のフォントは **Arial** です。LaTeX で組む文字は Helvetica を使い、見た目は Arial と同じです。
- 図の中の文字は **16 pt** で、論文では約 8.5 pt になります。1 枚の図の中の文字はすべて同じ大きさ・同じ書体で、保存時に自動でそろえます。
- スライドは簡潔にします。長い文章ではなくキーワードと短いフレーズを使い、箇条書きは 1 行、1 枚につき 6 項目・約 40 語までです。詳しい説明はノートに書きます。
- 図のラベル・凡例・注記・キャプション・箇条書きは先頭を大文字にします。プログラムが保存時に画像へ書き込んだ文字は自動では直せないため、その部分を切り取り、同じ規則で書き直します。
- 矢印は塗りつぶしの黒い三角ではなく、2 本線の開いた矢じりを使います。
- 同じ文書の図では、同じ物体が同じ大きさに写ります。拡大図は ×2・×3・×4 の決まった倍率で、キャプションに倍率を書きます。
- 線はグラフの線・軸・矢印を含め、すべて **1.5 pt** です。
- 文章は「見出し：説明」の形や、文のあとにセミコロンで短い補足を続ける形ではなく、完全な文で書きます。文は句点で終え、次の文は主語から書き直します。スライドの箇条書きはコロンを使わない短いフレーズにします。
- 要旨と本文の文は短く簡単にし、1 文で 1 つのことだけを書きます。タイトル、著者リスト、参考文献はこのルールの対象外です。読点で節を次々につなげず、長すぎる文や複雑な文は `check_style.py` が一覧にします。
- タイトルや著者リストが複数行になるときは、各行をほぼ同じ長さにして自然な位置で改行します。最後の行に著者が 1 人だけ残ることはありません。
- 段落や箇条書きの最後の行に数文字だけが残らないようにします。Claude が言い回しを詰めて前の行に収め、`check_lines.py` が自動でチェックします。
- 図の中に大きな空白を作りません。内容を画面いっぱいに配置してスライド上の枠も埋め、これも自動でチェックします。
- 機械が作ったような見た目にしません。図・表・スライドは白地に墨色で、形は角のある四角形です。ロゴの色（赤・黄・緑と青1色）は、意味を持つ場所にだけ使います。淡い色で塗った箱、角丸、半透明の点、影、グラデーション、絵文字は使いません。
- 強調するのは1つの図につき1か所までです。曲線は色に加えて線種やマーカーでも区別するので、グレー印刷でも読めます。表は横罫線3本だけで、セルに色を付けず、重要な値を太字にします。
- 写真やレンダリング画像の上の部品名は、白い光彩を付けた墨色の文字で書き、引き出し矢印で部品を指します。ラベルの下に白い箱は置きません。白い箱は画像に貼り付けた当て布のように見えるからです。
- このデザイン基準は、図やスライドを保存するときに自動でチェックします。`check_design.py` は完成したスライドと LaTeX ソースをチェックします。基準の全文は [`project-studio/references/design.md`](project-studio/references/design.md) にあります。
- 引用した論文はすべて PDF を `citations/` フォルダに `<bibkey>.pdf` として保存します。Claude は確認を取ってから、オープンアクセス版（arXiv などの合法な公開元）をダウンロードします。有料の論文は DOI のリンクを示すので、大学のアクセス権でダウンロードしてこのフォルダに保存してください。
- 発表が 4 つの分野のどれかに当てはまるとき、表紙の右側に作業中の Workman を表示します。工業ではねじ締め、農業では剪定、生物・化学ではピペット操作、料理・家事では食材を切る姿です。どれを使うかは Claude が内容から判断します。理論やその他のテーマでは、同じ表紙をキャラクターなしで使います。
- 研究室のロゴは表紙以外の全スライドの右上に表示します。自分のロゴにするには、`project-studio/assets/logo.png` を背景透過 PNG に差し替えます。
- 数式はスライドでも **LaTeX** で組版します。PowerPoint の数式エディタは使いません。
- 図は 16:9 スライドの **半分** の大きさで作り、収まらないときは **1 ページ全体** の大きさで作ります。
- 動画は原則 **1280×720（720p、16:9）** です。合わない場合は Claude が確認します。

## 3. 必要な環境

最初に Claude がチェック（`project-studio/scripts/check_env.py`）を実行します。足りないものが
あればインストールコマンドを示し、**インストールする前に必ず確認します**。自分でインストールしても構いません：

| 用途 | Windows | Linux（Ubuntu） | macOS |
|---|---|---|---|
| Python ≥ 3.12 | python.org または `winget install Python.Python.3.12` | `sudo apt install python3.12 python3.12-venv` | `brew install python@3.12` |
| one | 下記参照 | 下記参照 | 下記参照 |
| VS Code | `winget install Microsoft.VisualStudioCode` | `sudo snap install code --classic` | `brew install --cask visual-studio-code` |
| Python パッケージ | `pip install python-pptx pillow imageio imageio-ffmpeg pymupdf matplotlib pywin32` | `pip install python-pptx pillow imageio imageio-ffmpeg pymupdf matplotlib` | Linux と同じ |
| スライド → PDF | **Microsoft PowerPoint**（各自でインストール）または LibreOffice：`winget install TheDocumentFoundation.LibreOffice` | **LibreOffice**：`sudo apt install libreoffice-impress` | LibreOffice：`brew install --cask libreoffice` |
| LaTeX（論文・スライドの数式） | MiKTeX `winget install MiKTeX.MiKTeX` または TeX Live | `sudo apt install texlive-xetex texlive-lang-cjk latexmk` | `brew install --cask mactex-no-gui` |
| VS Code 拡張機能 | `code --install-extension james-yu.latex-workshop` と `code --install-extension tomoki1207.pdf` | 同じ | 同じ |

補足：

- **Linux の Office**：LibreOffice を使ってください。WPS でも .pptx は開けますが、
  スクリプトから操作できないため、PDF を自動で書き出せません。
- **デスクトップのない Linux（SSH・サーバー）**：描画には OpenGL のディスプレイが必要です。
  `xvfb` をインストール（`sudo apt install xvfb`）すると、Claude が `xvfb-run` で図のスクリプトを実行します。
- PowerPoint は Claude がインストールできません。それ以外はあなたの許可があればインストールできます。

### one を手動でインストールする

```bash
git clone https://github.com/wanweiwei07/one.git
cd one
python -m venv venv                # 任意（推奨）
venv\Scripts\activate              # Windows（Linux/macOS：source venv/bin/activate）
pip install -e .
```

Claude と作業するときも同じ Python（または venv）を使い、`import one` が通るようにしてください。
確認：`python -c "import one; print(one.__file__)"`。

## 4. トラブルシューティング

| 問題 | 対処 |
|---|---|
| Claude がスキルを使わない | `SKILL.md` が `<スキルフォルダ>/project-studio/SKILL.md` にあるか（1 階層深くなっていないか）確認し、Claude Code を再起動。「project-studio スキルを使って」と頼んでも OK。 |
| `import one` が失敗する | one をインストールした venv を有効化するか、使う Python を Claude に伝える。 |
| PDF の書き出しに失敗する | PowerPoint / LibreOffice で開いているスライドを閉じて、もう一度依頼する。 |
| Linux で画像が黒い・空になる | GPU ドライバを更新するか、`xvfb-run` で実行する。 |

## 新しいスキルの追加（管理者向け）

`project-studio/` と同じ階層に新しいフォルダを作って `SKILL.md` を置き、3 つの README の
先頭の表に追加して commit・push します。学生は `git pull` で入手できます。
