#!/usr/bin/env python3
"""书库取材器：EPUB 切块 + 轮转台账，供每日公众号 B 篇使用。

用法:
  python3 extract_epub.py --list                 # 列出书目与块数
  python3 extract_epub.py --next                # 取下一段素材（轮转，自动记台账）
  python3 extract_epub.py --book 3 --chunk 0    # 指定书与块（调试用）

输出 --next：书名 / 块序号 / 约 3000 字正文，写入 /tmp/book_material.txt 并打印元信息。
台账：references/book_ledger.json，记录 (book_index, chunk_index)，防止重复取材。
"""
import argparse, glob, html, json, os, re, zipfile

BOOK_DIR = os.environ.get("BOOK_DIR", os.path.expanduser("~/Books"))  # 放 epub 的目录
LEDGER = os.path.join(os.path.dirname(__file__), "..", "references", "book_ledger.json")
CHUNK_SIZE = 3000
OUT = os.environ.get("BOOK_MATERIAL_OUT", r"C:\Users\Administrator\AppData\Local\Temp\book_material.txt")

# 取材过滤词表
#   ① 传统文化正常表达（佛/因果/修行/风水/开悟 等）不拦，避免误伤。
#   ② 时政类内容零容忍——但具体词表不内置，按你所在平台的合规要求自行维护：
#      设置环境变量 SENSITIVE_WORDS 指向一个纯文本文件（每行一个词），脚本启动时载入。
#   ③ 宽泛经济/政策词（政策/法规/市场经济/改革开放 等）只作软提示，不拦截，避免误伤商业内容。
def _load_sensitive():
    path = os.environ.get("SENSITIVE_WORDS", "")
    if not path:
        for envp in (os.path.expanduser("~/.wechat-oa.env"),
                     os.path.expanduser("~/.workbuddy/wechat-oa.env")):
            if not os.path.isfile(envp):
                continue
            for line in open(envp, encoding="utf-8"):
                line = line.strip()
                if line.startswith("export "):
                    line = line[7:].strip()
                if line.startswith("SENSITIVE_WORDS="):
                    path = line.split("=", 1)[1].strip().strip('"\'')
                    break
            if path:
                break
    if path and os.path.isfile(os.path.expanduser(path)):
        with open(os.path.expanduser(path), encoding="utf-8") as f:
            return [w.strip() for w in f if w.strip()]
    print("[提示] 未配置 SENSITIVE_WORDS，仅使用内置通用违规词过滤；建议配置你自己的时政词表。")
    return []

# 内置通用违规词（各平台通用红线，不含时政类）
SENSITIVE = _load_sensitive() + [
    "传销", "赌博", "赌场", "洗钱", "诈骗", "色情", "枪支", "毒品",
]

# 宽泛经济/政策词：不再拦截，只作提示（避免误伤商业书正常内容）
SOFT_HINT = ["政策", "法规", "五年计划", "九五计划", "十五计划", "宏观调控",
             "国企改革", "体制改革", "计划经济", "市场经济", "改革开放",
             "中央", "计委", "国家计委", "上级指示", "红头文件", "计委"]

# 书库分两块：主库（原 8 本，索引 0-7 保持不变，老台账进度不丢）+ 故事库（story/ 子目录，索引 8-10）
# 🔴 排序必须稳定：主库在前、故事库在后，各自 sorted，保证老台账 (book_index, chunk_index) 全部有效。
STORY_SUBDIR = "story"
NEW_SUBDIR = "new"   # 新入库 md 素材目录（2026-12-22）

# 分类（索引以 books() 返回顺序为准）：
#   营销=客户/成交/销售/定价；其他=心性/关系/团队/修己；故事=人物史/哲学课/国学典故
MARKETING_BOOKS = [2, 4, 7]
OTHER_BOOKS = [0, 1, 3, 5, 6]
STORY_BOOKS = [8, 9, 10, 11, 13, 15, 17]   # 故事库三本 + 新入库故事/国学/哲学/历史（11/13/15/17）

# 🔴 多讲故事（用户 2026-12-15 定调"只有故事最打动人，以后多讲故事"）：
#    每 4 篇里 2 篇故事 + 1 篇营销 + 1 篇心性，故事占比从 0 提到 50%。
RHYTHM = ["story", "marketing", "story", "other"]

# 🔴 长期不合规书目**不参与自动轮转**（按索引，稳）：
#    《激荡与寻找》讲中国四十年产业史，改革开放/领导人/党政机构密集，
#    命中敏感词表一大片，按块过滤也不保险。按「时政一条都不放」原则整本排除自动轮转，
#    仅作人工素材：需要时用户点名，人工挑干净的人物故事再转述改写。
MANUAL_EXCLUDE = [9, 12, 14, 16]   # 9=激荡一部；12=毛选思维实战；14=激荡二部；16=看懂城市与宏观——时政/党史/宏观政策风险，仅人工
# 新书索引：11 刘德柱国学 / 12 毛选 / 13 阿星讲国学 / 14 激荡二部 / 15 王德峰哲学 / 16 看懂城市宏观 / 17 纪不住讲历史
MANUAL_ONLY = MANUAL_EXCLUDE  # 兼容旧引用

def clean(chunk):
    return not any(w in chunk for w in SENSITIVE)

def books():
    # 🔴 主库 8 本在前（索引 0-7 不变，老台账全有效），故事库 story/ 接在后面（索引 8-10）
    main = sorted(glob.glob(os.path.join(BOOK_DIR, "*.epub")))
    story = sorted(glob.glob(os.path.join(BOOK_DIR, STORY_SUBDIR, "*.epub")))
    new = sorted(glob.glob(os.path.join(BOOK_DIR, NEW_SUBDIR, "*.md")))
    return main + story + new

def extract(path):
    if path.lower().endswith(".md"):
        t = open(path, encoding="utf-8", errors="ignore").read()
        # 剥掉「整理说明」前言与「整理自抖音/B站…」来源交代（撞铁律 3）
        t = re.sub(r"^##\s*整理说明.*?(?=^#{1,2}\s)", " ", t, flags=re.S | re.M)
        t = re.sub(r"^>.*整理自.*$", "", t, flags=re.M)
        # 去 markdown 标题/引用标记，保留文字
        t = re.sub(r"^#{1,6}\s*", "", t, flags=re.M)
        t = re.sub(r"^>\s*", "", t, flags=re.M)
        return re.sub(r"\s+", " ", t).strip()
    z = zipfile.ZipFile(path)
    parts = []
    for n in sorted(x for x in z.namelist() if x.endswith((".html", ".xhtml", ".htm"))):
        raw = z.read(n).decode("utf-8", errors="ignore")
        t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
        t = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))).strip()
        # 🔴 剥掉「整理说明」前言：这类整理版书第 0 章是编译来源说明（"整理自抖音XX/源稿规模/转写"），
        #    混进素材会把来源交代带进文章，撞「第一视角原创」铁律。按书名特征跳过整章。
        if re.match(r"^整理说明", t) and ("整理自" in t[:600] or "转写" in t[:600] or "源稿" in t[:600]):
            continue
        if len(t) > 100:
            parts.append(t)
    return " ".join(parts)

def chunks(path):
    text = extract(path)
    return [text[i:i + CHUNK_SIZE] for i in range(0, len(text), CHUNK_SIZE)]

def load_ledger():
    if os.path.exists(LEDGER):
        return json.load(open(LEDGER, encoding="utf-8"))
    return {"cursor": {"book": 0, "chunk": 0}, "used": []}

def save_ledger(l):
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    json.dump(l, open(LEDGER, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--next", action="store_true")
    ap.add_argument("--book", type=int, default=None)
    ap.add_argument("--chunk", type=int, default=None)
    args = ap.parse_args()

    bs = books()
    if not bs:
        raise SystemExit(f"[FAIL] 书库为空或路径失效: {BOOK_DIR}")

    if args.list:
        for i, p in enumerate(bs):
            flag = " [仅人工·不自动轮转]" if i in MANUAL_EXCLUDE else ""
            print(f"[{i}] {os.path.basename(p)} | {len(chunks(p))} 块 | {len(extract(p))} 字{flag}")
        return

    l = load_ledger()
    bi, ci = args.book, args.chunk
    if bi is None:
        # 🔴 按 2 营销 : 1 其他 的节奏选类，类内跨书轮转取第一个合规未用块。
        #    rhythm_pos 记在台账，跨天连续；指定 --book 时不受节奏约束（调试用）。
        pos = l.get("rhythm_pos", 0) % len(RHYTHM)
        kind = RHYTHM[pos]
        pool = {"marketing": MARKETING_BOOKS, "other": OTHER_BOOKS, "story": STORY_BOOKS}.get(kind, OTHER_BOOKS)
        pool = [i for i in pool if i < len(bs) and i not in MANUAL_EXCLUDE]
        start = l["cursor"].get("book", 0) % len(bs)
        # 类内从 cursor 附近开始轮转，保证不同书交替
        order = sorted(pool, key=lambda b: (b - start) % len(bs))
        picked = None
        for cand in order:
            for idx, c in enumerate(chunks(bs[cand])):
                if clean(c) and f"{cand}:{idx}" not in l["used"]:
                    picked = (cand, idx)
                    break
            if picked:
                break
        if not picked:
            # 该类已取尽，允许跨类兜底，避免断稿
            for cand in range(len(bs)):
                if cand in order or cand in MANUAL_EXCLUDE:
                    continue
                for idx, c in enumerate(chunks(bs[cand])):
                    if clean(c) and f"{cand}:{idx}" not in l["used"]:
                        picked = (cand, idx)
                        break
                if picked:
                    break
        if not picked:
            raise SystemExit("[FAIL] 所有书目已取完或无合规素材块，请补充书库")
        bi, ci = picked
    bi %= len(bs)
    cs = chunks(bs[bi])
    ci = min(ci or 0, len(cs) - 1)
    material = cs[ci]

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(material)
    print(f"BOOK: {os.path.basename(bs[bi])}")
    print(f"CHUNK: {ci}/{len(cs) - 1} | {len(material)} 字")
    print(f"OUT: {OUT}")

    if args.next:
        key = f"{bi}:{ci}"
        if key not in l["used"]:
            l["used"].append(key)
        # 推进节奏与游标
        pos = l.get("rhythm_pos", 0)
        cur_kind = RHYTHM[pos % len(RHYTHM)]
        l["rhythm_pos"] = (pos + 1) % len(RHYTHM)
        l["cursor"] = {"book": (bi + 1) % len(bs), "chunk": 0}
        save_ledger(l)
        nxt = RHYTHM[l["rhythm_pos"]]
        label = {"marketing": "营销", "other": "心性", "story": "故事"}
        kind_cn = label.get(cur_kind, cur_kind)
        nxt_cn = label.get(nxt, nxt)
        print(f"LEDGER: 已记录 {key} | 本篇【{kind_cn}】| 下一篇【{nxt_cn}】| 下次取 书{(bi + 1) % len(bs)}")

if __name__ == "__main__":
    main()
