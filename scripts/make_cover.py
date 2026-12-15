#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""圆圭公众号封面生成器 900×383 · 主题轮换版 v2.0（2026-12-15）

用户诉求：封面太统一、没质感、没区别 → 每次换、有质感、有区别。
做法：每个篇型不再只有一套固定样式，而是一个"主题池"（配色 + 版式 + 角标），
     每天按日期序号轮换选一套，同一篇型天天不同、不同篇型一眼可分。

🔴 保留的规矩：
- A/B 两篇必须分族（workbuddy 偏冷现代 / book 偏暖人文），相邻两篇不同色满底。
- 主色绿只作文字/竖条/角标点缀，禁止整块纯绿底（深色主题是墨绿/黛蓝，非纯品牌绿）。
- 文字每行 ≤10 字，脚本自动缩放字号保证放得下。
- logo 固定右下（深底款自动染浅色）。

用法:
  python make_cover.py --style workbuddy --line1 "WorkBuddy" --line2 "开始跑业务" --out /tmp/a.png
  python make_cover.py --style book      --line1 "60元涨到" --line2 "120元"      --out /tmp/b.png
  python make_cover.py --style ai        --line1 "今日AI"   --line2 "6条新鲜事"   --out /tmp/c.png
  [--theme w_ink]        # 显式指定某套主题（不传则按当天日期自动轮换）
  [--seed 123]           # 显式指定轮换种子（预览不同日子用；默认今天）
  [--label 小标] [--badge 角标]
🔴 logo 强制每套必放、统一右下角、不可关闭（用户 2026-12-15 要求）；深底款自动染浅色。
"""
import argparse, os, datetime
from PIL import Image, ImageDraw, ImageFont

W, H = 900, 383

# ---------- 高级低饱和色板（莫兰迪 / 中式质感，避免廉价大红大绿）----------
PAPER = "#F7F4EC"   # 宣纸
CREAM = "#F5F1E8"   # 米白
LINEN = "#EFE9DC"   # 亚麻
MIST = "#E6EBE9"    # 雾青灰
SLATE = "#D3DEE1"   # 雾蓝
CELADON = "#BCD8D2" # 青瓷
JADE = "#CFE0D4"    # 浅豆绿
SAND = "#E6DAC4"    # 暖沙
INK = "#0C3A3C"     # 墨绿
DEEP = "#123A38"    # 深墨
DAI = "#20364A"     # 黛蓝
CHAR = "#232A30"    # 炭黑
CLAY = "#9C5B3C"    # 赭石
SEAL = "#B23A2E"    # 章红
GOLD = "#C6A45C"    # 芥金
LIME = "#D9E86B"    # 黄绿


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


LOGO = _cfg("YUANGUI_LOGO")


# ---------- 主题池：每个篇型 6 套，配色 + 版式 + 角标各不同 ----------
# layout: classic(左竖条) / frame(描边框) / split(左侧色块) / arc(右侧圆弧) / watermark(水印大字)
# badge_style: pill(胶囊) / seal(方印)
def T(name, bg, c1, c2, accent, layout, eng, badge, grad=None, dark=False,
      badge_style="pill", top=None):
    return dict(name=name, bg=bg, c1=c1, c2=c2, accent=accent, layout=layout,
                eng=eng, badge=badge, grad=grad, dark=dark,
                badge_style=badge_style, top=top)


POOLS = {
    # A 篇 · 科技资讯 · 偏冷现代
    "workbuddy": [
        T("w_mist", MIST, DAI, INK, DAI, "classic", "YUAN GUI · FIELD NOTES", "AI 实战", grad=PAPER),
        T("w_ink", CREAM, INK, CLAY, SEAL, "watermark", "YUAN GUI · PRACTICE", "亲手试过", badge_style="seal"),
        T("w_split", PAPER, INK, DAI, INK, "split", "YUAN GUI · TOOL NOTES", "工具手记", grad=LINEN),
        T("w_deep", DEEP, CREAM, LIME, LIME, "arc", "YUAN GUI · AI FRONTIER", "AI 观察", grad=INK, dark=True),
        T("w_frame", PAPER, DAI, CLAY, SEAL, "frame", "YUAN GUI · DAILY BRIEF", "每天一条", badge_style="seal"),
        T("w_slate", SLATE, CHAR, INK, SEAL, "arc", "YUAN GUI · WORK NOTES", "能用的招", grad=MIST),
    ],
    # B 篇 · 书库心法 · 偏暖人文
    "book": [
        T("b_celadon", CELADON, INK, DEEP, LIME, "classic", "YUAN GUI · WISDOM", "成事心法", grad=JADE, top=LIME),
        T("b_clay", PAPER, CLAY, INK, SEAL, "frame", "YUAN GUI · STORIES", "讲个故事", grad=LINEN, badge_style="seal"),
        T("b_sand", SAND, INK, CLAY, SEAL, "watermark", "YUAN GUI · LESSONS", "慢慢讲", grad=PAPER, badge_style="seal"),
        T("b_jade", JADE, DEEP, INK, INK, "split", "YUAN GUI · WAY OF WORK", "心法", grad=CELADON),
        T("b_inkstone", INK, CREAM, GOLD, GOLD, "arc", "YUAN GUI · REFLECTION", "夜里想", grad=DEEP, dark=True),
        T("b_linen", LINEN, INK, CLAY, SEAL, "classic", "YUAN GUI · NOTES", "随手记", grad=PAPER),
    ],
    # AI 快讯 · 深调
    "ai": [
        T("a_deep", DEEP, PAPER, LIME, LIME, "classic", "YUAN GUI · AI BRIEF", "AI 快讯", grad=INK, dark=True),
        T("a_dai", DAI, PAPER, GOLD, GOLD, "arc", "YUAN GUI · DAILY AI", "今日 AI", grad=CHAR, dark=True),
        T("a_ink", INK, CREAM, LIME, LIME, "split", "YUAN GUI · AI WIRE", "新鲜事", grad=DEEP, dark=True),
    ],
}
OFFSET = {"workbuddy": 0, "book": 3, "ai": 1}  # 错开索引，保证 A/B 不会同天都是深底


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font(size, bold=False):
    paths = ([r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\simhei.ttf",
              "/System/Library/Fonts/STHeiti Medium.ttc"] if bold else
             [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\Deng.ttc",
              "/System/Library/Fonts/Hiragino Sans GB.ttc", "/System/Library/Fonts/STHeiti Medium.ttc"])
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def fit_font(d, text, maxw, base, bold=True):
    """按可用宽度自动缩字号，保证每行文字放得下"""
    s = base
    while s > 22:
        f = font(s, bold)
        if d.textlength(text, font=f) <= maxw:
            return f
        s -= 2
    return font(22, bold)


def logo_mark(size=48, tint=None):
    """裁圆圭标、去米白底；tint 给定时染色"""
    assert os.path.isfile(LOGO), "未配置 logo：请设置环境变量 YUANGUI_LOGO 指向 logo 图片"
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


def gradient(img, c1, c2):
    """左上浅、右下深的斜向渐变，做底层质感"""
    d = ImageDraw.Draw(img)
    a, b = rgb(c1), rgb(c2)
    for y in range(H):
        for_x = y / (H - 1)
        # 斜向：同一行内也做水平过渡
        row = []
        for x in range(0, W, 8):
            t = (for_x + x / W) / 2
            col = tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))
            row.append((x, col))
        for x, col in row:
            d.rectangle([x, y, min(x + 8, W - 1), y], fill=col)
    img.paste(img)  # no-op，保持接口清晰


def overlay_draw(img):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return ov, ImageDraw.Draw(ov)


def add_dots(img, color, alpha=16):
    ov, od = overlay_draw(img)
    c = rgb(color)
    for y in range(24, H - 10, 32):
        for x in range(28, W - 10, 32):
            od.ellipse([x, y, x + 2, y + 2], fill=(*c, alpha))
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def add_arc(img, color, alpha=72):
    ov, od = overlay_draw(img)
    c = rgb(color)
    od.ellipse([W - 250, -140, W + 175, H + 140], fill=(*c, alpha))
    od.ellipse([W - 186, -74, W + 111, H + 74], outline=(*c, min(alpha + 55, 255)), width=2)
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def add_watermark(img, text, color, alpha=16):
    """超大空心字当背景纹理——必须很淡，只做质感不与标题打架"""
    ov, od = overlay_draw(img)
    c = rgb(color)
    f = font(180, True)
    od.text((58, 34), text[:7], font=f, fill=(*c, alpha),
            stroke_width=1, stroke_fill=(*c, min(alpha + 14, 255)))
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def draw_badge(d, text, bg, fg, style):
    bf = font(20, True)
    tw = d.textlength(text, font=bf)
    if style == "seal":
        w = max(70, tw + 26)
        x0, y0, x1, y1 = W - 60 - w, 42, W - 60, 92
        d.rounded_rectangle([x0, y0, x1, y1], radius=7, fill=bg)
        d.text(((x0 + x1) / 2 - tw / 2, (y0 + y1) / 2 - 14), text, font=bf, fill=fg)
    else:
        w = tw + 36
        x0, y0, x1, y1 = W - 60 - w, 40, W - 60, 86
        d.rounded_rectangle([x0, y0, x1, y1], radius=23, fill=bg)
        d.text((x0 + 18, y0 + 9), text, font=bf, fill=fg)


def pick_theme(style, seed, theme_name=None):
    pool = POOLS[style]
    if theme_name:
        for t in pool:
            if t["name"] == theme_name:
                return t
        raise SystemExit(f"主题 {theme_name} 不在 {style} 主题池里，可选：{[t['name'] for t in pool]}")
    return pool[(seed + OFFSET[style]) % len(pool)]


def render(t, line1, line2, label, badge, no_logo):
    # 底层：渐变（可选）+ 纯色兜底
    img = Image.new("RGB", (W, H), t["bg"])
    if t["grad"]:
        # 用更省事的高斯模糊渐变：横向两色拉条形再模糊
        base = Image.new("RGB", (W, H), t["bg"])
        bd = ImageDraw.Draw(base)
        a, b = rgb(t["grad"]), rgb(t["bg"])
        for x in range(W):
            k = x / (W - 1)
            col = tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
            bd.line([(x, 0), (x, H)], fill=col)
        img = base

    layout = t["layout"]
    d = ImageDraw.Draw(img)

    # 版式专属装饰（先画，文字压在上面）
    if layout == "classic":
        d.rectangle([0, 0, 15, H], fill=t["accent"])
        img = add_dots(img, t["c1"], 14 if not t["dark"] else 26)
        d = ImageDraw.Draw(img)
        if t["top"]:
            d.rectangle([15, 0, W, 10], fill=t["top"])
        tx, maxw = 60, W - 60 - 150
    elif layout == "frame":
        img = add_watermark(img, line1, t["accent"], 15)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([24, 20, W - 24, H - 20], radius=10,
                            outline=t["accent"], width=3)
        # 四角小装饰（横向短线，左右两侧镜像）
        d.rectangle([24, 20, 46, 24], fill=t["accent"])
        d.rectangle([W - 46, 20, W - 24, 24], fill=t["accent"])
        d.rectangle([24, H - 24, 46, H - 20], fill=t["accent"])
        d.rectangle([W - 46, H - 24, W - 24, H - 20], fill=t["accent"])
        tx, maxw = 66, W - 66 - 150
    elif layout == "split":
        d.rectangle([0, 0, 252, H], fill=t["accent"])
        d.rectangle([252, 0, 258, H], fill=t["c2"])
        # 色块上画淡圆点阵做质感
        ov, od = overlay_draw(img)
        cc = rgb(CREAM if not t["dark"] else PAPER)
        for yy in range(40, H - 20, 34):
            for xx in range(34, 224, 34):
                od.ellipse([xx, yy, xx + 3, yy + 3], fill=(*cc, 40))
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(img)
        tx, maxw = 288, W - 288 - 60
    elif layout == "arc":
        img = add_arc(img, t["accent"], 80 if not t["dark"] else 58)
        img = add_watermark(img, line1, t["c1"], 12 if not t["dark"] else 16)
        d = ImageDraw.Draw(img)
        tx, maxw = 60, W - 60 - 200
    else:  # watermark 兜底走 classic 位置
        img = add_watermark(img, line1, t["accent"], 18)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 15, H], fill=t["accent"])
        tx, maxw = 60, W - 60 - 150

    # 主文字（自动缩放）
    f1 = fit_font(d, line1, maxw, 66, True)
    d.text((tx, 74), line1, font=f1, fill=t["c1"])
    if line2:
        f2 = fit_font(d, line2, maxw, 60, True)
        d.text((tx, 158), line2, font=f2, fill=t["c2"])

    # 底部英文小标 + 短横线
    fs = font(20)
    eng = label or t["eng"]
    d.text((tx, 272), eng, font=fs, fill=t["c2"] if not t["dark"] else t["c1"])
    d.rectangle([tx, 322, tx + 168, 327], fill=t["accent"])

    # 篇型角标
    draw_badge(d, badge or t["badge"],
               CREAM if t["badge_style"] == "seal" and not t["dark"] else t["accent"],
               SEAL if t["badge_style"] == "seal" and not t["dark"] else
               (PAPER if t["dark"] else "white"),
               t["badge_style"])

    # 🔴 logo 强制每套必放、统一右下角（用户 2026-12-15 要求，不可关闭）
    # 深底染米白、浅底用原色；统一放大到 54px 保证一眼看得见。
    # 所有版式都放右下：分栏款不再塞进左侧深色块（那样深绿 logo 看不见）。
    tint = (247, 244, 236) if t["dark"] else None
    mark = logo_mark(54, tint=tint)
    img.paste(mark, (W - 60 - 54, H - 60 - 54), mark)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", choices=list(POOLS), default="workbuddy")
    ap.add_argument("--line1", required=True, help="主标题第一行（≤10字）")
    ap.add_argument("--line2", default="", help="第二行（可选）")
    ap.add_argument("--label", default=None)
    ap.add_argument("--badge", default=None)
    ap.add_argument("--theme", default=None, help="显式指定主题名（不传按日期轮换）")
    ap.add_argument("--seed", type=int, default=None, help="轮换种子（默认今天日期序号）")
    ap.add_argument("--no-logo", action="store_true", help="已废弃：logo 强制必放，传此参数也无效")
    ap.add_argument("--out", default="/tmp/wechat_cover.png")
    args = ap.parse_args()

    seed = args.seed if args.seed is not None else datetime.date.today().toordinal()
    t = pick_theme(args.style, seed, args.theme)
    img = render(t, args.line1, args.line2, args.label, args.badge, args.no_logo)  # no_logo 已被 render 忽略，logo 强制必放
    img.save(args.out)
    print(f"[OK] 封面已生成（{args.style} / 主题 {t['name']} / 版式 {t['layout']} / 底 {t['bg']}）: {args.out}")


if __name__ == "__main__":
    main()
