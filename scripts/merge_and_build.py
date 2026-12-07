#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合并章节 Markdown 并生成 HTML（公式保护 + 宋体 + MathJax）。

依赖：markdown-it-py  ->  pip install markdown-it-py

用法：
  # 速成指南（屏幕阅读版）
  python merge_and_build.py --src "速成指南/_new" --name "离散数学期末速成指南" --outdir "4-速成指南" --mode guide

  # 知识点清单打印版（A4 打印版，章节文件以 _ch 开头）
  python merge_and_build.py --src "知识点清单打印版/_过程文件" --name "离散数学知识点清单" --outdir "知识点清单打印版" --mode print --pattern "_ch*.md"

生成：
  <outdir>/<name>.md    （UTF-8 BOM，带目录，防记事本乱码）
  <outdir>/<name>.html  （宋体排版 + MathJax；公式已做 Markdown 保护）
"""
import argparse
import glob
import html as htmlmod
import os
import re
import sys


def natural_key(s):
    return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', s)]


def gather(src, pattern, skip):
    files = [f for f in glob.glob(os.path.join(src, pattern))
             if not any(s in os.path.basename(f) for s in skip)]
    files.sort(key=lambda p: natural_key(os.path.basename(p)))
    return files


CSS_GUIDE = """
:root { --ink:#1a1a1a; --blue:#1a3a6b; --gold:#b8860b; }
* { box-sizing: border-box; }
body { font-family:"SimSun","宋体","Songti SC","Noto Serif CJK SC",serif;
       font-size:16px; line-height:1.9; color:var(--ink); background:#f7f7f5;
       margin:0; padding:24px 12px; }
.page { max-width:980px; margin:0 auto; background:#fff; padding:36px 52px;
        box-shadow:0 1px 8px rgba(0,0,0,.08); border-radius:4px; }
h1,h2,h3 { font-family:"SimHei","黑体","Microsoft YaHei",sans-serif; line-height:1.45; }
h1 { font-size:26px; border-bottom:2px solid #333; padding-bottom:10px; margin:38px 0 18px; }
h2 { font-size:20px; color:var(--blue); border-left:5px solid var(--blue);
     padding-left:10px; margin:30px 0 14px; }
h3 { font-size:17px; color:#2c4a7c; margin:24px 0 10px; }
p { margin:10px 0; text-align:justify; }
hr { border:none; border-top:1px solid #ddd; margin:26px 0; }
table { border-collapse:collapse; margin:14px 0; width:100%; font-size:15px; }
th,td { border:1px solid #999; padding:6px 10px; text-align:left; vertical-align:top; }
th { background:#eef2f8; }
blockquote { border-left:4px solid var(--gold); background:#fdf9ec;
             margin:12px 0; padding:8px 16px; color:#333; }
blockquote p { margin:4px 0; }
ul,ol { padding-left:26px; margin:8px 0; }
li { margin:4px 0; }
code { font-family:Consolas,"Courier New",monospace; background:#f2f2f2; padding:1px 5px; border-radius:3px; font-size:15px; }
pre { background:#f6f6f6; padding:12px; overflow:auto; border-radius:4px; }
mjx-container { font-size:105%; }
@media print { body{background:#fff;padding:0} .page{box-shadow:none;padding:0} }
"""

CSS_PRINT = """
@page { size: A4; margin: 16mm 14mm 18mm 14mm; }
* { box-sizing: border-box; }
body { font-family:"SimSun","宋体","Songti SC",serif; font-size:10.5pt;
       line-height:1.6; color:#111; background:#fff; margin:0; }
.page { max-width:920px; margin:0 auto; padding:18px 26px; }
h1 { font-family:"SimHei","黑体",sans-serif; font-size:15pt; margin:14pt 0 6pt;
     border-bottom:1.2pt solid #333; padding-bottom:4pt; page-break-before:always; }
h1:first-of-type { page-break-before: avoid; }
h2 { font-family:"SimHei","黑体",sans-serif; font-size:12pt; margin:11pt 0 4pt; color:#1a3a6b; }
h3 { font-family:"SimHei","黑体",sans-serif; font-size:10.8pt; margin:8pt 0 3pt; color:#2c4a7c; }
p { margin:3pt 0; text-align:justify; }
ul,ol { margin:2pt 0 3pt 0; padding-left:18pt; }
li { margin:1pt 0; }
table { border-collapse:collapse; margin:4pt 0; width:100%; font-size:9.6pt; }
th,td { border:0.6pt solid #666; padding:2pt 5pt; text-align:left; vertical-align:top; }
th { background:#eef2f8; }
hr { border:none; border-top:0.5pt solid #ccc; margin:10pt 0; }
mjx-container { font-size:100%; }
@media print { .page { padding:0; max-width:none; } a { color:inherit; text-decoration:none; } }
"""

HTML_TPL = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>%(title)s</title>
<script>
window.MathJax = {
  tex: { inlineMath: [['$','$']], displayMath: [['$$','$$']], processEscapes: true },
  options: { skipHtmlTags: ['script','noscript','style','textarea','pre','code'] }
};
</script>
<script async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
<style>%(css)s</style>
</head>
<body>
<div class="page">
%(body)s
</div>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description='合并章节 md 并生成 HTML')
    ap.add_argument('--src', required=True, help='章节目录')
    ap.add_argument('--name', required=True, help='输出文件基名（不含扩展名）')
    ap.add_argument('--outdir', default='.', help='输出目录')
    ap.add_argument('--mode', choices=['guide', 'print'], default='guide', help='guide=屏幕阅读版, print=A4打印版')
    ap.add_argument('--pattern', default='ch*.md', help='章节文件通配符')
    ap.add_argument('--skip', default='_template,_insert_rules,_extract_rules', help='要跳过的文件名片段（逗号分隔）')
    ap.add_argument('--title', default='', help='文档标题（缺省用 --name）')
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    skip = [s.strip() for s in args.skip.split(',') if s.strip()]
    files = gather(args.src, args.pattern, skip)
    if not files:
        print('!! 没有匹配到章节文件:', os.path.join(args.src, args.pattern))
        sys.exit(1)

    parts, chapters = [], []
    for f in files:
        t = open(f, encoding='utf-8-sig').read().strip()
        parts.append(t)
        chapters += [m.group(1).strip() for m in re.finditer(r'(?m)^#\s+(.+)$', t)]

    title = args.title or os.path.basename(args.name)
    toc = '\n'.join('%d. %s' % (i + 1, c) for i, c in enumerate(chapters))
    header = '# %s\n\n## 目录\n\n%s\n\n---\n\n' % (title, toc)
    doc = header + '\n\n---\n\n'.join(parts) + '\n'

    md_path = os.path.join(args.outdir, args.name + '.md')
    with open(md_path, 'w', encoding='utf-8-sig', newline='\n') as fh:
        fh.write(doc)
    print('md 已生成:', md_path, '| 章节数:', len(chapters), '| 字符:', len(doc))

    try:
        from markdown_it import MarkdownIt
    except ImportError:
        print('缺少依赖 markdown-it-py：pip install markdown-it-py')
        sys.exit(2)

    # —— 关键：渲染前把所有公式藏起来，避免 Markdown 吃掉 *、\{、_、\\ 等 ——
    formulas = []

    def stash(m):
        formulas.append(m.group(0))
        return '\x02M%d\x03' % (len(formulas) - 1)

    t = re.sub(r'\$\$(.+?)\$\$', stash, doc, flags=re.S)
    t = re.sub(r'(?<!\\)\$([^$\n]+?)\$', stash, t)

    md = MarkdownIt('commonmark')
    md.enable(['table', 'strikethrough'])
    body = md.render(t)

    def restore(m):
        return htmlmod.escape(formulas[int(m.group(1))], quote=False)

    body = re.sub(r'\x02M(\d+)\x03', restore, body)

    css = CSS_GUIDE if args.mode == 'guide' else CSS_PRINT
    html = HTML_TPL % {'title': title, 'css': css, 'body': body}
    out_html = os.path.join(args.outdir, args.name + '.html')
    with open(out_html, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(html)
    print('html 已生成:', out_html, '| 公式数:', len(formulas), '| 大小 KB:', round(os.path.getsize(out_html) / 1024, 1))


if __name__ == '__main__':
    main()
