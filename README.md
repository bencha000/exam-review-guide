# exam-review-guide

从**老师课件 + 扫描版教材**出发，产出一套能直接看、能直接打印的期末复习资料的 [DeepSeek Harness](https://github.com/) 技能（skill）。

一句话流水线：**课件定范围 → 扫描书 OCR → 分章并行提取 → 分章并行重写成指南 → 合并出 HTML → 展开原文指向 → 抽纯知识点打印版 → 目录整理**。

## 这是什么

它不是一个代码库，是一份**作业规范**：一个 `SKILL.md`（8 阶段流程 + 踩坑清单）+ 3 份写作规范模板 + 2 个 Python 脚本。

它真正解决的不是"怎么总结知识点"——那件事谁都会——而是长流水线里反复咬人的那几个细节：

- Markdown 会把 `*`、`\{`、`\_`、`\\`、`\,` 当成强调和转义吃掉，公式必须先整体藏起来、渲染完再还原
- 扫描书的 OCR 页码 ≠ 书上印刷页码，不先把偏移测出来，全篇页码引用都是错的
- 分章并行跑子代理时，不给固定模板就必然格式漂移，最后合并不了
- Windows 记事本打开无 BOM 的 UTF-8 会乱码，最终交付的文件必须带 BOM

## 目录

| 文件 | 作用 |
|---|---|
| `SKILL.md` | 8 阶段主流程、踩坑清单、验证命令 |
| `scripts/merge_and_build.py` | 合并章节 md → md（带 BOM）+ HTML；公式占位符保护、宋体 CSS、MathJax |
| `scripts/verify.py` | 校验乱码 / 私用区字符 / 公式配对 / `[[MT` 与 `\relax` 残留 / 四级标题 / 禁用词 |
| `templates/chapter_template.md` | 速成指南章节骨架 + 12 条硬规则 + 格式范例 |
| `templates/extract_rules.md` | 打印版抽取规则（只留定义/定理/推论/结论，删例题与提示类） |
| `templates/insert_rules.md` | 原文照抄小区块的插入规则，含 OCR 页码偏移与定位方法 |

## 依赖

- Python 3.9+
- [`markdown-it-py`](https://pypi.org/project/markdown-it-py/)（`merge_and_build.py` 渲染 HTML 用）
- MinerU（解析扫描版 PDF，扫描书必需，文字版可跳过）
- 环境假设：**Windows 优先**——命令是 PowerShell、字体栈是宋体/黑体、产物要求 UTF-8 BOM
- 宿主假设：**DeepSeek Harness**。阶段 3/4 用它的 `subagent` 工具并行；换到别的 agent（Claude Code / Codex 等）需要自行把并行封装翻译成 Task 或子进程

```powershell
pip install markdown-it-py
```

## 用法

1. 把整个目录放进技能根（例如 `~/.dsh/skills/exam-review-guide/` 或 `~/.agents/skills/exam-review-guide/`）
2. 新开会话，说「用 exam-review-guide 把这批课件整理成复习资料」

也可以不用宿主，直接打开 `SKILL.md` 按 8 个阶段手工执行。

## 已知问题

- `SKILL.md` 阶段 5 写的是「生成目录（章节链接）」，但 `scripts/merge_and_build.py` 实际只输出带编号的纯文本目录，`1. 章名` 这种，**没有锚点、不可点击**。此处保持原样、仅记录，未改动。
- `templates/insert_rules.md` 里的路径（如 `D:\离散数学\_parsed\`）、OCR 文件映射（`gd_set.md` / `gd_graph.md` / `gd_logic.md`）、页码偏移 `+12`、总页数 `575`，都是作者那个离散数学项目的**现场记录**，不是占位符示例——用的时候换成你自己的数值。正因为是真实数字，它才说明了「偏移要先测再写」这件事。
- CSS 字体栈针对中文（SimSun / SimHei）；非 Windows 环境需自备等价字体。
- HTML 产物依赖 MathJax CDN，离线打开时公式不会渲染。
- `verify.py` 不检查 BOM，但 `SKILL.md` 要求最终 md 带 BOM。

## 许可

MIT，见 [LICENSE](LICENSE)。
