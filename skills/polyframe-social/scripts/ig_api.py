"""ig_api.py: operate {IG_HANDLE} through Meta's OFFICIAL Instagram API (stdlib only).

Token + account id live in {HOME}\\.polyframe\\ig.json  ({"token": "...", "ig_user_id": "...", "host": "graph.facebook.com"})
  host graph.facebook.com  = Unified Login / Facebook Login for Business (new apps; local-file Reel upload works)
  host graph.instagram.com = Instagram Login (older apps; Reels only from a PUBLIC video_url)

  ig_api.py whoami                                   # check token, show username / followers
  ig_api.py limit                                    # publishing quota used in the last 24 h
  ig_api.py publish VIDEO.mp4 --caption-file cap.txt [--cover cover.jpg_url | --thumb-ms 1500] [--dry-run]
  ig_api.py publish --video-url https://... --caption "..."
  ig_api.py media [--limit 12]                       # recent posts with like/comment counts
  ig_api.py insights MEDIA_ID [MEDIA_ID ...] [--csv out.csv]   # views/reach/saves/shares per post
  ig_api.py comments MEDIA_ID                        # read comments
  ig_api.py reply COMMENT_ID "text"                  # reply (only after the owner OKs the text)
  ig_api.py refresh                                  # Instagram-Login tokens: extend 60 days

RULE (polyframe-social #5): nothing is published or replied without the owner's explicit "post kar do" / OK for that exact item.
"""
import argparse, json, os, sys, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path

CFG = Path(os.environ.get("USERPROFILE", str(Path.home()))) / ".polyframe" / "ig.json"
VER = "v27.0"
UPVERS = ["v24.0", "v25.0", "v23.0", "v24.0", "v26.0", "v22.0"]
sys.stdout.reconfigure(encoding="utf-8")


def cfg():
    if not CFG.exists():
        sys.exit(f"no token yet: {CFG} missing (run setup in SKILL.md)")
    c = json.loads(CFG.read_text(encoding="utf-8"))
    c.setdefault("host", "graph.facebook.com")
    return c


def call(method, url, params=None, headers=None, data=None, timeout=120):
    c = cfg()
    h = {"Authorization": f"OAuth {c['token']}" if "facebook" in url else f"Bearer {c['token']}"}
    h.update(headers or {})
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    body = data
    if isinstance(data, dict):
        body = urllib.parse.urlencode(data).encode()
        h["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=body, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        txt = e.read().decode(errors="replace")
        try:
            err = json.loads(txt).get("error", {})
        except Exception:
            err = {"message": txt[:400]}
        raise SystemExit(f"API error {e.code}: {err.get('message')} (type {err.get('type')}, code {err.get('code')}, subcode {err.get('error_subcode')})")


def api(path, method="GET", **kw):
    c = cfg()
    return call(method, f"https://{c['host']}/{VER}/{path.lstrip('/')}", **kw)


def whoami(a):
    c = cfg()
    r = api(c["ig_user_id"], params={"fields": "username,name,followers_count,media_count,account_type" if "instagram" in c["host"] else "username,name,followers_count,media_count"})
    print(json.dumps(r, indent=1))


def limit(a):
    c = cfg()
    print(json.dumps(api(f"{c['ig_user_id']}/content_publishing_limit", params={"fields": "quota_usage,config"}), indent=1))


def wait_ready(cid, tries=40, every=15):
    for i in range(tries):
        r = api(cid, params={"fields": "status_code,status"})
        sc = r.get("status_code")
        print(f"  container {cid}: {sc} {r.get('status', '')}", flush=True)
        if sc == "FINISHED":
            return
        if sc in ("ERROR", "EXPIRED"):
            raise SystemExit(f"container failed: {r}")
        # 16 Dec 2026: a failed rupload leaves the container IN_PROGRESS forever; only video_status tells (0 bytes, error)
        try: up = (api(cid, params={"fields": "video_status"}).get("video_status") or {}).get("uploading_phase", {})
        except SystemExit: up = {}
        if i >= 1 and not up.get("bytes_transferred") and (up.get("status") == "error" or i >= 3):
            raise SystemExit(f"UPLOAD LOST: container {cid} has 0 bytes and can never publish ({up.get('errors')}). Nothing was posted; a new publish is safe.")
        time.sleep(every)
    raise SystemExit("container not ready after waiting; check later with: ig_api.py status " + cid)


def upload_once(c, p, path, ver):
    size = os.path.getsize(path)
    r = api(f"{c['ig_user_id']}/media", "POST", params={"upload_type": "resumable"}, data=p)
    cid = r["id"]; uri = (r.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{VER}/{cid}").replace(f"/{VER}/", f"/{ver}/")
    print(f"container {cid}; uploading {size/1e6:.1f} MB via {ver} ...", flush=True)
    with open(path, "rb") as f:
        try:
            print("  upload:", call("POST", uri, headers={"offset": "0", "file_size": str(size), "Content-Type": "application/octet-stream"}, data=f.read(), timeout=900), flush=True)
        except (SystemExit, OSError) as e:   # never re-upload into the same container; its video_status decides
            print(f"  upload answered: {e}; checking the container status instead", flush=True)
    return cid


def publish(a):
    c = cfg()
    cap = Path(a.caption_file).read_text(encoding="utf-8").strip() if a.caption_file else (a.caption or "")
    if len(cap) > 2200:
        sys.exit("caption over 2,200 chars")
    p = {"media_type": "REELS", "caption": cap}
    if a.cover: p["cover_url"] = a.cover
    if a.thumb_ms is not None: p["thumb_offset"] = str(a.thumb_ms)
    if a.dry_run:
        print("DRY RUN, would create container with", json.dumps(p, ensure_ascii=False)[:600], "file:", a.video or a.video_url); return
    if a.video_url:
        p["video_url"] = a.video_url
        cid = api(f"{c['ig_user_id']}/media", "POST", data=p)["id"]
    else:
        if "instagram" in c["host"]:
            sys.exit("graph.instagram.com cannot take a local file: pass --video-url (public https URL) or use a Unified-Login token")
        # rupload is flaky (16 Dec 2026): it may answer 400, cut the line, or keep 0 bytes, on any version.
        # Containers are free and never post by themselves, so: new container + next version until one is FINISHED.
        cid = None
        for n, v in enumerate(UPVERS):
            cid = upload_once(c, p, a.video, v)
            try:
                wait_ready(cid); break
            except SystemExit as e:
                if "UPLOAD LOST" not in str(e) or n == len(UPVERS) - 1:
                    raise
                print(f"  {e}\n  -> trying again with {UPVERS[n + 1]}", flush=True); time.sleep(5 + 10 * n)
    if a.video_url: wait_ready(cid)
    mid = api(f"{c['ig_user_id']}/media_publish", "POST", data={"creation_id": cid})["id"]
    info = api(mid, params={"fields": "permalink,timestamp"})
    print(json.dumps({"media_id": mid, **info}, indent=1))


def status(a):
    print(json.dumps(api(a.container, params={"fields": "status_code,status"}), indent=1))


def media(a):
    c = cfg()
    r = api(f"{c['ig_user_id']}/media", params={"fields": "id,caption,media_type,media_product_type,permalink,timestamp,like_count,comments_count", "limit": a.limit})
    for m in r.get("data", []):
        print(f"{m['id']}  {m.get('timestamp','')[:10]}  {m.get('media_product_type', m.get('media_type',''))}  likes {m.get('like_count','?')}  comments {m.get('comments_count','?')}  {(m.get('caption') or '').splitlines()[0][:60] if m.get('caption') else ''}  {m.get('permalink','')}")


METRICS = ["views", "reach", "saved", "shares", "likes", "comments", "total_interactions", "ig_reels_avg_watch_time", "ig_reels_video_view_total_time"]


def insights(a):
    rows = []
    for mid in a.ids:
        got = {}
        try:
            r = api(f"{mid}/insights", params={"metric": ",".join(METRICS)})
            for x in r.get("data", []): got[x["name"]] = x["values"][0]["value"] if x.get("values") else x.get("total_value", {}).get("value")
        except SystemExit:   # one bad metric fails the whole call: ask one by one
            for m in METRICS:
                try:
                    r = api(f"{mid}/insights", params={"metric": m})
                    for x in r.get("data", []): got[x["name"]] = x["values"][0]["value"] if x.get("values") else None
                except SystemExit:
                    pass
        got["media_id"] = mid; rows.append(got); print(json.dumps(got))
    if a.csv:
        import csv
        keys = ["media_id"] + METRICS
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, keys, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
        print("->", a.csv)


def comments(a):
    r = api(f"{a.media_id}/comments", params={"fields": "id,text,username,timestamp,like_count,replies{id,text,username}"})
    for x in r.get("data", []):
        print(f"{x['id']}  @{x.get('username','?')}  {x.get('timestamp','')[:16]}  {x.get('text','')}")
        for rp in (x.get("replies") or {}).get("data", []):
            print(f"    -> {rp['id']} @{rp.get('username','?')}: {rp.get('text','')}")


def reply(a):
    print(json.dumps(api(f"{a.comment_id}/replies", "POST", data={"message": a.text}), indent=1))


def refresh(a):
    c = cfg()
    if "instagram" not in c["host"]:
        sys.exit("refresh is for Instagram-Login tokens; Unified-Login tokens are renewed in the Meta app dashboard")
    r = call("GET", "https://graph.instagram.com/refresh_access_token", params={"grant_type": "ig_refresh_token", "access_token": c["token"]})
    c["token"] = r["access_token"]; c["expires_at"] = int(time.time()) + int(r.get("expires_in", 0))
    CFG.write_text(json.dumps(c), encoding="utf-8"); print("refreshed, expires in", r.get("expires_in"), "s")


def setup(a):
    """Read a token (file written by request_secret), find the IG professional account id, save ig.json (user-only folder)."""
    tok = Path(a.token_file).read_text(encoding="utf-8").strip()
    CFG.parent.mkdir(parents=True, exist_ok=True)
    tries = []
    if tok.startswith("IG"):
        tries.append(("graph.instagram.com", f"https://graph.instagram.com/{VER}/me?fields=user_id,username"))
    tries.append(("graph.facebook.com", f"https://graph.facebook.com/{VER}/me/accounts?fields=name,instagram_business_account{{id,username}}"))
    for host, url in tries:
        CFG.write_text(json.dumps({"token": tok, "ig_user_id": a.ig_user_id or "", "host": host}), encoding="utf-8")
        if a.ig_user_id:
            break
        try:
            r = call("GET", url)
        except SystemExit as e:
            print("  ", host, "->", e); continue
        if "user_id" in r:
            a.ig_user_id = r["user_id"]; print("account:", r.get("username")); break
        igs = [p["instagram_business_account"] for p in r.get("data", []) if p.get("instagram_business_account")]
        if igs:
            a.ig_user_id = igs[0]["id"]; print("account:", igs[0].get("username"), "(via Facebook Page)"); break
    if not a.ig_user_id:
        CFG.unlink(missing_ok=True); sys.exit("could not find the Instagram account id: pass --ig-user-id (shown in the app dashboard next to the account)")
    c = json.loads(CFG.read_text(encoding="utf-8")); c["ig_user_id"] = a.ig_user_id; c["saved_at"] = int(time.time())
    CFG.write_text(json.dumps(c), encoding="utf-8")
    os.system(f'icacls "{CFG.parent}" /inheritance:r /grant:r "%USERNAME%:(OI)(CI)F" >nul 2>&1')
    print("saved", CFG, "host", c["host"]); whoami(a)


ap = argparse.ArgumentParser()
sp = ap.add_subparsers(dest="cmd", required=True)
p = sp.add_parser("setup"); p.add_argument("--token-file", required=True); p.add_argument("--ig-user-id"); p.set_defaults(f=setup)
sp.add_parser("whoami").set_defaults(f=whoami)
sp.add_parser("limit").set_defaults(f=limit)
p = sp.add_parser("publish"); p.add_argument("video", nargs="?"); p.add_argument("--video-url"); p.add_argument("--caption"); p.add_argument("--caption-file")
p.add_argument("--cover"); p.add_argument("--thumb-ms", type=int); p.add_argument("--dry-run", action="store_true"); p.set_defaults(f=publish)
p = sp.add_parser("status"); p.add_argument("container"); p.set_defaults(f=status)
p = sp.add_parser("media"); p.add_argument("--limit", type=int, default=12); p.set_defaults(f=media)
p = sp.add_parser("insights"); p.add_argument("ids", nargs="+"); p.add_argument("--csv"); p.set_defaults(f=insights)
p = sp.add_parser("comments"); p.add_argument("media_id"); p.set_defaults(f=comments)
p = sp.add_parser("reply"); p.add_argument("comment_id"); p.add_argument("text"); p.set_defaults(f=reply)
sp.add_parser("refresh").set_defaults(f=refresh)
a = ap.parse_args()
if a.cmd == "publish" and not (a.video or a.video_url):
    sys.exit("give a video file or --video-url")
a.f(a)
