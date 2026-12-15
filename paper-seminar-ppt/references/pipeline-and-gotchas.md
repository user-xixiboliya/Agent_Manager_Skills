# 流水线与易踩的坑

## 命令

在工作区根目录执行，`<project>` 是相对根目录的项目路径。

```bash
python3 "${SKILL_DIR}/scripts/svg_quality_checker.py" <project> --canonical-authoring --stage final --json
python3 "${SKILL_DIR}/scripts/total_md_split.py" <project>
python3 "${SKILL_DIR}/scripts/finalize_svg.py" <project>
PYTHONPATH=<isolated-runtime> python3 "${SKILL_DIR}/scripts/svg_to_pptx.py" <project> --native-charts-and-tables
```

图片有变动后，在项目目录内运行 `analyze_images.py images` 重新生成 `analysis/image_analysis.csv`。

门禁会写 `validation/svg_quality_report.json`，控制台摘要不够时读它。工作区根目录多出一个 `projects/svg_quality_report.json` 属于正常现象。

## 会被门禁打回的几条规则

- **图片登记。** SVG 引用到的每个文件都要在 `design_spec.md` §VIII 里有一行，写明 Acquire Via、Status、Crop Policy。`no-crop` 的图片至少要有一处 `align != none`、`mode == meet` 且没有 clip 的摆放。
- **文字溢出。** 门禁用 `text_measure.measure_text` 量行宽，这是带余量的 DrawingML 估算器，按字数目测会低估 10–20%。用 `scripts/wrap_svg_text.py` 折行，保证每行宽度不超过 `容器右边界 - 文字 x`。
- **相邻 text 兄弟节点。** 同一个顶层 `<g>` 里连续的 `<text>`，若 x 相同、样式相同、基线间距在 0.9–2.05 倍字号之间、合计 12 个字符以上，会报警告。合并成一个 `<text>`，用 `<tspan x="…" dy="…">` 分行。
- **字号。** 本 skill 不规定字体和字号，由 ppt-master 自行选择；项目内部若已声明 typography，门禁仍按它做一致性比对。
- **边界。** 每个组都要有 `data-pptx-bounds` 并能包住内容，溢出阈值是 5%。

## 原生图表标记

`<g data-pptx-replace-with="table">` 或图表标记上带着 `data-pptx-fallback-sha256`，覆盖的是它可见的 SVG 子树。改了可见的 fallback，基线就过期：门禁报硬错误，`--native-charts-and-tables` 拒绝导出。

改这类页面的顺序：

1. 改可见的 fallback 文字。
2. 改 `<metadata type="application/json">` 里对应的单元格。
3. 运行 `scripts/rehash_native_fallback.py <svg>` 重算哈希。

哈希会忽略 `metadata`、`title`、`desc` 元素，`id`、`data-name`、`data-ph-type` 属性，以及所有 `data-pptx-*` 属性。

## 取图：PDF 裁切与项目展示页截图

图像有三个来源，都属于论文自身：PDF 里的图、表和原文段落，项目展示页上的图片，以及项目展示页上与当前页面内容相关的截图。

PDF 裁切：

```bash
pdftotext -f <page> -l <page> -bbox-layout paper.pdf -      # 词和行的框，单位是点
pdftocairo -png -r 400 -f <page> -l <page> -singlefile paper.pdf /tmp/page
```

- 按点裁切，再乘 `400/72` 换算成像素坐标。
- 用 Pillow 收紧到非白区域（`ImageChops.difference`，阈值大于 8，留 6 像素边）。
- 选从行首开始的段落。残留碎片只在行尾涂白；整行前面涂白会留下明显的洞。

项目展示页截图：

- 只截与当前页面内容有关的那一块，例如对应的结果图、演示画面或说明文字；整页截图信息太杂，读者抓不到重点。
- 页面可能需要滚动或展开才能看到目标内容，按环境说明里的方式用无头浏览器截长图后再裁切。
- 截图保留原始比例，不拉伸变形；边缘留少量空白即可。

两种来源的图都要登记到 `design_spec.md` §VIII 和 `spec_lock.md` 的 `## images`，写清 Acquire Via（PDF 裁切或展示页截图）和 Crop Policy，然后重新生成 `analysis/image_analysis.csv`。

## 插页或删页后的重编号

1. 分两阶段重命名 `svg_output/`、`notes/`、`svg_final/` 里的文件（先加临时前缀），避免前缀撞车。
2. 改每个页脚的 `NN / 总数`。
3. 更新 `design_spec.md`：Page Count、§VIII 里每个 `P##` 及收尾段落、每个 `#### Slide ##` 标题和正文里的 `Slide ##`。
4. 更新 `spec_lock.md` 的 `## page_rhythm`，让它覆盖每一页。
5. 改页面内的交叉引用，例如 完整原图见第 N 页。
6. 在 §IX 里插入新的 `#### Slide NN` 条目，在 `notes/total.md` 里插入新的 `# N_name` 小节。
7. 重跑整条流水线；导出器会自动备份 `svg_output/`。

## 导出后的核对

```bash
soffice --headless --convert-to pdf --outdir <dir> <pptx>
pdftocairo -png -r 100 -f <page> -l <page> -singlefile <pdf> p<page>
```

检查改动过的页面：文字在模块内、图片没有被裁掉、裁切图没有白洞、页码正确、原生表格带上了改过的单元格。

## 环境说明

- 无头 Chromium 必须写在工作区内而不是 `/tmp`，fragment URL 渲染出来是空白；用高窗口打开基础 URL 再裁切。
- 这台机器上没有 rsvg-convert、Inkscape、ImageMagick、PyMuPDF，用 poppler、Pillow 和 LibreOffice。
- `pdftotext` 在某些 PDF 上会打印 `Syntax Error (384)` 警告，坐标仍然可用。
- 旧导出文件会堆积在 `exports/` 里，删除前先问用户。
