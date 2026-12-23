# Picks the best frame and a caption with no AI, then renders and adds the journal card.
# Usage: python3 gen/auto.py <run folder>    (exit code 3 = no usable frame)
import json, os, sys, random, subprocess
import cv2, numpy as np
G = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(G)
out = sys.argv[1]
P = json.load(open(out + "/plan.json"))

def score(path):
    # Fungo = what changes when he is hidden (frame vs _bg frame); small moving bits (snow) are removed.
    im = cv2.imread(path); bg = cv2.imread(path[:-4] + "_bg.png")
    if im is None or bg is None: return None, "no mask frame"
    h, w = im.shape[:2]
    if cv2.cvtColor(im, cv2.COLOR_BGR2HSV)[..., 2].mean() < 30: return None, "too dark"
    d = cv2.absdiff(im, bg).max(axis=2)
    m = (d > 28).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n0, l0, s0, _ = cv2.connectedComponentsWithStats(m)  # drop snowflakes and other small movers
    keep = np.zeros(n0, bool); keep[1:] = s0[1:, cv2.CC_STAT_AREA] >= 0.004 * w * h
    m = keep[l0].astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return None, "no Fungo"
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    x, y, bw, bh, area = st[i]
    frac = area / (w * h)
    if not 0.025 <= frac <= 0.5: return None, f"size {frac:.3f}"
    if bh < 0.6 * bw: return None, f"flat blob {bw}x{bh}"
    edge = int(x <= 3) + int(x + bw >= w - 3) + int(y <= 3)
    if edge: return None, "cut off"
    blob = (lab == i)
    hy = y + int(bh * 0.45)
    hc = blob[y:hy, x:x + bw].mean()
    if hc < 0.25: return None, f"thin head {hc:.2f}"
    # a sparkle or burst over his head: pure white in both frames
    hsv, hsb = cv2.cvtColor(im, cv2.COLOR_BGR2HSV), cv2.cvtColor(bg, cv2.COLOR_BGR2HSV)
    hs = (slice(y, hy), slice(x, x + bw))
    wh = ((hsv[hs][..., 1] < 30) & (hsv[hs][..., 2] > 245) & (hsb[hs][..., 1] < 30) & (hsb[hs][..., 2] > 245)).astype(np.uint8)
    k, _, ws, _ = cv2.connectedComponentsWithStats(wh)
    big = max([0] + list(ws[1:, cv2.CC_STAT_AREA])) if k > 1 else 0
    if big > 0.03 * bw * (hy - y): return None, f"sparkle {big}"
    c = (x + bw / 2) / w
    sc = hc + 0.6 * (1 - abs(c - 0.5) * 2) + (0.4 if 0.05 <= frac <= 0.3 else 0)
    return sc, f"ok head {hc:.2f} size {frac:.3f}"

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
