"""refdna.py: read a REFERENCE edit the way an editor would (polyframe-edit, "Match a reference").

Runs CutCraft's deconstructor ({ROOT}\\skills-vendor\\cutcraft\\backend\\scripts\\deconstruct_reference.py) on the
reference and prints what matters for rebuilding the style on our own footage:
  * cut rhythm (cuts/s, median shot, every shot with its transition and camera zoom/drift)
  * fitted effects in time order: zoom_punch, shake, flash, rgb_split, impact_frame, flicker, letterbox, blur_in
  * the grade (params + a 33-pt grade.cube for ffmpeg lut3d / Premiere / Resolve) and burned-in text / watermarks
  * with --grid (beatgrid.py run on the REFERENCE's own audio): how far each cut sits from the beat, in frames

Usage:
  python refdna.py REF.mp4 --out-dir analysis/ref [--grid analysis/ref_grid.json] [--ocr] [--width 360] [--redo]
Runtime: about 6 s of compute per second of 1080x1920 60 fps reference (18 s reel = ~110 s).
Output: <out-dir>/dna.json (Edit DNA v1), <out-dir>/grade.cube, <out-dir>/ref_summary.txt
"""
import argparse, json, os, subprocess, sys

VENDOR = r"{ROOT}\skills-vendor\cutcraft\backend\scripts\deconstruct_reference.py"

ap = argparse.ArgumentParser()
ap.add_argument("ref"); ap.add_argument("--out-dir", required=True)
ap.add_argument("--grid", help="beatgrid.py json measured on the reference's own audio (reel clock)")
ap.add_argument("--ocr", action="store_true", help="read burned-in text (needs: pip install rapidocr-onnxruntime)")
ap.add_argument("--width", type=int, default=360, help="analysis width (360 is the upstream default)")
ap.add_argument("--redo", action="store_true", help="re-run even if dna.json exists")
a = ap.parse_args()
sys.stdout.reconfigure(encoding="utf-8")

os.makedirs(a.out_dir, exist_ok=True)
dna_path = os.path.join(a.out_dir, "dna.json")
if a.redo or not os.path.exists(dna_path):
    cmd = [sys.executable, "-I", VENDOR, a.ref, "--out", dna_path, "--width", str(a.width)]
    if not a.ocr:
        cmd.append("--no-ocr")
    print("deconstructing (stages: features, cuts, overlays, camera, effects, grade)...", flush=True)
    r = subprocess.run(cmd, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        sys.exit("deconstruct failed:\n" + r.stderr[-2000:])

d = json.load(open(dna_path, encoding="utf-8"))
src, cs = d["source"], d["cut_stats"]
fps = src["fps"]
L = []
say = L.append
say(f"REFERENCE {os.path.basename(a.ref)}  {src['width']}x{src['height']} {fps:g} fps  {src['duration_sec']:.2f} s  audio={src['has_audio']}")
say(f"RHYTHM  {cs['shot_count']} shots  {cs['cuts_per_sec']:.2f} cuts/s  median {cs['median_shot_sec']:.2f} s  "
    f"mean {cs['mean_shot_sec']:.2f} s  longest {cs['longest_shot_sec']:.2f} s")

grid = None
if a.grid:
    g = json.load(open(a.grid, encoding="utf-8"))
    grid = (g["beat0"], g["period"], g.get("bpm"))
    say(f"GRID    {grid[2]} BPM  beat0 {grid[0]:.3f}  period {grid[1]:.4f}  (should be the reference's own audio clock)")

def beat_off(t):
    b0, per, _ = grid
    n = (t - b0) / per
    whole = round(n); half = round(n * 2) / 2
    ow, oh = (t - (b0 + whole * per)) * fps, (t - (b0 + half * per)) * fps
    return (f"beat {whole:>3} {ow:+5.1f}f" if abs(ow) <= abs(oh) + 0.5 else f"beat {half:>5} {oh:+5.1f}f"), min(abs(ow), abs(oh))

say("")
say("SHOTS   (#  start   len   in         zoom/s  drift x,y/s  energy)   <=2-frame shots are flashes/impact frames, not shots")
offs = []
for s in d["shots"]:
    m = s.get("motion", {})
    nf = s["end_frame"] - s["start_frame"]
    tag = "  FLASH-FRAME" if nf <= 2 else ""
    tr = s["transition_in"] + (f"({s['dissolve_frames']}f)" if s.get("dissolve_frames") else "")
    bo = ""
    if grid and s["index"] > 0:
        txt, o = beat_off(s["start_sec"]); bo = "  " + txt
        if nf > 2 and s["transition_in"] == "cut": offs.append(o)
    say(f"  {s['index']:>2} {s['start_sec']:7.3f} {s['duration_sec']:5.2f}  {tr:<10} {m.get('zoom_per_sec', 0):+6.3f}  "
        f"{m.get('drift_x_per_sec', 0):+.3f},{m.get('drift_y_per_sec', 0):+.3f}  {m.get('energy', 0):.2f}{bo}{tag}"
        + ("  REJECT" if s.get("reject") else ""))
if offs:
    on = sum(o <= 2 for o in offs)
    say(f"  -> {on}/{len(offs)} hard cuts within 2 f of a beat/half beat (median {sorted(offs)[len(offs)//2]:.1f} f). "
        "Dissolves are timed from their first frame, so they are left out. Most cuts off by the same sign = grid phase, "
        "not the edit: re-grid the clean song section (audio_id finds it) or pass --bpm-hint to beatgrid.py")

say("")
say("EFFECTS (time order; sizes are fractions of frame width; decay = seconds to settle to 10 %)")
from collections import Counter
for e in d["events"]:
    p = ", ".join(f"{k}={v:.3g}" if isinstance(v, float) else f"{k}={v}" for k, v in e["params"].items())
    bo = ("  " + beat_off(e["t"])[0]) if grid else ""
    say(f"  {e['t']:7.3f}  {e['type']:<12} {'on-cut ' if e['on_cut'] else '       '}{p}{bo}")
say("  count: " + ", ".join(f"{k} {v}" for k, v in Counter(e["type"] for e in d["events"]).most_common()))
um = Counter(u["kind"] for u in d.get("unmatched", []))
if um:
    say("  unmatched motion (seen, no model fits, e.g. smooth keyframed zooms / pans): " + ", ".join(f"{k} {v}" for k, v in um.items()))

say("")
gr = d.get("grade", {})
if gr:
    say(f"GRADE   confidence {gr.get('fit', {}).get('confidence')}  params {json.dumps(gr.get('params'))}")
    st = gr.get("stats", {})
    if st:
        say(f"        luma p05 {st.get('luma_p05')} p50 {st.get('luma_p50')} p95 {st.get('luma_p95')}  sat {st.get('sat_mean')}")
    cube = os.path.join(a.out_dir, "grade.cube")
    if os.path.exists(cube):
        say(f"        LUT: ffmpeg -vf \"lut3d='{cube.replace(os.sep, '/').replace(':', chr(92) + ':')}'\"  "
            "(low confidence = treat as a direction, grade by eye; the owner's rule: neutral, never reddish)")
lb = d.get("letterbox", {})
if lb and lb.get("static"):
    say(f"LETTERBOX {lb['static']}  (the owner: no black bars - don't copy it)")
if d.get("text_layers"):
    say(f"TEXT    {len(d['text_layers'])} layers: " + "; ".join(
        f"{t.get('start_sec', 0):.2f}-{t.get('end_sec', 0):.2f}s '{str(t.get('text', ''))[:30]}' {t.get('font_class', '')} "
        f"{t.get('animation', '')} size {t.get('size_frac', '')}" + (" BRANDING" if t.get("branding") else "")
        for t in d["text_layers"][:12]))
if d.get("branding"):
    say(f"BRANDING (never copy): {json.dumps(d['branding'])[:300]}")
if not a.ocr:
    say("TEXT    not read (run with --ocr after: pip install rapidocr-onnxruntime)")

out = "\n".join(L)
print(out)
open(os.path.join(a.out_dir, "ref_summary.txt"), "w", encoding="utf-8").write(out + "\n")
