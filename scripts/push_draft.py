#!/usr/bin/env python3
"""圆圭咨询公众号草稿推送（端到端）
用法:
  python3 push_draft.py --title "标题" --digest "摘要" --html /path/to/article.html \
      [--cover /path/to/cover.png] [--author 圆圭咨询]

流程: 读凭据 → 获取 access_token → 上传封面(可选) → 创建草稿 → 输出 media_id
凭据来源: ~/.wechat-oa.env 或 --env 指定（KEY=VALUE 格式）
"""
import argparse, json, os, sys, time, urllib.request, urllib.parse

ENV_FILE = os.path.expanduser("~/.workbuddy/wechat-oa.env")

def load_env(path=None):
    env = {}
    with open(os.path.expanduser(path) if path else ENV_FILE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                k = k.strip().replace("export ", "").replace("export", "")
                env[k.strip()] = v.strip().strip('"')
    return env

def api(url, data=None):
    # ensure_ascii=False 必须：默认 True 会把中文转成 \uXXXX，微信按字面存储/计数
    body = json.dumps(data, ensure_ascii=False).encode("utf-8") if data else None
    req = urllib.request.Request(url, data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

def upload_image(token, path):
    boundary = "----YuanguiBoundary7d1"
    with open(path, "rb") as f:
        content = f.read()
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"media\"; "
            f"filename=\"{os.path.basename(path)}\"\r\n"
            "Content-Type: image/png\r\n\r\n").encode() + content + f"\r\n--{boundary}--\r\n".encode()
    url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={token}&type=image"
    req = urllib.request.Request(url, data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--title", required=True)
    ap.add_argument("--digest", required=True)
    ap.add_argument("--html", required=True)
    ap.add_argument("--cover", default=None)
    ap.add_argument("--author", default=None)
    ap.add_argument("--env", default=None,
                    help="凭据文件路径，默认 ~/.workbuddy/wechat-oa.env（订阅号）；服务号传 ~/.workbuddy/wechat-oa-service.env")
    args = ap.parse_args()

    env = load_env(args.env)
    appid, secret = env["WECHAT_APPID"], env["WECHAT_SECRET"]
    author = args.author or env.get("WECHAT_AUTHOR", "朱宝")   # 订阅号文章作者默认朱宝（不是服务号名，2026-12-22 定）

    # 标题字节校验（微信上限 64 字节）
    title_bytes = len(args.title.encode("utf-8"))
    if title_bytes > 64:
        sys.exit(f"[FAIL] 标题 {title_bytes} 字节超限（上限 64），请缩短标题")

    # 作者字节校验（实测上限 4 汉字/12 字节，超限报 45110；前提：ensure_ascii=False）
    author_bytes = len(author.encode("utf-8"))
    if author_bytes > 12:
        sys.exit(f"[FAIL] 作者「{author}」{author_bytes} 字节超限（上限 12 字节 = 4 个汉字）")

    # 摘要长度校验（实测上限约 54 字符，超限报 45004）
    if len(args.digest) > 54:
        sys.exit(f"[FAIL] 摘要 {len(args.digest)} 字符超限（上限约 54），请精简")

    # 封面必填（thumb 为空会报 40007）
    if not args.cover or not os.path.exists(args.cover):
        sys.exit("[FAIL] 封面必填（无封面草稿会被 40007 拒绝），先用 make_cover.py 生成")

    # 1. token
    tok = api(f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={appid}&secret={secret}")
    if "access_token" not in tok:
        sys.exit(f"[FAIL] 获取 token 失败: {tok}（errcode 40164 = IP 白名单变更，需重新查出口 IP）")
    token = tok["access_token"]

    # 2. 封面（可选）
    thumb = ""
    if args.cover and os.path.exists(args.cover):
        up = upload_image(token, args.cover)
        if "media_id" in up:
            thumb = up["media_id"]
            print(f"[OK] 封面已上传: {thumb[:20]}...")
        else:
            print(f"[WARN] 封面上传失败（草稿将无封面）: {up}")

    # 3. 草稿
    html = open(args.html, encoding="utf-8").read()
    payload = {"articles": [{
        "title": args.title, "author": author, "digest": args.digest,
        "content": html, "thumb_media_id": thumb,
        "need_open_comment": 1, "only_fans_can_comment": 0}]}
    dr = api(f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={token}", payload)
    if "media_id" in dr:
        print(f"[OK] 草稿创建成功 media_id: {dr['media_id']}")
        print(f"[GO] 后台查看: https://mp.weixin.qq.com → 内容管理 → 草稿箱")
    else:
        sys.exit(f"[FAIL] 草稿创建失败: {dr}")

if __name__ == "__main__":
    main()
