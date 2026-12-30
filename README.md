[![Foreign Reading Notes · 英文外刊精读。页边的「转折」把 On paper 和 In practice 连起来。](docs/masthead.svg)](output/showcase/last-bus.png)

读英文文章时，单词都认识，却说不清作者在哪一句转了弯？**Foreign Reading Notes** 把英文原文排成可打印的 A4 双语讲义。Codex 逐段翻译、拆句，Typst 把批注连到原词，篇末再用「全文回看」串起论证。

[放大看讲义](output/showcase/last-bus.png) · [读英文原稿](input/demo-last-bus.md) · [用样例生成 PDF](#快速开始) · [用自己的文章](#换成自己的文章) · [查看 Codex Skill](.agents/skills/foreign-reading-notes/SKILL.md)

[![原创短文 The Last Bus 的 PDF 实排样张。第一段左栏解释 well served，右栏标出 On paper 的转折。每段下方有译文与段落作用，末尾有全文回看。](output/showcase/last-bus.png)](output/showcase/last-bus.png)

*《The Last Bus》是仓库自带的原创短文，共 4 段、10 条批注，覆盖 7 类知识点。图中省略了 PDF 下方的留白和页脚。* [查看逐段译文与批注](input/demo-last-bus.analysis.json)

## 末班车比护士下班早五分钟，为什么还说医院交通便利？

先读第一段，想想 **well served** 在这里怎么翻。再从样张左栏的紫色批注读到右栏的绿色批注。

> The last bus leaves the hospital at 9:55 p.m. The evening shift ends at ten. On paper, the hospital is well served. In practice, the nurses who keep it running have just missed the bus.

**译文**　末班车晚上九点五十五分从医院发车。晚班十点才结束。单看线路图，医院的公交很方便。可到了下班时，维持医院运转的护士们刚好错过了末班车。

这里的 *serve* 指公交线路途经某地。*On paper* 限定了「交通便利」这个判断。从线路图看，医院门口就有车站。读到 *In practice*，再对照开头的两个时刻，才发现下班的护士差了五分钟，根本赶不上。

## 一篇文章，读三遍

| 阅读时 | 讲义怎么帮你 | 试着带走什么 |
| :--- | :--- | :--- |
| **第一遍，读懂语境** | 对照逐段译文，辨认难词、熟词僻义和常见搭配。 | *miss the bus* 既能指错过公交，也能指错失良机。下文恰好谈到了工作机会。 |
| **第二遍，拆开句子** | 沿页边批注找到主干、从句和可以借用的表达。 | *What it cannot tell us* 作主语，*is* 后接表语从句 *who can catch it*。从 *where* 换到 *who*，视角也变了。 |
| **第三遍，读出立场** | 把段落作用、逻辑转折和结尾的思考题串起来。 | 错过五分钟，打车回家可能要花掉一小时的工资。若末班车推迟十分钟，另一端又有谁会错过换乘？ |

写作时还能把第三段的 **put A within reach of B** 拿出来用。比如 *A scholarship can put a university education within reach of a student from a low-income family.* 一笔奖学金，就可能让低收入家庭的孩子有机会读大学。

## 快速开始

**只想试排版**，可以直接用仓库里的[英文原稿](input/demo-last-bus.md)和[分析文件](input/demo-last-bus.analysis.json)，无需调用模型。**想精读新文章**，用 Codex 打开整个仓库，让 Skill 调用当前模型分析，无需另配 OpenAI API Key。

### 在 Windows 上准备环境

需要 **Python 3.12、Typst 和 Poppler**。本项目用 Typst 0.15.1 测试。请让 `pdftoppm` 和 `pdfinfo` 在终端里可用，并保留系统中的中文字体，如微软雅黑、宋体和楷体。首次编译需要联网下载 Typst 的 Deixis 包。

```powershell
git clone https://github.com/teng78/foreign-reading-notes.git
cd foreign-reading-notes
# 如果还没装 Typst，执行下一行后重新打开终端，回到仓库根目录
winget install --id Typst.Typst --exact
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
typst --version
pdftoppm -v
pdfinfo -v
```

### 复现样例

在仓库根目录打开 PowerShell。先生成一页样张，确认报告里的 `status` 为 `pass`。打开检查图，沿第一段的连线看 **well served** 是否指向左栏的「熟词僻义」。

```powershell
$py = ".\.venv\Scripts\python.exe"
$article = "input/demo-last-bus.md"
$analysis = "input/demo-last-bus.analysis.json"
$proof = "tmp/last-bus/sample"
$full = "output/last-bus/full"

& $py scripts/foreign_reading_notes.py --stage render `
  --input $article --analysis-json $analysis `
  --output-dir $proof --density dense --style colorful `
  --sample-pages 1 --output-name sample-one-page.pdf
& $py scripts/verify_pdf.py --pdf "$proof/sample-one-page.pdf" `
  --analysis "$proof/analysis.json" --output-dir "$proof/qa" --expected-pages 1
Invoke-Item "$proof/qa/pages/page-1.png"
```

在同一窗口接着生成成品。这篇短文的样张和成品都是一页，区别在第四段下方。成品多了「全文回看」，可以对照它检查自己有没有读出作者的立场。

```powershell
& $py scripts/foreign_reading_notes.py --stage render `
  --input $article --analysis-json $analysis `
  --output-dir $full --density dense --style colorful `
  --output-name full-reading-notes.pdf
& $py scripts/verify_pdf.py --pdf "$full/full-reading-notes.pdf" `
  --analysis "$full/analysis.json" --output-dir "$full/qa"
Invoke-Item "$full/full-reading-notes.pdf"
```

成品在 `output/last-bus/full/full-reading-notes.pdf`。同目录还有排版源文件、`render.sha256`、编译日志、`qa/verification-report.json` 和 `qa/pages/` 下的逐页检查图。要运行测试，执行 `& $py -m unittest discover -s tests -v`。

<details>
<summary>在 Codex 里用一句话复现同一份讲义</summary>

用 Codex 打开整个仓库，发送下面的提示。

```text
使用 $foreign-reading-notes，读取 input/demo-last-bus.md 和配套的
input/demo-last-bus.analysis.json，用 colorful 风格、dense 密度先检查一页样张，
再生成完整 PDF。请逐页检查批注和译文，把成品放到 output/last-bus/。
```

</details>

### 换成自己的文章

把 TXT、Markdown 或 DOCX 放进 `input/`。例如，保存为 `input/article.docx` 后发送下面的提示。

```text
用 $foreign-reading-notes 精读 input/article.docx，生成适合打印的双语 PDF。
我准备练习英文写作，请重点解释熟词僻义、让步转折和能仿写的句型。
逐段保留原文，最后给我一个能引发讨论的问题。用 clean 风格，批注密度 balanced。
```

- **课程稿也能读。** 识别独立的「英文原文」标记，提取英文标题、署名和正文，跳过前面的中文导读以及「内容拓展」「生词好句」等附录。普通 TXT 请用空行分段。
- **按用途换版式。** `colorful` 是彩色横线纸，`clean` 去掉底纹，`handwritten` 使用手写风格的边注字体。实际字形取决于本机字体。
- **按阅读目标选密度。** `light` 适合少量长注，`balanced` 适合日常精读，`dense` 适合短批注。密度指导模型选取批注，换版式可沿用同一份分析。
- **留下自己的署名。** 在仓库根目录创建 UTF-8 编码的 `signature.local.txt`，写一行文字。缺省页脚为 `Foreign Reading Notes`。请在分享 PDF 前检查署名。

## 从原文到成品

| 环节 | 你可以检查或修改的内容 |
| :--- | :--- |
| 提取 | `article.json` 保留提取后的段落顺序，便于核对标题和正文范围。 |
| 分析 | `analysis.json` 保存译文、批注、段落逻辑和全文总结。想改一句译文，改完这份文件即可重新排版。 |
| 定位 | 渲染前核对原文和段序。每条批注都记录从零开始的 Unicode 区间，并验证 `original[start:end] == quote`。同一句里两次出现的短语也可以分别标注。 |
| 排版 | `layout.json` 单独记录排版信息。Typst 按实际高度分页，Deixis 负责高亮、曲线与左右边注。先出一页样张，再排全文。 |
| 验收 | 检查 A4 尺寸、空白页、边界、页脚、原文顺序和中文提取情况，输出检查报告与逐页 PNG。连线是否拥挤、译文是否贴切，仍需逐页审读。 |

想看看一条批注怎样落在纸上？在[示例分析](input/demo-last-bus.analysis.json)里找 `p1-a2`。第一段的 `original[103:114]` 正好取出 `well served`，`side` 决定它排在左栏，`note` 就是连线末端的释义。只改释义时，保留原文和位置，重新排版即可。

<details>
<summary><strong>为新文章准备分析文件</strong></summary>

```powershell
.\.venv\Scripts\python.exe scripts/foreign_reading_notes.py --stage prepare `
  --input input/article.docx --output-dir output/article/prepared `
  --density balanced --style colorful
```

让 Codex 读取生成的 `article.json` 与 `analysis-request.md`，按[分析约定](.agents/skills/foreign-reading-notes/references/analysis-contract.md)和 [JSON Schema](references/analysis-schema.json) 生成 `output/article/analysis.json`。将上方复现命令中的原文、分析、样张和成品路径一起替换后，再依次排版和验收。

</details>

## 继续试读

喜欢长一点的议论文章，可以试试 [Why Slow Reading Still Matters](input/demo-slow-reading.md) 和[配套批注](input/demo-slow-reading.analysis.json)。想改造讲义外观，可以从[风格指南](references/style-guide.md)和[排版扩展](templates/extensions.typ)开始。

排版由 [Typst](https://github.com/typst/typst) 和 [Deixis](https://github.com/inspiros/typst-deixis) 驱动。模板通过 `@preview/deixis:0.1.1` 引入依赖。内容分析与版式数据分开保存，便于反复校订和重新出稿。
