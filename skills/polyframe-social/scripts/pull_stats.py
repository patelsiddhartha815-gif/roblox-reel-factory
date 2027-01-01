"""Pull every {IG_HANDLE} post + its insights into a CSV (stats.template columns + extras)."""
import csv, json, sys, urllib.request, urllib.parse
from pathlib import Path

c = json.loads((Path.home() / ".polyframe" / "ig.json").read_text(encoding="utf-8"))
H = {"Authorization": "OAuth " + c["token"]}
B = "https://graph.facebook.com/v27.0/"
out = Path(sys.argv[1])


def get(path, **q):
    url = B + path + ("?" + urllib.parse.urlencode(q) if q else "")
    try:
        return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60).read())
    except urllib.error.HTTPError as e:
        return {"error": e.read().decode(errors="replace")[:300]}


posts = get(c["ig_user_id"] + "/media", fields="id,caption,media_product_type,permalink,timestamp,like_count,comments_count", limit=100).get("data", [])
rows = []
for p in posts:
    ins = get(p["id"] + "/insights", metric="views,reach,saved,shares,likes,comments,total_interactions,follows,ig_reels_avg_watch_time")
    if "error" in ins:  # follows not valid for every type: retry without it
        ins = get(p["id"] + "/insights", metric="views,reach,saved,shares,likes,comments,total_interactions,ig_reels_avg_watch_time")
    m = {d["name"]: d["values"][0]["value"] for d in ins.get("data", [])}
    cap = (p.get("caption") or "").replace("\n", " ")
    rows.append({
        "date": p["timestamp"][:10], "title": cap[:70], "pillar": "", "hook": "", "format": p.get("media_product_type", "").lower(),
        "views": m.get("views", ""), "likes": m.get("likes", p.get("like_count", "")), "comments": m.get("comments", p.get("comments_count", "")),
        "saves": m.get("saved", ""), "shares": m.get("shares", ""), "follows": m.get("follows", ""),
        "reach": m.get("reach", ""), "avg_watch_s": round(m.get("ig_reels_avg_watch_time", 0) / 1000, 1) if m.get("ig_reels_avg_watch_time") else "",
        "time_utc": p["timestamp"][11:16], "permalink": p.get("permalink", ""), "id": p["id"],
    })
out.parent.mkdir(parents=True, exist_ok=True)
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
for r in rows:
    print(r["date"], r["time_utc"], str(r["views"]).rjust(6), "reach", str(r["reach"]).rjust(5), "sv", r["saves"], "sh", r["shares"], "fol", r["follows"], "watch", r["avg_watch_s"], "|", r["title"][:55])
