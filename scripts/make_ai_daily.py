import os
#!/usr/bin/env python3
"""圆圭 今日商业观察 · 每日 6 张竖版贴图生成器
用法:
  python3 make_ai_daily.py --out /path/to/dir [--date 2026.11.11] [--data news.json]
不传 --data 时用脚本内置的 TODAY 示例数据（仅版式样例，正式发布必须传 --data）。
配色：圆圭主色绿 #006669 深版 #0A3D40 + 米白 #F5F1E8，橘红/黄绿少量点睛。
"""
import argparse, json, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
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
PALE_TEAL = "#DCEAE6"
ACCENT = "#E2623B"
LIME = "#D9E86B"
INK = "#1A2424"

F_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
F_REG = r"C:\Windows\Fonts\msyh.ttc"

def font(size, bold=False):
    win_bold = [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\simhei.ttf"]
    win_reg = [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\Deng.ttf"]
    mac_bold = ["/System/Library/Fonts/STHeiti Medium.ttc"]
    mac_reg = ["/System/Library/Fonts/Hiragino Sans GB.ttc", "/System/Library/Fonts/STHeiti Medium.ttc"]
    for p in ((win_bold + mac_bold) if bold else (win_reg + mac_reg)):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()

def logo_mark(size=58, tint=None):
    """裁圆形圭标，去米白底；tint 给定时把线条染成指定颜色（深底页用）。"""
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

TODAY = [
    dict(topic="GEMINI-4-CARBON", title=["Google 把最强模型", "摆上了货架"],
         sub=["Carbon 正式开放给开发者与企业，", "11 月 30 日价格翻一倍。"],
         main_label="今日发布", main_big="No.1", main_title="Gemini 4 Carbon",
         main_desc=["CursorBench 4.0 排名第一，", "单任务成本不到次优模型一半。"],
         s1_label="定价窗口", s1_big="$2→$4", s1_desc="每百万输入 token，11/30 起",
         s2_label="模型分工", s2_big="双线", s2_desc="难题用 Carbon，日常用 Argon",
         tags=["旗舰模型", "智能体", "成本"], quote=["模型越来越强，", "先比的是每件事花多少钱。"]),
    dict(topic="ANTHROPIC-IPO", title=["写模型的人", "要去敲钟了"],
         sub=["Anthropic 启动 IPO 路演，", "拟定价 70–78 美元一股。"],
         main_label="今日资本", main_big="$70–78", main_title="Anthropic 提交上市",
         main_desc=["拟在纳斯达克挂牌，", "代码「ANT」。"],
         s1_label="控制权", s1_big="51.1%", s1_desc="七位创始人仍握多数投票权",
         s2_label="创始人身家", s2_big="$250M", s2_desc="每人拟出售约 2.5 亿美元股票",
         tags=["IPO", "资本", "治理"], quote=["钱从公开市场来，", "决定权还留在创始人手里。"]),
    dict(topic="BUSINESS-HUB", title=["ChatGPT 里", "开始长出公司"],
         sub=["企业可认领自己的主页，", "符合条件者能挂一个专属 Agent。"],
         main_label="今日产品", main_big="Beta", main_title="Businesses in ChatGPT",
         main_desc=["企业主页 + 聚合洞察 + 专属 Agent，", "美国电商与在线服务先行。"],
         s1_label="入口", s1_big="对话内", s1_desc="用户聊着天就能碰到企业",
         s2_label="首批对象", s2_big="美国", s2_desc="电商与在线服务先开",
         tags=["企业主页", "Agent", "流量入口"], quote=["三家都在抢的，", "是你一天盯得最久的那块屏。"]),
    dict(topic="GEMINI-ROBOTICS-2.5", title=["机器人进车间", "差最后 4 分"],
         sub=["DeepMind 新模型在奔驰产线，", "零件配套任务做到 96% 成功率。"],
         main_label="今日产线", main_big="96%", main_title="Gemini Robotics 2.5",
         main_desc=["视觉-语言-动作模型，", "奔驰工厂概念验证。"],
         s1_label="还差", s1_big="4 分", s1_desc="从 96% 到产线可用是陡坡",
         s2_label="定位", s2_big="VLA", s2_desc="一个模型看、想、动手",
         tags=["具身智能", "制造", "落地"], quote=["Demo 到量产之间，", "隔着最难的 4 个百分点。"]),
    dict(topic="H3-IMAGE", title=["4K 一张图", "不到 10 秒"],
         sub=["MiniMax 开源 H3-Image，", "图像生成与编辑权重一起放出来。"],
         main_label="今日开源", main_big="<10s", main_title="MiniMax H3-Image",
         main_desc=["基于 H3，可生成与编辑 4K 图像，", "权重开放。"],
         s1_label="速度", s1_big="4K", s1_desc="单张出图控制在十秒内",
         s2_label="开放", s2_big="权重", s2_desc="生成与编辑同一套模型",
         tags=["开源", "图像", "速度"], quote=["开源追的不是跑分，", "是谁能先把它用起来。"]),
    dict(topic="ALPHAPROOF-CODE", title=["AI 用四周", "证了一道密码题"],
         sub=["DeepMind 让模型做形式化证明，", "覆盖 Signal 协议的部分关键保证。"],
         main_label="今日研究", main_big="4 周", main_title="AlphaProof Code",
         main_desc=["数学证明 Signal 协议部分密码学保证，", "未覆盖整个应用。"],
         s1_label="边界", s1_big="部分", s1_desc="不是「整个 App 都被证明」",
         s2_label="方法", s2_big="形式化", s2_desc="用数学而不是测试去确认",
         tags=["AI 研究", "安全", "形式化"], quote=["AI 会做题不稀奇，", "会写证明才刚开始。"]),
]

def draw_card(d, idx, item, dark, date):
    bg = DARK if dark else CREAM
    fg = CREAM if dark else INK
    sub = "#A9C4C2" if dark else "#6B7370"
    line = "#2E5A5C" if dark else "#C9CFC7"
    num_c = LIME if dark else ACCENT
    card_bg = CREAM if dark else DARK
    card_fg = INK if dark else CREAM
    big_c = ACCENT if dark else LIME
    logo_tint = (245, 241, 232) if dark else None

    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)

    # 顶栏：logo 圆标 + 品牌名 + 英文栏目标
    mark = logo_mark(58, logo_tint)
    img.paste(mark, (M, 72), mark)
    d.text((M + 76, 80), "圆圭咨询·今日商业观察", font=font(34, True), fill=fg)
    eng = "BUSINESS WATCH DAILY · 2026"
    d.text((W - M - d.textlength(eng, font=font(24)), 90), eng, font=font(24), fill=sub)
    d.line([(M, 152), (W - M, 152)], fill=line, width=2)

    # 编号
    d.text((M, 200), f"{idx:02d} / {item['topic']}", font=font(26, True), fill=num_c)

    # 大标题两行
    d.multiline_text((M, 280), "\n".join(item["title"]), font=font(92, True), fill=fg, spacing=14)
    d.line([(M, 540), (W - M, 540)], fill=line, width=2)
    d.multiline_text((M, 578), "\n".join(item["sub"]), font=font(34), fill=sub, spacing=12)

    # 主卡
    d.rounded_rectangle([(M, 720), (W - M, 1020)], radius=26, fill=card_bg)
    d.text((M + 36, 752), item["main_label"], font=font(24, True), fill=card_fg)
    d.text((M + 36, 800), item["main_big"], font=font(104, True), fill=big_c)
    d.text((M + 400, 800), item["main_title"], font=font(40, True), fill=card_fg)
    d.multiline_text((M + 400, 866), "\n".join(item["main_desc"]), font=font(28), fill=card_fg, spacing=12)

    # 双小卡
    gap = 20
    cw = (W - 2 * M - gap) // 2
    for k, (x, fill, lab, big, desc) in enumerate([
        (M, LIGHT_TEAL, item["s1_label"], item["s1_big"], item["s1_desc"]),
        (M + cw + gap, PALE_TEAL, item["s2_label"], item["s2_big"], item["s2_desc"]),
    ]):
        d.rounded_rectangle([(x, 1050), (x + cw, 1305)], radius=22, fill=fill)
        d.text((x + 30, 1075), lab, font=font(24, True), fill=INK)
        d.text((x + 30, 1122), big, font=font(70, True), fill=INK)
        d.text((x + 30, 1218), desc, font=font(23), fill=INK)

    # 胶囊标签
    tag_font = font(26, True)
    widths = [d.textlength(t, font=tag_font) + 44 for t in item["tags"]]
    total = sum(widths) + 22 * (len(widths) - 1)
    tx = (W - total) / 2
    for t, tw, tc in zip(item["tags"], widths, [LIME, LIGHT_TEAL, PALE_TEAL]):
        d.rounded_rectangle([(tx, 1360), (tx + tw, 1422)], radius=31, fill=tc)
        d.text((tx + 22, 1376), t, font=tag_font, fill=INK)
        tx += tw + 22

    # 金句
    d.multiline_text((M, 1500), "\n".join(item["quote"]), font=font(42, True), fill=fg, spacing=14)

    # 页脚
    d.line([(M, 1745), (W - M, 1745)], fill=line, width=2)
    d.text((M, 1782), f"圆圭咨询 / {item['topic']}", font=font(25, True), fill=fg)
    page = f"{idx:02d} / 06"
    d.text((W - M - d.textlength(page, font=font(25, True)), 1782), page, font=font(25, True), fill=fg)
    return img

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--date", default="2026.11.11")
    ap.add_argument("--data", default=None)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    data = json.load(open(args.data, encoding="utf-8")) if args.data else TODAY
    paths = []
    for i, item in enumerate(data, 1):
        img = draw_card(None, i, item, dark=(i % 2 == 0), date=args.date)
        p = os.path.join(args.out, f"圆圭今日商业观察-{args.date.replace('.', '')}-{i:02d}.png")
        img.save(p)
        paths.append(p)
        print("[OK]", p)
    print("共", len(paths), "张")

if __name__ == "__main__":
    main()
