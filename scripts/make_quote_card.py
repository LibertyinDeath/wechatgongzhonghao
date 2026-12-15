import os
#!/usr/bin/env python3
"""圆圭绿 · 观点贴图生成器（一段话 = 一张竖版卡）
用法:
  python3 make_quote_card.py --lines /tmp/lines.txt --out /tmp/card.png \
      --label "观点" --date 2026.11.13 [--highlight 3]
--lines：每行一句排版好的文字（# 开头为注释行，跳过）。
--highlight：把第 N 行（1 起）做点睛大字 + 黄绿马克笔高亮。
配色与 logo 取自圆圭 Ai 日报，保持品牌一致。
"""
import argparse, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1440
M = 64
def _cfg(key, default=""):
    """配置读取：环境变量优先，其次读 env 文件（支持 export 前缀与注释）"""
    v = os.environ.get(key)
    if v:
        return v
    for p in (os.path.expanduser("~/.wechat-oa.env"),
              os.path.expanduser("~/.workbuddy/wechat-oa.env")):
        if not os.path.isfile(p):
            continue
        try:
            for line in open(p, encoding="utf-8"):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if line.startswith("export "):
                    line = line[7:].strip()
                if line.startswith(key + "="):
                    return line.split("=", 1)[1].strip().strip('"\'')
        except Exception:
            pass
    return default

LOGO = _cfg("YUANGUI_LOGO")  # 你的 logo 图片绝对路径

CREAM = "#F5F1E8"
DARK = "#0A3D40"
TEAL = "#006669"
LIGHT_TEAL = "#AED8D4"
ACCENT = "#E2623B"
LIME = "#D9E86B"
INK = "#1A2424"

# 字体：Windows 本机优先（macOS 路径留作兜底）
F_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
F_REG = r"C:\Windows\Fonts\msyh.ttc"
_FALLBACK = [r"C:\Windows\Fonts\simhei.ttf", "/System/Library/Fonts/STHeiti Medium.ttc"]


def font(size, bold=False):
    paths = ([F_BOLD] if bold else [F_REG, F_BOLD]) + _FALLBACK
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def logo_mark(size=64, tint=None):
    assert os.path.isfile(LOGO), "未配置 logo：请设置环境变量 YUANGUI_LOGO 指向你的 logo 图片"
    im = Image.open(LOGO).convert("RGBA")
    w, h = im.size
    im = im.crop((int(w * 0.335), int(h * 0.265), int(w * 0.665), int(h * 0.555)))
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if r > 222 and g > 222 and b > 214:
                px[x, y] = (r, g, b, 0)
            elif tint:
                px[x, y] = (*tint, a)
    return im.resize((size, size), Image.LANCZOS)


def fit_font(text, max_w, base, bold=True):
    """按行宽自动缩字号，保证不溢出"""
    size = base
    while size > 34:
        f = font(size, bold)
        if ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f) <= max_w:
            return f, size
        size -= 2
    return font(34, bold), 34


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="观点")
    ap.add_argument("--date", default="")
    ap.add_argument("--highlight", type=int, default=0)
    ap.add_argument("--footer", default="关注我·一起进步")
    ap.add_argument("--style", choices=["body", "cover"], default="body",
                    help="cover=深底大字炸场（一句话独占一屏）；body=米白底承接正文")
    ap.add_argument("--page", default="", help="页码角标，如 01 / 02")
    args = ap.parse_args()

    lines = [l.strip() for l in open(args.lines, encoding="utf-8")
             if l.strip() and not l.strip().startswith("#")]
    if not lines:
        raise SystemExit("[FAIL] 没有文字行")

    cover = (args.style == "cover")
    bg = DARK if cover else CREAM
    fg = CREAM if cover else DARK
    sub = LIGHT_TEAL if cover else TEAL
    rule = "#2C6A6C" if cover else LIGHT_TEAL

    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)

    # 顶部装饰条 + 顶栏
    d.rectangle([0, 0, W, 12], fill=LIME if cover else TEAL)
    d.rectangle([M, 92, M + 72, 98], fill=ACCENT)
    logo = logo_mark(64, tint=(245, 241, 232) if cover else None)
    img.paste(logo, (M, 118), logo)
    d.text((M + 84, 124), "圆圭咨询", font=font(34, True), fill=fg)
    d.text((M + 84, 166), "YUAN GUI · A POINT OF VIEW", font=font(20), fill=sub)
    right = f"{args.label}  ·  {args.date}" if args.date else args.label
    d.text((W - M - d.textlength(right, font=font(24, True)), 138),
           right, font=font(24, True), fill=sub)
    d.line([(M, 226), (W - M, 226)], fill=rule, width=2)

    # 主体：按行数自适应字号与行距，保证不撑破画布（顶部 316 / 底部 1250）
    max_w = W - 2 * M - 20
    n = len(lines)
    if cover:
        gap = 46
        base = 132
        while n * (base + gap) > 900 and base > 62:
            base -= 4
        rendered = [fit_font(t, max_w, base) for t in lines]
        total = sum(sz + gap for _, sz in rendered)
        y = max(300, (H - total) // 2 - 20)
    else:
        # 行数越多，字号与行距同步收，最低 40px
        base = 62
        gap = 40
        while n * (base + gap) > 900 and base > 40:
            base -= 2
            gap = max(22, gap - 2)
        y = 316

    for i, text in enumerate(lines, 1):
        is_hl = (i == args.highlight)
        if cover:
            f, sz = rendered[i - 1]
        else:
            f, sz = fit_font(text, max_w, min(78, base + 12) if is_hl else base)
        tw = d.textlength(text, font=f)
        if is_hl:
            d.rectangle([M - 8, y + 10, M + tw + 12, y + sz + 18], fill=LIME)
            d.text((M, y), text, font=f, fill=INK)
        else:
            d.text((M, y), text, font=f, fill=fg)
        y += sz + (max(30, gap + 10) if is_hl else gap)
        if y > 1250:
            raise SystemExit(f"[FAIL] 文字超出画布，第 {i} 行后 y={y}，请拆行或减少字数")

    # 底部
    d.line([(M, 1308), (W - M, 1308)], fill=rule, width=2)
    d.text((M, 1336), args.footer, font=font(24, True), fill=sub)
    if args.page:
        pw = d.textlength(args.page, font=font(24, True))
        d.text((W - M - pw, 1336), args.page, font=font(24, True), fill=sub)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    img.save(args.out)
    print("[OK]", args.out, "| 行数", len(lines), "| 末行 y", y)


if __name__ == "__main__":
    main()
