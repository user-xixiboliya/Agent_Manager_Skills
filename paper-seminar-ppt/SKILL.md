---
name: paper-seminar-ppt
description: 做论文汇报 / 论文分享 PPT（约 20–30 页）时使用；使用前必须先安装 ppt-master skill，由它负责渲染和门禁，本 skill 只补充论文汇报特有的流程与约束。适用于用户要求制作论文汇报 PPT、论文分享 slides，或在这类 PPT 里新增、删除、调整页面。提供固定的页面顺序、论文原图与项目展示页截图的获取方法、ppt-master 串行流水线、最容易卡住的门禁规则，以及插页后的整体重编号步骤。
---

# Paper Seminar PPT：把论文做成可编辑的学术汇报 PPT

## 前置条件

- 先安装 ppt-master skill（<https://github.com/hugohe3/ppt-master>）。本 skill 依赖它的脚本、门禁和导出器；没有安装就先装好再继续。
- 把 ppt-master 所在的绝对目录记为 `SKILL_DIR`，每条命令展开后再执行，不 `cd` 进去。
- 所有 ppt-master 脚本都从工作区根目录运行，并带上项目路径。shell 的当前目录会在命令之间漂移，相对路径可能悄悄解析到项目内部。
- 导出依赖装在独立的 pip target 目录里，通过 `PYTHONPATH` 传入，不全局安装。
- 先向用户确认：论文原文（markdown、HTML 或 PDF）、页数预算、听众、语言，以及论文原图和项目展示页是否可用。

## 页面顺序

按这个顺序组织，这是论文分享时听众预期的节奏。

1. 封面，用论文自己的 teaser 图。
2. 可选的一页 TL;DR（方法 / 训练 / 结果），在用户提供或希望有总览时使用。
3. 两到三页动机，每页用一段论文原文裁切图做支撑。
4. 贡献，直接引用论文原话。
5. Pipeline：先放完整原图，再放局部放大和可编辑示意图，讲清 Token 流、组件输入输出、代码执行和观测反馈。
6. 实验，与论文一一对应：评测协议、主要结果、受控消融、迁移。
7. 最近两到三个月相关工作，与论文自身结果分开。
8. 结论、论文原文里的局限，以及供讨论的开放问题。

## 不可让步项

- 图像只来自论文本身：论文 PDF 里的图、表和原文段落，以及论文项目展示页上与当前页面内容相关的图片和截图。自绘图表如果只是复现论文已有的证据，就换成原图，不另加页面。
- 这些图从 PDF 裁切，或从项目展示页截图得到，不重画，也不生成替代图片。
- 论文专有术语先用一句话解释再用；领域通用术语可以不解释。
- 按学术交流来写：讲清洞察、方法怎么工作、每个实验背后的动机和证据、能借鉴什么。不出测验题，不写验收标准，不用工程交付的口吻。
- 备注承载论证，不是把幻灯片文字再念一遍。备注统一写在 `notes/total.md`，它是唯一来源，单页文件由脚本生成。
- 用正面陈述。不用“不是……而是……”这类成串否定来表现严谨；事实本身是否定的（如 未见、未完成）照写。
- 只用 `spec_lock.md` 里声明的字号和颜色。

## 串行流水线

按顺序执行，遇到第一个失败就停下。

1. 在 `svg_output/` 里手写 SVG 页面；`svg_final/` 是生成物。
2. 质量门禁：`svg_quality_checker.py <project> --canonical-authoring --stage final --json`。导出前要求 0 个 error。
3. 拆分备注：`total_md_split.py <project>`。
4. 定稿：`finalize_svg.py <project>`。
5. 导出：`svg_to_pptx.py <project> --native-charts-and-tables`。
6. 读到 `[POSTFLIGHT] status=passed` 后，转成 PDF 并把改动过的页面渲染出来，检查文字是否在容器内、裁切图有没有白洞。

完整命令、门禁规则、裁切方法和重编号步骤在 `references/pipeline-and-gotchas.md`。第一次导出前，以及门禁报错时读它。

## 增删页面

一次性把所有编号改完，再重跑整条流水线：`svg_output/`、`notes/`、`svg_final/` 里的文件名，页脚 `NN / 总数`，`design_spec.md` 的 Page Count 以及其中的 `P##` 和 `Slide ##` 引用，`spec_lock.md` 的 page rhythm，以及页面内的交叉引用（例如 见第 N 页）。具体步骤见参考文件。

## 配套文件

- `references/pipeline-and-gotchas.md`：命令、门禁规则、原生图表 fallback 哈希约定、取图方法（PDF 裁切与项目展示页截图）、重编号步骤、导出后核对、环境说明。
- `scripts/wrap_svg_text.py`：用门禁同款估算器把段落折成 SVG 行，保证文字落在容器内。
- `scripts/rehash_native_fallback.py`：改完原生图表或表格标记后，重算 `data-pptx-fallback-sha256`。
