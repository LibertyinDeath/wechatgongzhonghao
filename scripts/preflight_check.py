# -*- coding: utf-8 -*-
"""
发布前机检：推草稿前扫一遍 HTML，命中硬伤就退出码 1 拦截。
用法：python preflight_check.py --html <文章HTML路径>
检查项：占位符 / 来源交代 / 身份条 / 文末落款 / 字数 / 配图 / 错误号名 / 指责语气 / 按号校验引导关注语（传 --account）。
"""
import argparse
import re
import sys


# 每条：(检查名, 正则, 说明)。命中即拦截。
BLOCK_PATTERNS = [
    ("占位符", r"我是作者|作者的路|作者的AI进阶|作者：|作者:|<你的名字>|<你的行业>|待填写|请填写|占位符|XXX路",
     "身份条/落款还是占位写法，必须换成「我是朱宝」"),
    ("来源交代", r"原文摘抄|照抄给你|照抄如下|摘自|节选自|编译自|素材整理自|据某书|据某课程|下面这段话来自|原文这几条|来源于",
     "出现来源交代/编辑旁白，违反第一视角铁律"),
    ("落款串号", r"海外\s*AI\s*前沿编译|遇见宝总|遇见财富|作者的AI进阶之路",
     "文末落款不是朱宝统一款，串到别的落款了"),
    ("错误号名", r"圆圭\s*Ai\s*落地|YUAN\s*GUI\s*[·•]\s*AI\s*LANDING",
     "两个号都不叫「圆圭Ai落地」，引导关注语必须按号写「朱宝为学日益」或「圆圭咨询」"),
    ("指责语气", r"你不是[^，。！？]{0,10}[，,]?\s*是|人最怕|最怕的是|别再|错在你|都怪你|醒醒吧|扎心",
     "不要有指责/判定读者的语气，改用「我也曾 / 我见过 / 我们一起」的正向表达"),
]

# 身份条：必须出现「我是朱宝」（允许中间有空格）
IDENTITY_OK = re.compile(r"我是\s*朱宝")
IDENTITY_BAD = re.compile(r"我是\s*作者|<你的名字>|作者：|作者:")

# 文末引导语：必须含「朱宝的进阶之路」或「关注我·一起进步」之一
FOOTER_OK = re.compile(r"朱宝的进阶之路|关注我\s*[·•]\s*一起进步")

# 时政硬红线词（命中即拦，人工还要再扫一遍语境）
POLITICAL = re.compile(
    r"毛泽东|习近平|蒋介石|国民党|共产党|党中央|国务院|人大|政协|台独|港独|"
    r"中共中央|外交部|国防部|台湾独立|西藏独立|新疆独立"
)


def strip_tags(html: str) -> str:
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", "", text)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", required=True)
    ap.add_argument("--account", choices=["sub", "service"], default="",
                    help="sub=订阅号朱宝为学日益，service=服务号圆圭咨询；传了就校验文末引导语的号名")
    ap.add_argument("--min-words", type=int, default=1800,
                    help="中文字数下限（默认 1800；服务号商业观察短评可传 1200）")
    args = ap.parse_args()

    try:
        with open(args.html, encoding="utf-8") as f:
            html = f.read()
    except Exception as e:
        print("机检失败：读不到 HTML ——", e)
        sys.exit(2)

    text = strip_tags(html)
    problems = []

    # 1/2/3 占位符 + 来源交代 + 落款串号
    for name, pat, tip in BLOCK_PATTERNS:
        for m in re.finditer(pat, html):
            problems.append(f"[{name}] 命中「{m.group()}」——{tip}")

    # 4 身份条
    if not IDENTITY_OK.search(html):
        problems.append("[身份条] 全文没找到「我是朱宝」，身份条缺失或还是占位")
    if IDENTITY_BAD.search(html):
        problems.append("[身份条] 出现「我是作者 / 作者：」等占位，必须改「我是朱宝」")

    # 5 文末落款
    if not FOOTER_OK.search(html):
        problems.append("[文末落款] 没找到「朱宝的进阶之路」或「关注我·一起进步」")

    # 6 字数（中文字符数）
    cn = len(re.findall(r"[\u4e00-\u9fff]", text))
    if cn < args.min_words:
        problems.append(f"[字数] 中文字符数 {cn}，不足 {args.min_words}，需补自己的案例展开")

    # 7 引导关注语的号名（按号校验，只校验中文号名）
    if args.account:
        want = "朱宝为学日益" if args.account == "sub" else "圆圭咨询"
        guides = re.findall(r"点击上方蓝字[^\n<]{0,40}", html)
        if not guides:
            problems.append("[引导关注语] 没找到「点击上方蓝字…」，文末引导框缺失")
        for g in guides:
            if want not in g:
                problems.append(f"[引导关注语] 本号应写「{want}」，实际写成「{g}」")

    # 8 配图
    imgs = len(re.findall(r"<img\b", html, flags=re.I))
    if imgs < 2:
        problems.append(f"[配图] 正文 <img> 只有 {imgs} 张，至少 2 张（不含封面）")

    # 9 时政（命中即拦）
    for m in POLITICAL.finditer(text):
        problems.append(f"[时政红线] 命中「{m.group()}」——时政内容一条都不放，人工再核语境")

    # 10 标点卫生：正文（去标签后）不得出现半角问号 / ASCII 直引号
    if "?" in text:
        problems.append("[标点] 正文出现半角问号 ?——分隔符请用中点「·」，中文问句请用全角「？」")
    if '"' in text:
        problems.append('[标点] 正文出现 ASCII 直引号 "，请改成中文弯引号“”')

    # 落款重复检测
    if len(FOOTER_OK.findall(html)) > 2:
        problems.append("[文末重复] 引导语重复出现超过 2 次，删掉重复的")

    if problems:
        print("=" * 50)
        print("机检未通过，禁止推送。共 %d 项问题：" % len(problems))
        for p in problems:
            print("  -", p)
        print("=" * 50)
        sys.exit(1)
    else:
        print(f"机检通过：中文 {cn} 字，配图 {imgs} 张，身份条/落款/合规均正常。")
        sys.exit(0)


if __name__ == "__main__":
    main()
