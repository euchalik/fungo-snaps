# Renders one journal card from a chosen frame and appends it to journal.json.
# Usage: python3 gen/card.py <run folder> <frame.png> "<caption>" "<note>"
import json, os, sys, subprocess, datetime, zoneinfo, random
G = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(G)
out, frame, cap, note = sys.argv[1:5]
P = json.load(open(out + "/plan.json"))
now = datetime.datetime.now(zoneinfo.ZoneInfo("America/Los_Angeles"))
eid = "j" + now.strftime("%Y%m%d_%H%M")
spec = [{"id": eid, "src": os.path.join(out, frame), "cap": cap, "note": note,
         "ang": round(random.uniform(-2.2, 2.2), 1), "z": 1.0}]
cj = out + "/card.json"; json.dump(spec, open(cj, "w"))
subprocess.run(["python3", G + "/pola.py", cj], cwd=out, check=True)
os.makedirs(R + "/journal", exist_ok=True)
for side in ("f", "b"):
    subprocess.run(["cp", f"{out}/{eid}_{side}.jpg", f"{R}/journal/{eid}_{side}.jpg"], check=True)
J = json.load(open(R + "/journal.json"))
J["entries"].append({"id": eid, "day": P["day"], "level": P["level"], "t": now.isoformat(timespec="minutes"),
                     "f": f"journal/{eid}_f.jpg", "b": f"journal/{eid}_b.jpg", "cap": cap, "note": note})
J["entries"] = J["entries"][-200:]
json.dump(J, open(R + "/journal.json", "w"), indent=1)
print("added", eid, len(J["entries"]), "entries")
