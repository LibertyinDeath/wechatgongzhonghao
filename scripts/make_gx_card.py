# -*- coding: utf-8 -*-
"""攻心营销 · 每日一句金句卡生成器（1080x1920 竖版）
用法:
  python make_gx_card.py --lines card.txt --out 01.png --date 2026.12.27 --page "01 / 06" --highlight 2
--lines: 每行一句（建议 5 行），自动居中、自动缩字号占满画面。
"""
import argparse, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1440
M = 84

PAPER_TOP = (250, 245, 234)
PAPER_BOT = (241, 234, 217)
DEEP = (13, 75, 69)
TEAL = (0, 102, 105)
INK = (28, 42, 40)
LIGHT = (199, 222, 216)
LIME = (221, 234, 122)
GOLD = (183, 154, 107)
MUTED = (122, 135, 129)
LINE = (217, 206, 184)

HERE = os.path.dirname(os.path.abspath(__file__))
XING = os.path.join(HERE, "..", "assets", "fonts", "MaShanZheng-Regular.ttf")
SERIF = r"C:\Windows\Fonts\NotoSerifSC-VF.ttf"
SANS = r"C:\Windows\Fonts\msyh.ttc"
SANS_B = r"C:\Windows\Fonts\msyhbd.ttc"


def _cfg(key, default=""):
    v = os.environ.get(key)
    if v:
        return v
    for p in (os.path.expanduser("~/.wechat-oa.env"), os.path.expanduser("~/.workbuddy/wechat-oa.env")):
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


LOGO = _cfg("YUANGUI_LOGO")


def serif(size, weight="Bold"):
    f = ImageFont.truetype(SERIF, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def sans(size, bold=False):
    try:
        return ImageFont.truetype(SANS_B if bold else SANS, size)
    except Exception:
        return ImageFont.truetype(r"C:\Windows\Fonts\simhei.ttf", size)


def xing(size):
    return ImageFont.truetype(XING, size)


def logo_mark(size=64, tint=None):
    if not LOGO or not os.path.isfile(LOGO):
        return None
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


def tw(draw, text, f):
    b = draw.textbbox((0, 0), text, font=f)
    return b[2] - b[0]


def gradient():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(PAPER_TOP[i] * (1 - t) + PAPER_BOT[i] * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--date", default="")
    ap.add_argument("--page", default="")
    ap.add_argument("--highlight", type=int, default=2)
    ap.add_argument("--label", default="攻心营销")
    ap.add_argument("--sign", default="——朱宝")
    ap.add_argument("--issue", default="")
    args = ap.parse_args()

    lines = [l.strip() for l in open(args.lines, encoding="utf-8") if l.strip() and not l.strip().startswith("#")]
    if not lines:
        raise SystemExit("[FAIL] 没有文字行")
    img = gradient()
    d = ImageDraw.Draw(img)

    # 背景淡装饰
    d.ellipse([W - 330, 940, W + 250, 1520], outline=(235, 225, 205), width=3)
    d.ellipse([-260, 840, 260, 1360], outline=(238, 229, 209), width=3)

    # 顶部（logo 与「圆圭咨询」是一体，必须一起移动、一起出现）
    cy = 74 + 28  # 顶栏中线
    f_brand = ImageFont.truetype(r"C:\Windows\Fonts\simfang.ttf", 26)  # 圆圭咨询用仿宋（用户 2026-12-27 定）
    brand = "圆圭咨询"
    bw = tw(d, brand, f_brand)
    logo_sz = 48
    lm = logo_mark(logo_sz)
    gap = 8
    right = W - M + 36  # 右上角对齐线
    # 圆圭咨询右对齐在 right，logo 紧贴在它左侧（整体作为一个组合）
    d.text((right, cy), brand, font=f_brand, fill=DEEP, anchor="rm")
    if lm:
        img.paste(lm, (int(right - bw - gap - lm.size[0]), cy - lm.size[1] // 2), lm)

    f_xing = xing(56)
    lab = args.label
    lw = tw(d, lab, f_xing)
    d.text((W // 2, cy - 2), lab, font=f_xing, fill=DEEP, anchor="mm")  # 与左右两侧（日期 / logo+圆圭咨询）同一水平中线
    # 日期换到左上角
    if args.date:
        f_d = sans(26)
        d.text((M, cy), args.date, font=f_d, fill=MUTED, anchor="lm")

    d.line([(M, 183), (W - M, 183)], fill=LINE, width=2)
    d.line([(M, 183), (M + 84, 183)], fill=TEAL, width=4)

    # 大引号装饰
    qf = serif(190, "ExtraLight")
    d.text((M - 30, 218), "“", font=qf, fill=(226, 215, 192))

    # 正文：5 行居中，自动定字号
    max_w = W - 2 * M - 12
    area_top, area_bot = 250, 1196
    size = 100
    while True:
        f = serif(size, "Bold")
        widths = [tw(d, s, f) for s in lines]
        gap = int(size * 0.86)
        block_h = len(lines) * size + (len(lines) - 1) * gap
        if max(widths) <= max_w and block_h <= (area_bot - area_top):
            break
        size -= 2
        if size < 46:
            raise SystemExit("[FAIL] 文字放不下，请减少字数")

    total_h = block_h
    y = area_top + (area_bot - area_top - total_h) // 2
    for i, s in enumerate(lines):
        f = serif(size, "Bold")
        w = tw(d, s, f)
        x = (W - w) // 2
        if args.highlight and (i + 1) == args.highlight:
            pad_x, pad_top, pad_bot = 16, int(size * 0.12), int(size * 0.10)
            d.rounded_rectangle([x - pad_x, y - pad_top, x + w + pad_x, y + size + pad_bot],
                                radius=12, fill=LIME)
            d.text((x, y), s, font=f, fill=INK)
        else:
            d.text((x, y), s, font=f, fill=INK)
        y += size + gap

    # 底部
    d.line([(M, 1238), (W - M, 1238)], fill=LINE, width=2)
    if args.page:
        d.text((M, 1294), args.page, font=sans(26), fill=MUTED, anchor="lm")

    fx2 = xing(46)
    d.text((W - M, 1294), args.sign, font=fx2, fill=DEEP, anchor="rm")
    if args.issue:
        f_iss = serif(30, "Bold")
        d.text((W // 2, 1294), args.issue, font=f_iss, fill=DEEP, anchor="mm")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    img.save(args.out)
    print("[OK]", args.out, "| lines", len(lines), "| size", size)


if __name__ == "__main__":
    main()
