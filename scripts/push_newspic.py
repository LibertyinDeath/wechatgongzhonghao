#!/usr/bin/env python3
"""把一组图片作为「贴图 / 图片消息(newspic)」推送到公众号草稿箱。

🔴 用户 2026-11-13 定调：全部内容只进草稿箱，发布按钮始终由用户在后台手动点击。
   本脚本已移除自动发布能力（原 --publish / freepublish/submit 已删除），不要再添加。
   原因：API freepublish 只能发「未通知」内容，粉丝收不到、不进历史消息、不计入数据；
   只有后台手动发表并勾选「开启群发通知」才能推粉丝 + 进历史消息。

用法:
  python3 push_newspic.py --env ~/.workbuddy/wechat-oa.env \
      --images "/path/to/圆圭今日商业观察-*/圆圭今日商业观察-*.png" \
      --title "今日商业观察 · 2026.12.15" --content "今日 6 条商业观察（公开报道整理）。"
--images 支持 glob 或多个路径；首图即封面，最多 20 张。
凭据文件格式（export KEY="VALUE"）：WECHAT_APPID / WECHAT_SECRET。
"""
import argparse, glob, json, os, urllib.request

DEFAULT_ENV = os.path.expanduser("~/.workbuddy/wechat-oa.env")

def load_env(path):
    env = {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip().replace("export", "").strip()] = v.strip().strip('"')
    return env

def api(url, data=None):
    body = json.dumps(data, ensure_ascii=False).encode("utf-8") if data else None
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read().decode())

def upload_image(token, path):
    b = "----YuanguiNewspic7d1"
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"media\"; "
            f"filename=\"{os.path.basename(path)}\"\r\nContent-Type: image/png\r\n\r\n").encode()
    body += open(path, "rb").read() + f"\r\n--{b}--\r\n".encode()
    url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={token}&type=image"
    req = urllib.request.Request(url, data=body, headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read().decode())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", default=DEFAULT_ENV)
    ap.add_argument("--images", nargs="+", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--content", default="")
    args = ap.parse_args()

    paths = []
    for pattern in args.images:
        paths += sorted(glob.glob(pattern)) if any(c in pattern for c in "*?[") else [pattern]
    paths = [p for p in paths if os.path.isfile(p)]
    if not paths:
        raise SystemExit("[FAIL] 没有找到图片")
    if len(paths) > 20:
        raise SystemExit("[FAIL] 图片超过 20 张（微信上限）")
    if len(args.title.encode("utf-8")) > 96:
        raise SystemExit("[FAIL] 标题过长（图片消息上限 32 字）")

    env = load_env(args.env)
    t = api(f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential"
            f"&appid={env['WECHAT_APPID']}&secret={env['WECHAT_SECRET']}")
    if "access_token" not in t:
        raise SystemExit(f"[FAIL] token 失败: {t}（40164=IP 白名单未加；40001=密钥错误）")
    token = t["access_token"]

    ids = []
    for p in paths:
        r = upload_image(token, p)
        if "media_id" not in r:
            raise SystemExit(f"[FAIL] 上传失败 {p}: {r}")
        ids.append(r["media_id"])
        print(f"[OK] 上传 {os.path.basename(p)}")

    payload = {"articles": [{
        "article_type": "newspic",
        "title": args.title,
        "content": args.content,
        "need_open_comment": 1,
        "only_fans_can_comment": 0,
        "image_info": {"image_list": [{"image_media_id": i} for i in ids]},
    }]}
    r = api(f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={token}", payload)
    if "media_id" not in r:
        raise SystemExit(f"[FAIL] 草稿创建失败: {r}")
    print(f"[OK] 贴图草稿创建成功 media_id: {r['media_id']} | 共 {len(ids)} 张")
    print("[GO] mp.weixin.qq.com → 内容管理 → 草稿箱（发布由用户后台手动点击）")

if __name__ == "__main__":
    main()
