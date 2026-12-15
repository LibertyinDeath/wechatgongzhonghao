#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""圆圭公众号·正文配图上传（微信正文专用接口 media/uploadimg）

⚠️ 正文配图必须用本脚本上传，不能用 push_draft.py 里的 material/add_material。
   后者是永久素材接口，拿到的 URL 放进正文 HTML 里，微信文章里会不显示图片！
   本脚本用微信正文专用接口 media/uploadimg，返回的 URL 带 from=appmsg，正文可正常显示。

用法:
  python upload_body_img.py --env C:/Users/Administrator/.workbuddy/wechat-oa.env \
      --images "C:/.../fig0.png" "C:/.../fig1.png"
  # 可传多个文件；每个打印一行 JSON: {"file":..., "url":...}

拿到的 url 直接写进正文 <img src="...">（用 http 即可，微信保存时会自动转 https）。
"""
import argparse, json, os, sys, uuid, urllib.request

def load_env(path):
    env = {}
    with open(os.path.expanduser(path), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip().replace("export ", "")] = v.strip().strip('"')
    return env

def api(url, data=None):
    body = json.dumps(data, ensure_ascii=False).encode("utf-8") if data is not None else None
    req = urllib.request.Request(url, data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

def upload_body_image(token, path):
    """用 media/uploadimg 上传正文图片，返回 {'url': ...}"""
    url = f"https://api.weixin.qq.com/cgi-bin/media/uploadimg?access_token={token}"
    boundary = "----YuanguiBody" + uuid.uuid4().hex
    ext = os.path.splitext(path)[1].lower()
    ctype = "image/jpeg" if ext in (".jpg", ".jpeg") else "image/png"
    with open(path, "rb") as f:
        content = f.read()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="media"; filename="{os.path.basename(path)}"\r\n'
        f"Content-Type: {ctype}\r\n\r\n"
    ).encode() + content + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        url, data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", required=True, help="凭据文件路径")
    ap.add_argument("--images", nargs="+", required=True, help="要上传的图片文件（可多个）")
    args = ap.parse_args()

    env = load_env(args.env)
    tok = api(
        "https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential"
        f"&appid={env['WECHAT_APPID']}&secret={env['WECHAT_SECRET']}"
    )["access_token"]

    for p in args.images:
        if not os.path.exists(p):
            print(json.dumps({"file": p, "error": "文件不存在"}, ensure_ascii=False))
            continue
        try:
            r = upload_body_image(tok, p)
            if "url" in r:
                print(json.dumps({"file": p, "url": r["url"]}, ensure_ascii=False))
            else:
                print(json.dumps({"file": p, "error": r}, ensure_ascii=False))
        except Exception as ex:
            print(json.dumps({"file": p, "error": str(ex)}, ensure_ascii=False))

if __name__ == "__main__":
    main()
