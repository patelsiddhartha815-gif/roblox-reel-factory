#!/usr/bin/env python3
"""Instagram tools for {IG_HANDLE} — caption check, posting calendar, post stats.

Adapted from borghei/Claude-Skills (social-content, video-content-strategist,
social-media-manager). Upstream is B2B SaaS across five networks; this keeps the
parts that serve an editor's Instagram: a hook that survives the "…more" cut,
hashtag discipline, a pillar-balanced calendar, and a baseline-relative read of
your own numbers (never industry "benchmarks").

Stdlib only.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import pathlib
import re
import statistics
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    except (AttributeError, OSError, ValueError):
        pass

IG_CAPTION_MAX = 2200
IG_HASHTAG_MAX = 30
FOLD = 125            # characters shown before "… more" in the feed
CTA_WORDS = ("comment", "save", "share", "follow", "dm", "link in bio", "send", "tag",
             "batao", "comment karo", "save karo", "follow karo")
FILLER_OPENERS = ("hey guys", "hi guys", "hello everyone", "new post", "new reel", "check out",
                  "here is", "here's my", "so today")


def die(msg: str, code: int = 2):
    print(f"ig: {msg}", file=sys.stderr)
    raise SystemExit(code)


def read_text(arg: str) -> str:
    if arg == "-":
        return sys.stdin.read()
    p = pathlib.Path(arg)
    if p.is_file():
        return p.read_text(encoding="utf-8")
    return arg


# --------------------------------------------------------------------------- caption
def cmd_caption(args) -> int:
    text = read_text(args.caption).strip()
    out: list[tuple[str, str]] = []
    first_line = text.splitlines()[0] if text else ""
    above_fold = text[:FOLD]
    tags = re.findall(r"(?<!\w)#\w+", text)
    if not text:
        die("empty caption")
    if len(text) > IG_CAPTION_MAX:
        out.append(("FAIL", f"{len(text)} chars — Instagram cuts captions at {IG_CAPTION_MAX}"))
    if len(tags) > IG_HASHTAG_MAX:
        out.append(("FAIL", f"{len(tags)} hashtags — Instagram rejects more than {IG_HASHTAG_MAX}"))
    elif len(tags) > 5:
        out.append(("WARN", f"{len(tags)} hashtags — Instagram's own guidance is 3–5 relevant ones"))
    dupes = {t.lower() for t in tags if [x.lower() for x in tags].count(t.lower()) > 1}
    if dupes:
        out.append(("WARN", f"repeated hashtags: {', '.join(sorted(dupes))}"))
    if re.search(r"\{\{.*?\}\}|\[[A-Z _]+\]|<[A-Z_]+>", text):
        out.append(("FAIL", "unfilled placeholder left in the caption"))
    if first_line.lower().startswith(FILLER_OPENERS):
        out.append(("WARN", f"opens with filler (\"{first_line[:30]}…\") — the first line is the hook"))
    if "#" in above_fold.split("\n")[0][:40]:
        out.append(("WARN", "hashtags in the first line eat the hook — move them to the end"))
    if len(first_line) > FOLD:
        out.append(("WARN", f"first line is {len(first_line)} chars; only ~{FOLD} show before '… more'"))
    if not any(w in text.lower() for w in CTA_WORDS):
        out.append(("WARN", "no ask — one clear CTA (save / share / comment / DM) per post"))
    if re.search(r"\b(viral|guaranteed|100%|best editor)\b", text, re.I):
        out.append(("WARN", "hype word — show the edit instead of claiming it"))
    print(f"{len(text)} chars · {len(tags)} hashtags · first line: \"{first_line[:80]}\"")
    print(f"feed shows: \"{above_fold.replace(chr(10), ' / ')}…\"")
    for level, msg in out:
        print(f"  [{level}] {msg}")
    if not out:
        print("OK")
    return 1 if any(l == "FAIL" for l, _ in out) else 0


# --------------------------------------------------------------------------- calendar
def cmd_calendar(args) -> int:
    pillars = json.loads(pathlib.Path(args.pillars).read_text(encoding="utf-8")) if args.pillars \
        else json.loads((pathlib.Path(__file__).resolve().parent.parent / "assets" / "pillars.json").read_text(encoding="utf-8"))
    items = pillars.get("pillars") or []
    if not items:
        die("pillars file has no 'pillars'")
    total_w = sum(float(p.get("weight", 1)) for p in items)
    days = [d.strip().lower()[:3] for d in args.days.split(",")]
    names = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
    if any(d not in names for d in days):
        die("--days takes mon,tue,…")
    start = dt.date.fromisoformat(args.start) if args.start else dt.date.today()
    slots = []
    d = start
    while len(slots) < args.weeks * len(days):
        if names[d.weekday()] in days:
            slots.append(d)
        d += dt.timedelta(days=1)
    # Largest-remainder allocation so the ratio holds over the whole run.
    n = len(slots)
    raw = [(p, n * float(p.get("weight", 1)) / total_w) for p in items]
    counts = {p["name"]: int(r) for p, r in raw}
    for p, r in sorted(raw, key=lambda x: x[1] - int(x[1]), reverse=True)[: n - sum(counts.values())]:
        counts[p["name"]] += 1
    # Interleave: never the same pillar twice in a row when it can be avoided.
    order, last = [], None
    remaining = dict(counts)
    for _ in range(n):
        choices = sorted((k for k, v in remaining.items() if v > 0),
                         key=lambda k: (k == last, -remaining[k]))
        pick = choices[0]
        order.append(pick)
        remaining[pick] -= 1
        last = pick
    by_name = {p["name"]: p for p in items}
    rows = [{"date": s.isoformat(), "day": names[s.weekday()], "pillar": k,
             "format": by_name[k].get("format", "reel"), "idea": by_name[k].get("prompt", "")}
            for s, k in zip(slots, order)]
    if args.out:
        out = pathlib.Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f"wrote {out}", file=sys.stderr)
    for r in rows:
        print(f"{r['date']} {r['day']}  {r['pillar']:<18} {r['format']:<9} {r['idea']}")
    print("\nmix: " + ", ".join(f"{k} {v}" for k, v in counts.items()), file=sys.stderr)
    return 0


# --------------------------------------------------------------------------- stats
NUM = ("views", "reach", "likes", "comments", "saves", "shares", "follows")


def cmd_stats(args) -> int:
    path = pathlib.Path(args.csv)
    if not path.is_file():
        die(f"no such file: {path}")
    with path.open(newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    if len(rows) < 5:
        die(f"only {len(rows)} posts — need at least 5 for a baseline worth reading")
    cols = {c.lower().strip(): c for c in rows[0]}
    reach_col = cols.get("views") or cols.get("reach") or cols.get("plays")
    if not reach_col:
        die("CSV needs a views/reach/plays column")

    def num(r, key):
        c = cols.get(key)
        try:
            return float((r.get(c) or "0").replace(",", "")) if c else 0.0
        except ValueError:
            return 0.0

    for r in rows:
        v = num(r, reach_col.lower()) or 1.0
        r["_views"] = v
        # saves + shares are the signals Instagram weights for reach of a reel
        r["_send_rate"] = (num(r, "saves") + num(r, "shares")) / v * 100
        r["_follow_rate"] = num(r, "follows") / v * 100
    base_views = statistics.median(r["_views"] for r in rows)
    base_send = statistics.median(r["_send_rate"] for r in rows)
    print(f"{len(rows)} posts · median views {base_views:,.0f} · median saves+shares {base_send:.2f}% of views")
    group_key = cols.get(args.by.lower())
    if group_key:
        print(f"\nby {args.by} (vs your own median, not an industry number):")
        groups: dict[str, list[dict]] = {}
        for r in rows:
            groups.setdefault((r.get(group_key) or "—").strip() or "—", []).append(r)
        for name, g in sorted(groups.items(), key=lambda kv: -statistics.median(x["_views"] for x in kv[1])):
            mv = statistics.median(x["_views"] for x in g)
            ms = statistics.median(x["_send_rate"] for x in g)
            note = "  (n<3, don't trust it yet)" if len(g) < 3 else ""
            print(f"  {name:<20} n={len(g):<3} views ×{mv / base_views:4.2f}  saves+shares ×{(ms / base_send if base_send else 0):4.2f}{note}")
    else:
        print(f"(no '{args.by}' column — add one to compare pillars/hooks)")
    top = sorted(rows, key=lambda r: -r["_views"])[:3]
    title_col = cols.get("title") or cols.get("caption") or cols.get("post")
    print("\ntop 3 by views:")
    for r in top:
        print(f"  {r['_views']:>10,.0f}  {(r.get(title_col) or '')[:60] if title_col else ''}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="ig.py", description="{IG_HANDLE} caption check, calendar, stats")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("caption", help="check a caption (text, file, or - for stdin)")
    s.add_argument("caption"); s.set_defaults(fn=cmd_caption)
    s = sub.add_parser("calendar", help="pillar-balanced posting calendar")
    s.add_argument("--weeks", type=int, default=4)
    s.add_argument("--days", default="mon,wed,fri", help="posting days")
    s.add_argument("--start", help="YYYY-MM-DD (default today)")
    s.add_argument("--pillars", help="pillars JSON (default assets/pillars.json)")
    s.add_argument("--out", help="also write CSV here")
    s.set_defaults(fn=cmd_calendar)
    s = sub.add_parser("stats", help="read your own post numbers against your own median")
    s.add_argument("csv"); s.add_argument("--by", default="pillar", help="column to group by (pillar, hook, format…)")
    s.set_defaults(fn=cmd_stats)
    return p


if __name__ == "__main__":
    a = build_parser().parse_args()
    raise SystemExit(a.fn(a))
