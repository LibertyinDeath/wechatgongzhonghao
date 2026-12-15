import os
#!/usr/bin/env python3
"""圆圭绿 · 长篇历史故事贴图生成器（多页连环画式）
用法:
  python3 make_story_series.py --spec /path/spec.json --outdir /path/outdir
spec.json 结构:
{
  "title": "烛影斧声", "subtitle": "宋太祖暴毙之谜",
  "series": "历史故事", "date": "2026.11.14",
  "footer": "关注我·一起进步",
  "pages": [
    {"kind": "cover", "hook": "雪夜，皇帝请弟弟喝酒。第二天，皇帝死了，弟弟坐上了龙椅。"},
    {"kind": "body",  "text": "……200字左右……"},
    {"kind": "end",   "text": "……", "highlight": "历史从不缺答案，缺的是敢把答案写下来的人。"}
  ]
}
配色/品牌与观点贴图(make_quote_card.py)完全一致。
"""
import argparse, json, os, re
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
GHOST = "#C9C0AC"

F_BOLD = "/System/Library/Fonts/STHeiti Medium.ttc"
F_REG = "/System/Library/Fonts/Hiragino Sans GB.ttc"
# 宋体（用户 2026-11-14 定：正文用宋体）Songti.ttc face: 0=SC Black 1=SC Bold 6=SC Regular
F_SONG = "/System/Library/Fonts/Supplemental/Songti.ttc"
SONG_SC_BOLD = 1
SONG_SC_BLACK = 0


def song_font(size, weight=SONG_SC_BOLD):
    try:
        return ImageFont.truetype(F_SONG, size, index=weight)
    except Exception:
        return font(size, bold=True)


def font(size, bold=False):
    for p in ([F_BOLD] if bold else [F_REG, F_BOLD]):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def fit_font(text, max_w, base, bold=True, song=False):
    """按行宽自动缩字号，保证不溢出"""
    size = base
    while size > 34:
        f = song_font(size, SONG_SC_BOLD) if song else font(size, bold)
        if ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f) <= max_w:
            return f, size
        size -= 2
    return (song_font(34, SONG_SC_BOLD) if song else font(34, bold)), 34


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


def wrap(text, max_chars):
    """按句读切块 + DP 求最少行数打包（行宽 ≤ max_chars 个全角字）"""
    text = re.sub(r"\s+", "", text)
    sentences = re.split(r"(?<=[。！？；：])", text)
    chunks = []
    for sent in sentences:
        sent = sent.strip()
        if not sent:
            continue
        subs = re.split(r"(?<=[，、])", sent)
        cur = ""
        for s in subs:
            if len(cur) + len(s) <= max_chars:
                cur += s
            else:
                if cur:
                    chunks.append(cur)
                while len(s) > max_chars:
                    chunks.append(s[:max_chars])
                    s = s[max_chars:]
                cur = s
        if cur:
            chunks.append(cur)
    # DP：dp[i] = 从块 i 开始的最少行数
    n = len(chunks)
    if n == 0:
        return []
    INF = float("inf")
    dp = [INF] * (n + 1)
    nxt = [None] * (n + 1)
    dp[n] = 0
    for i in range(n - 1, -1, -1):
        total, j, best, bestj = 0, i, INF, None
        while j < n:
            total += len(chunks[j])
            if total > max_chars:
                break
            if 1 + dp[j + 1] < best:
                best = 1 + dp[j + 1]
                bestj = j + 1
            j += 1
        dp[i] = best
        nxt[i] = bestj
    lines, i = [], 0
    while i < n:
        j = nxt[i]
        lines.append("".join(chunks[i:j]))
        i = j
    # 避头点：行首标点挂回上一行尾（渲染端有按行缩号兜底，不会溢出）
    PUNCT_HEADS = "。！？；：，、"
    fixed = []
    for l in lines:
        if l and l[0] in PUNCT_HEADS and fixed:
            fixed[-1] += l[0]
            rest = l[1:]
            if rest:
                fixed.append(rest)
        elif l:
            fixed.append(l)
    return fixed


def header(img, d, spec, dark=False, idx=0, total=0):
    """顶部条 + 品牌栏（所有页型通用）"""
    fg = CREAM if dark else DARK
    sub = LIGHT_TEAL if dark else TEAL
    rule = "#2C6A6C" if dark else LIGHT_TEAL
    d.rectangle([0, 0, W, 12], fill=LIME if dark else TEAL)
    d.rectangle([M, 92, M + 72, 98], fill=ACCENT)
    logo = logo_mark(64, tint=(245, 241, 232) if dark else None)
    img.paste(logo, (M, 118), logo)
    d.text((M + 84, 124), "圆圭咨询", font=font(34, True), fill=fg)
    d.text((M + 84, 166), "YUAN GUI · HISTORY SERIES", font=font(20), fill=sub)
    right = f"{spec.get('series', '历史故事')}  ·  {spec.get('date', '')}"
    d.text((W - M - d.textlength(right, font=font(24, True)), 138),
           right, font=font(24, True), fill=sub)
    d.line([(M, 226), (W - M, 226)], fill=rule, width=2)
    return fg, sub, rule


def footer(img, d, spec, idx, total, dark=False):
    sub = LIGHT_TEAL if dark else TEAL
    rule = "#2C6A6C" if dark else LIGHT_TEAL
    d.line([(M, 1308), (W - M, 1308)], fill=rule, width=2)
    d.text((M, 1336), spec.get("footer", "圆圭咨询"), font=font(24, True), fill=sub)
    pg = f"{idx} / {total}"
    d.text((W - M - d.textlength(pg, font=font(24, True)), 1336), pg,
           font=font(24, True), fill=sub)


def page_cover(img, d, spec, page, idx, total):
    """极简质感封面（V11）：细双线框 + 大留白 + 宋体大字居中，元素做减法"""
    rule = "#2C6A6C"
    # 细双线框，精装书气质
    d.rectangle([28, 28, W - 28, H - 28], outline=rule, width=2)
    d.rectangle([42, 42, W - 42, H - 42], outline=rule, width=1)

    # 顶部品牌（框内左上，小而不抢）：logo 在前 + 圆圭咨询
    logo = logo_mark(36, tint=(245, 241, 232))
    f_brand = font(24, True)
    img.paste(logo, (72, 66), logo)
    d.text((72 + 36 + 12, 72), "圆圭咨询", font=f_brand, fill=LIGHT_TEAL)

    # 顶部系列标签（框内右上）
    series = spec.get("series", "历史故事")
    d.text((W - 72 - d.textlength(series, font=font(24, True)), 72),
           series, font=font(24, True), fill=LIGHT_TEAL)

    # 中央主标题：宋体特黑大字，能缩则缩保证不溢出
    y = 320
    f_title, _ = fit_font(spec["title"], W - 200, 150, song=True)
    f_title = song_font(f_title.size, SONG_SC_BLACK)
    tw = d.textlength(spec["title"], font=f_title)
    d.text(((W - tw) // 2, y), spec["title"], font=f_title, fill=CREAM)
    y += int(f_title.size * 1.25)

    # 副题：宋体粗体，青绿
    f_sub = song_font(46, SONG_SC_BOLD)
    tw = d.textlength(spec["subtitle"], font=f_sub)
    d.text(((W - tw) // 2, y), spec["subtitle"], font=f_sub, fill=LIME)
    y += 46 + 56

    # 短分隔线
    d.line([(W // 2 - 56, y), (W // 2 + 56, y)], fill=ACCENT, width=3)
    y += 72

    # 炸场句：宋体，居中，疏朗行距
    lines = wrap(page["hook"], 14)
    base, gap = 54, 46
    f_hook = song_font(base, SONG_SC_BOLD)
    for t in lines:
        tw = d.textlength(t, font=f_hook)
        d.text(((W - tw) // 2, y), t, font=f_hook, fill=CREAM)
        y += base + gap

    # 底部：页数提示收尾（阅读引导语已去掉，显 low）
    note = page.get("note", spec.get("note", "一桩悬案 · 全%d页读完" % total))
    f_n = font(30, True)
    tw = d.textlength(note, font=f_n)
    d.text(((W - tw) // 2, 1210), note, font=f_n, fill=LIGHT_TEAL)


def page_body(img, d, spec, page, idx, total, end=False):
    """紧凑正文页（V9 定稿）：米白底+黑色宋体正文，极简顶栏+极简底栏"""
    fg = INK         # 正文黑色（用户定）
    brand = TEAL     # 标题/品牌/页码保持品牌深绿
    rule = LIGHT_TEAL
    dim = LIGHT_TEAL  # 未激活进度格

    # 极简顶栏：顶部细条 + 左侧章节标题 + 右上角品牌（logo + 圆圭咨询）
    MX = 52  # 正文页统一边距，比封面略窄，换取更大正文空间
    d.rectangle([0, 0, W, 10], fill=TEAL)
    title_line = f"{spec['title']} · {spec['subtitle']}"
    d.text((MX, 46), title_line, font=font(34, True), fill=brand)
    # 右上角品牌：logo 在前（左），「圆圭咨询」在后（右）
    f_brand = font(26, True)
    bw = d.textlength("圆圭咨询", font=f_brand)
    logo_sz = 36
    d.text((W - MX - bw, 56), "圆圭咨询", font=f_brand, fill=brand)
    logo = logo_mark(logo_sz)
    img.paste(logo, (int(W - MX - bw - 12 - logo_sz), 50), logo)
    d.line([(MX, 112), (W - MX, 112)], fill=rule, width=2)

    # 正文自适应：每页用「能塞下的最大字号」重排，剩余空间拉伸行距铺满到底
    hl = page.get("highlight", "")
    body_text = page.get("text", "")
    max_w = W - 2 * MX - 10
    top, bottom = 172, 1300
    avail = bottom - top

    def need(b, g, bl, hll):
        return len(bl) * (b + g) + len(hll) * (int(b * 1.35) + g)

    best = None
    for base in range(64, 39, -2):  # 从大到小试，取第一个塞得下的
        mc = max(12, int(max_w // base))
        bl = wrap(body_text, mc)
        hll = wrap(hl, max(12, mc - 1)) if hl else []
        g = max(26, round(base * 0.66))
        if need(base, g, bl, hll) <= avail:
            best = (base, g, bl, hll)
            break
    if best is None:
        raise SystemExit(f"[FAIL] 第{idx}页文字过多，画布塞不下，请删减字数")
    base, gap, body_lines, hl_lines = best

    # 剩余空间均匀摊进行距（每行步进都含 gap，故按 n 摊；上限半字号，避免稀稀拉拉）
    slack = avail - need(base, gap, body_lines, hl_lines)
    n_lines = len(body_lines) + len(hl_lines)
    if slack > 0 and n_lines > 1:
        gap += min(slack // n_lines, base // 2)

    y = top
    hl_start = len(body_lines) + 1
    for i, t in enumerate(body_lines + hl_lines, 1):
        is_hl = (hl and i >= hl_start)
        if is_hl:
            f = song_font(min(78, base + 10), SONG_SC_BLACK)
            tw = d.textlength(t, font=f)
            d.rectangle([MX - 12, y + 8, MX + tw + 16, y + int(base * 1.35)], fill=LIME)
            d.text((MX, y), t, font=f, fill=INK)
            y += int(base * 1.35) + gap
        else:
            f = song_font(base)  # 正文宋体（用户定稿）
            if d.textlength(t, font=f) > max_w:  # 个别行兜底缩号
                f, _ = fit_font(t, max_w, base, song=True)
            d.text((MX, y), t, font=f, fill=fg)
            y += base + gap
        if y > bottom + 4:
            raise SystemExit(f"[FAIL] 第{idx}页文字超出画布 y={y}，请删减字数")

    # 极简底栏：进度条（居中、缩小）+ 页码（居中更小字），贴住画布底缘
    seg_w, seg_gap, seg_h = 20, 7, 7
    total_w = total * seg_w + (total - 1) * seg_gap
    x0 = (W - total_w) // 2
    py = 1338
    for i in range(total):
        x = x0 + i * (seg_w + seg_gap)
        color = ACCENT if i == idx - 1 else dim
        d.rectangle([x, py, x + seg_w, py + seg_h], fill=color)
    pg = f"{idx} / {total}"
    f_pg = font(22, True)
    d.text(((W - d.textlength(pg, font=f_pg)) // 2, py + 16), pg,
           font=f_pg, fill=brand)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--only", default="", help="只生成指定页，逗号分隔，如 2 或 1,3,12")
    args = ap.parse_args()

    spec = json.load(open(args.spec, encoding="utf-8"))
    total = len(spec["pages"])
    os.makedirs(args.outdir, exist_ok=True)
    only = {int(n) for n in args.only.split(",") if n.strip()} if args.only else None

    for idx, page in enumerate(spec["pages"], 1):
        if only and idx not in only:
            continue
        img = Image.new("RGB", (W, H), DARK if page["kind"] == "cover" else CREAM)
        d = ImageDraw.Draw(img)
        if page["kind"] == "cover":
            page_cover(img, d, spec, page, idx, total)  # 封面自带底部元素，不叠加大 footer
        else:
            # 紧凑正文页自带极简底栏（页码+进度条），不再叠加大 footer
            page_body(img, d, spec, page, idx, total, end=(page["kind"] == "end"))
        out = os.path.join(args.outdir, f"story-{idx:02d}.png")
        img.save(out)
        print("[OK]", out)


if __name__ == "__main__":
    main()
