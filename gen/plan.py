# Plans and shoots one journal entry run: today's level, 3 candidate spots, safe game clips only.
# Usage: python3 gen/plan.py   -> shoots into $WORK/shots/gen/<stamp>/ and writes sheet.jpg there
import json, os, random, subprocess, datetime, glob, zoneinfo
G = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(G)
WORK = os.environ.get("WORK", "/home/claude")
BUILD = WORK + "/shootbuild"
LEVELS = ["Beach", "Leaf Pile", "Supermarket", "Orbit", "Bath Time", "Stork Marsh", "Canopy 3D", "Climb 3D",
          "Great Oak", "Carousel", "Christmas Eve", "Clay Climb", "Coral Reef", "Living Room", "Cactus Sunset",
          "Dishwasher", "Woven Tree", "Block Tower", "String Lights", "Art Table", "Road Trip", "Practice Path",
          "Snowfall", "Retro Consoles", "Bouquet"]
# Only the game's own clips. Never Find*, Selfie*, ThumbsUp or full-body Wave.
CLIPS = [("DanceArmsUp", 2.5, True, "Excited"), ("Wave", 0.8, False, "Excited"), ("Idle", 0.0, True, "Curious"),
         ("Idle", 1.0, True, "Surprised"), ("DanceArmsUp", 0.5, True, "Excited")]
now = datetime.datetime.now(zoneinfo.ZoneInfo("America/Los_Angeles"))
day = now.date().isoformat()
# Retro Consoles is left out of the automatic rotation: its camera goes black or jumps on the GitHub runners.
AUTO = [L for L in LEVELS if L != "Retro Consoles"]
level = os.environ.get("LEVEL") or AUTO[now.date().toordinal() % len(AUTO)]
J = json.load(open(R + "/journal.json"))
used = [e for e in J["entries"] if e["day"] == day]
rnd = random.Random(now.timestamp())
pool = json.load(open(G + "/spots.json")).get(level, [])
def jit(c):
    c = dict(c)
    for k, a in (("cx", 0.8), ("lx", 0.4), ("dist", 0.8), ("ch", 0.25)):
        c[k] = round(c.get(k, 0 if k != "dist" else 5) + rnd.uniform(-a, a), 2)
    c["dist"] = max(2.8, c["dist"]); return c
cands = []
picks = rnd.sample(pool, min(2, len(pool))) if pool else []
for s in picks:
    x = s["x"]
    if isinstance(x, (int, float)): x = round(x + rnd.uniform(-1.5, 1.5), 2)
    cands.append({"x": x, "cam": s["cam"], "look": s["look"], "settle": max(5000, s.get("settle", 5000))})
if level != "Retro Consoles":  # the retro room only renders its first teleport
    f = rnd.uniform(0.08, 0.9)
    cands.append({"x": "js:(()=>{ const R=LEVELS[levelIdx].rows; const W=Math.max(...R.map(r=>(r&&r.length)||0)); "
                       f"return Math.max(4, Math.min(W-6, Math.round(W*{f:.3f})))+0.5; }})()",
                  "cam": {"cx": -0.6, "dist": 5, "ch": 1.0, "lx": 0.3, "lh": 0.9, "fov": 48}, "look": -1.4, "settle": 8000})
else:
    cands = cands[:1]
finds = []
for k, c in enumerate(cands):
    n, t, full, face = rnd.choice(CLIPS)
    cam = c["cam"]
    finds.append({"id": f"c{k}", "x": c["x"], "settle": c["settle"], "pose": n, "t": t, "full": full, "face": face,
                  "look": round(c["look"] + rnd.uniform(-0.3, 0.3), 2), "wait": 4500, "cam": cam,
                  "vars": [cam, jit(cam), jit(cam)]})
stamp = now.strftime("%Y%m%d_%H%M")
out = f"{WORK}/shots/gen/{stamp}"; os.makedirs(out, exist_ok=True)
spec = out + "/spec.json"; json.dump({"level": level, "finds": finds}, open(spec, "w"))
env = dict(os.environ, SPEC=spec, OUT=out, MASK="1")
env.setdefault("NODE_PATH", "/home/claude/.npm-global/lib/node_modules")
with open(out + "/shoot.log", "w") as log:
    subprocess.run(["timeout", "1500", G + "/run_srv.sh", BUILD, "node", G + "/find.js"], env=env, stdout=log, stderr=log)
from PIL import Image, ImageDraw
fs = sorted(f for f in glob.glob(out + "/c*.png") if not f.endswith("_bg.png")); S = 300; cols = 3; rows = max(1, (len(fs) + cols - 1) // cols)
Sh = Image.new("RGB", (cols * S, rows * S), "white"); D = ImageDraw.Draw(Sh)
for i, fp in enumerate(fs):
    Sh.paste(Image.open(fp).convert("RGB").resize((S, S)), ((i % cols) * S, (i // cols) * S))
    D.text(((i % cols) * S + 5, (i // cols) * S + 5), os.path.basename(fp), fill="red")
Sh.save(out + "/sheet.jpg", quality=85)
json.dump({"level": level, "day": day, "out": out, "frames": [os.path.basename(f) for f in fs],
           "today": [{"cap": e["cap"], "note": e["note"]} for e in used]}, open(out + "/plan.json", "w"), indent=1)
print(json.dumps({"level": level, "out": out, "frames": len(fs), "today_so_far": len(used)}))
