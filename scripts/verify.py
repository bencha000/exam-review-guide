#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 Markdown 生成质量（乱码 / 公式平衡 / 残留 / 禁用词）。

用法：
  python verify.py --md "4-速成指南/离散数学期末速成指南.md"
  python verify.py --md "知识点清单打印版/离散数学知识点清单.md" --forbid "例题,💡,⚠️,🎯,【原题,【答案"

退出码：0=通过，1=有问题。
"""
import argparse
import re
import sys


def main():
    ap = argparse.ArgumentParser(description='校验 Markdown 质量')
    ap.add_argument('--md', required=True, help='要校验的 md 文件')
    ap.add_argument('--forbid', default='', help='禁用词（逗号分隔），如 例题,💡')
    args = ap.parse_args()

    t = open(args.md, encoding='utf-8-sig').read()
    issues = []

    if '\uFFFD' in t:
        issues.append('含替换字符 U+FFFD（编码/OCR 乱码）')
    if re.search(r'[\uE000-\uF8FF]', t):
        issues.append('含私有区字符（字体标记残留）')

    s = re.sub(r'\\\$', '', t)
    if s.count('$$') % 2:
        issues.append('$$ 数量为奇数（行间公式未配对）')
    s2 = re.sub(r'\$\$', '', s)
    if s2.count('$') % 2:
        issues.append('$ 数量为奇数（行内公式未配对）')

    for pat, name in [(r'\[\[MT', '[[MT 占位符残留'), (r'\\relax', '\\relax 残留')]:
        if re.search(pat, t):
            issues.append(name)

    if re.search(r'(?m)^####', t):
        issues.append('出现四级标题（####），层级可能失控')

    for w in [x.strip() for x in args.forbid.split(',') if x.strip()]:
        n = t.count(w)
        if n:
            issues.append('禁用词 %r 出现 %d 次' % (w, n))

    cjk = len(re.findall(r'[\u4e00-\u9fff]', t))
    print('文件:', args.md)
    print('字符: %d | 中文字: %d | $: %d | $$: %d | 表格行: %d'
          % (len(t), cjk, s2.count('$'), s.count('$$'), len(re.findall(r'(?m)^\|.*\|$', t))))

    if issues:
        print('!! 发现问题:')
        for i in issues:
            print('  -', i)
        sys.exit(1)
    print('OK 校验通过')


if __name__ == '__main__':
    main()
