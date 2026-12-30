#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""服务号金句跨期查重（出图前必跑）

用法:
  # 每句一行写进候选文件
  python check_quote_dup.py --file C:/Users/Administrator/AppData/Local/Temp/today_quotes.txt
  # 或直接传句子
  python check_quote_dup.py --quote "销售的核心，是收钱而不是争一时对错。"

规则:
  - 读 references/金句已用台账.md 全部已用句
  - 只比对汉字/字母/数字，忽略标点、空格、断行差异
  - 命中历史已用句或本组内部重复 -> 返回码 1，禁止出图
  - 通过 -> 返回码 0，并打印建议的下一期号（台账最大期号 +1）
"""
import argparse
import os
import re
import sys

LEDGER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "references", "金句已用台账.md")


def norm(s):
    return re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", s)


def load_ledger():
    used = []          # [(规范化句子, 期号标签, 原句)]
    max_issue = 0
    issue = "未知期"
    with open(LEDGER, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            m = re.match(r"^##\s*第(\d+)期", line)
            if m:
                issue = "第%03d期" % int(m.group(1))
                max_issue = max(max_issue, int(m.group(1)))
                continue
            if line.startswith("- "):
                text = line[2:].split(" | ")[0].strip()
                if text:
                    used.append((norm(text), issue, text))
    return used, max_issue


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", help="候选金句文件，每句一行")
    ap.add_argument("--quote", action="append", default=[], help="单句候选，可多次传")
    args = ap.parse_args()

    candidates = list(args.quote)
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            candidates += [ln.strip() for ln in f if ln.strip()]
    if not candidates:
        sys.exit("[FAIL] 没有传入候选金句（用 --file 或 --quote）")

    used, max_issue = load_ledger()
    used_map = {}
    for key, issue, text in used:
        used_map.setdefault(key, (issue, text))

    problems = []
    seen = {}
    for i, q in enumerate(candidates, 1):
        key = norm(q)
        if not key:
            continue
        if key in seen:
            problems.append("第 %d 句与第 %d 句在本组内重复：%s" % (i, seen[key], q))
        else:
            seen[key] = i
        if key in used_map:
            issue, text = used_map[key]
            problems.append("第 %d 句「%s」与 %s 已用句重复：%s" % (i, q, issue, text))

    if problems:
        print("[FAIL] 查重未通过，共 %d 处重复：" % len(problems))
        for p in problems:
            print("  -", p)
        sys.exit(1)

    print("[OK] %d 句查重通过，与台账 %d 条历史已用句均不重复" % (len(candidates), len(used)))
    print("[INFO] 建议下一期号：第%03d期（台账最大期号 第%03d期）" % (max_issue + 1, max_issue))


if __name__ == "__main__":
    main()
