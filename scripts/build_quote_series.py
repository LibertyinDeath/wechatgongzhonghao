#!/usr/bin/env python3
"""把「观点贴图-每日十条框架.md」批量做成双卡贴图，并逐条推进公众号草稿箱。

每条 = 2 张卡：
  01 cover 深绿炸场（只放首句，拆成短行）
  02 body  米白承接（剩余论证，末句黄绿点睛）
只进草稿箱，绝不发布（用户 2026-11-13 最高口径）。

用法:
  python3 build_quote_series.py --md /path/观点贴图-每日十条框架.md \
      --out /path/观点贴图/系列01 \
      --env ~/.workbuddy/wechat-oa-service.env \
      --date 2026.11.13 [--push]
"""
import argparse, os, re, subprocess, sys

PY = sys.executable
CARD = os.path.join(os.path.dirname(__file__), "make_quote_card.py")
PUSH = os.path.join(os.path.dirname(__file__), "push_newspic.py")
FOOTER_FIXED = os.environ.get("YUANGUI_FOOTER", "关注我·一起进步")  # 自定义页脚引导语

PUNCT = "，。；：、！？"


def wrap(text, max_chars):
    """按「到标点为止」切成语义片段，再贪心合并成行。
    不把词/标点切散，单行尽量不超 max_chars（略超由卡片 fit_font 自动缩字号）。"""
    parts = re.findall(r"[^" + PUNCT + r"]*[" + PUNCT + r"]|[^" + PUNCT + r"]+", text)
    parts = [p for p in parts if p.strip()]
    lines, cur = [], ""
    for p in parts:
        if not cur:
            cur = p
        elif len(cur) + len(p) <= max_chars:
            cur += p
        else:
            lines.append(cur)
            cur = p
    if cur:
        lines.append(cur)
    # 收尾标点不落单：若某行只有标点，粘回上一行
    merged = []
    for l in lines:
        if merged and all(c in PUNCT for c in l.strip()):
            merged[-1] += l
        else:
            merged.append(l)
    return [l.strip() for l in merged if l.strip()]


def parse_md(path):
    s = open(path, encoding="utf-8").read()
    items = []
    for m in re.finditer(r"^### (\d+) · (.+?)\n\*\*炸场首句\*\*：(.+?)\n\n\*\*全文\*\*：(.+?)\n",
                         s, re.M):
        num, angle, hook, full = m.group(1), m.group(2).strip(), m.group(3).strip(), m.group(4).strip()
        # 正文去掉首句，避免与炸场卡重复
        rest = full[len(hook):].strip() if full.startswith(hook) else full
        items.append(dict(num=num, angle=angle, hook=hook, full=full, rest=rest))
    return items


def wrap_to_fit(text, start_chars, max_lines):
    """放宽每行字数直到行数达标；再校验单行不超硬上限，避免字号被缩得过小"""
    hard_cap = 12 if max_lines <= 4 else 20
    n = start_chars
    best = wrap(text, n)
    while n <= hard_cap:
        cand = wrap(text, n)
        if all(len(l) <= hard_cap for l in cand):
            best = cand
        if len(cand) <= max_lines and all(len(l) <= hard_cap for l in cand):
            return cand
        n += 1
    return best


def run(args, check=True):
    r = subprocess.run(args, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise SystemExit(f"[FAIL] {args}\n{r.stdout}\n{r.stderr}")
    return r.stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--env", default=os.path.expanduser("~/.workbuddy/wechat-oa-service.env"))
    ap.add_argument("--date", default="2026.11.13")
    ap.add_argument("--push", action="store_true", help="推草稿箱（不加则只生图）")
    ap.add_argument("--only", default="", help="只做指定编号，逗号分隔，如 1,2,3")
    args = ap.parse_args()

    items = parse_md(args.md)
    if not items:
        raise SystemExit("[FAIL] 没解析到条目，检查 md 格式")
    if args.only:
        want = set(args.only.split(","))
        items = [i for i in items if i["num"] in want]
    os.makedirs(args.out, exist_ok=True)
    only_dir = os.path.join(args.out, "_tmp_lines")
    os.makedirs(only_dir, exist_ok=True)

    print(f"共 {len(items)} 条")
    for it in items:
        n = it["num"]
        # cover 最多 4 行（132px 大字），body 最多 7 行（62px），超了自动放宽每行字数
        cover_lines = wrap_to_fit(it["hook"], 7, 4)
        body_lines = wrap_to_fit(it["rest"], 14, 7)
        f1 = os.path.join(only_dir, f"{n}_cover.txt")
        f2 = os.path.join(only_dir, f"{n}_body.txt")
        open(f1, "w", encoding="utf-8").write("\n".join(cover_lines))
        open(f2, "w", encoding="utf-8").write("\n".join(body_lines))

        p1 = os.path.join(args.out, f"观点-{n}-01.png")
        p2 = os.path.join(args.out, f"观点-{n}-02.png")
        run([PY, CARD, "--lines", f1, "--out", p1, "--style", "cover",
             "--label", it["angle"], "--date", args.date, "--page", "01 / 02"])
        run([PY, CARD, "--lines", f2, "--out", p2, "--style", "body",
             "--label", it["angle"], "--date", args.date,
             "--highlight", str(len(body_lines)), "--page", "02 / 02"])
        print(f"[{n}] 出图 OK | 炸场 {len(cover_lines)} 行 / 承接 {len(body_lines)} 行 | {it['angle']}")

        if args.push:
            content = it["rest"] + f"\n\n{FOOTER_FIXED}"
            out = run([PY, PUSH, "--env", args.env,
                       "--images", p1, p2,
                       "--title", it["hook"][:32],
                       "--content", content])
            print(f"[{n}] {out.splitlines()[-2] if len(out.splitlines()) > 1 else out}")

    print("完成。目录:", args.out)


if __name__ == "__main__":
    main()
