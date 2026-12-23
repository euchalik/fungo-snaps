# Picks the best frame and a caption with no AI, then renders and adds the journal card.
# Usage: python3 gen/auto.py <run folder>    (exit code 3 = no usable frame)
import json, os, sys, random, subprocess
import cv2, numpy as np
G = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(G)
out = sys.argv[1]
P = json.load(open(out + "/plan.json"))

def score(path):
    im = cv2.imread(path); bg = cv2.imread(path[:-4] + "_bg.png")
    try: box = json.load(open(path[:-4] + ".box.json"))
    except Exception: box = None
    if im is None or bg is None or not box or "x0" not in box: return None, "no mask data"
    h, w = im.shape[:2]; k = w / box["w"]
    x0, x1, y0, y1 = [int(round(box[q] * k)) for q in ("x0", "x1", "y0", "y1")]
    bw, bh = x1 - x0, y1 - y0
    if bw < 10 or bh < 10: return None, "too small"
    if cv2.cvtColor(im, cv2.COLOR_BGR2HSV)[..., 2].mean() < 30: return None, "too dark"
    frac = bw * bh / (w * h)
    if not 0.03 <= frac <= 0.7: return None, f"size {frac:.3f}"
    cx0, cx1, cy0, cy1 = max(0, x0), min(w, x1), max(0, y0), min(h, y1)
    if cx1 <= cx0 or cy1 <= cy0: return None, "off screen"
    inframe = (cx1 - cx0) * (cy1 - cy0) / (bw * bh)
    if y0 < -0.05 * bh or inframe < 0.55: return None, f"cut off {inframe:.2f}"
    d = cv2.absdiff(im, bg).max(axis=2)
    m = (d > 28).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    hy1 = y0 + int(bh * 0.45)  # head and arms: the top part of his box
    head = m[max(0, y0):max(0, hy1), cx0:cx1]
    hc = head.mean() if head.size else 0
    body = m[cy0:cy1, cx0:cx1].mean()
    if hc < 0.12 or body < 0.1: return None, f"hidden head {hc:.2f} body {body:.2f}"
    # a sparkle or burst over his head: pure white in both frames
    hsv, hsb = cv2.cvtColor(im, cv2.COLOR_BGR2HSV), cv2.cvtColor(bg, cv2.COLOR_BGR2HSV)
    hs = (slice(max(0, y0), max(0, hy1)), slice(cx0, cx1))
    wh = ((hsv[hs][..., 1] < 30) & (hsv[hs][..., 2] > 245) & (hsb[hs][..., 1] < 30) & (hsb[hs][..., 2] > 245)).astype(np.uint8)
    n, _, st, _ = cv2.connectedComponentsWithStats(wh)
    big = max([0] + list(st[1:, cv2.CC_STAT_AREA])) if n > 1 else 0
    if big > 0.03 * head.size: return None, f"sparkle {big}"
    c = ((x0 + x1) / 2) / w
    sc = hc + 0.8 * inframe + 0.6 * (1 - abs(c - 0.5) * 2) + (0.3 if 0.06 <= frac <= 0.4 else 0)
    return sc, f"ok head {hc:.2f} in {inframe:.2f} size {frac:.2f}"

best = None
for f in P["frames"]:
    s, why = score(os.path.join(out, f))
    print(f, s, why)
    if s is not None and (best is None or s > best[0]): best = (s, f)
if not best:
    print("no usable frame"); sys.exit(3)

bank = json.load(open(G + "/bank.json"))
J = json.load(open(R + "/journal.json"))
seen = {e["cap"] for e in J["entries"][-80:]} | {e["note"] for e in J["entries"][-80:]}
pairs = [p for p in bank.get(P["level"], []) if p[0] not in seen and p[1] not in seen]
if len(pairs) < 2:
    pairs += [p for p in bank["any"] if p[0] not in seen and p[1] not in seen]
if not pairs: pairs = bank.get(P["level"], []) + bank["any"]
cap, note = random.choice(pairs)
subprocess.run([sys.executable, G + "/card.py", out, best[1], cap, note], check=True)
print("picked", best[1], "|", cap)
