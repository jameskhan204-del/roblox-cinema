import json, sys

doc = json.load(open("shots.json"))
shots = doc["shots"]
errs, warns = [], []

req = ["seed", "genre", "structure", "rule", "motif", "environment", "palette",
       "lighting", "theme", "camera_language", "antagonist", "cast",
       "signature_move", "diegetic_ui", "caption_accent", "cut_speed",
       "runtime", "n_shots", "shots"]
for k in req:
    if k not in doc:
        errs.append("missing top-level key: " + k)

if doc.get("n_shots") != len(shots):
    errs.append("n_shots %s != len(shots) %d" % (doc.get("n_shots"), len(shots)))

total = round(sum(float(s["dur"]) for s in shots), 3)
if abs(total - float(doc["runtime"])) > 0.10:
    errs.append("sum(dur)=%.3f vs runtime=%.1f" % (total, float(doc["runtime"])))

types = [s["type"] for s in shots]
valid = set(["establish", "town_breath", "follow", "two_shot", "face_hold",
             "tight_face", "loom", "ground_insert", "ortho_top", "orbit",
             "dutch", "beam_rig"])
for t in set(types):
    if t not in valid:
        errs.append("invalid shot type: " + t)

if len(set(types)) < 4:
    errs.append("need 4 distinct shot types")
if types.count("ground_insert") < 2:
    errs.append("need 2 ground_insert")
if types.count("face_hold") + types.count("tight_face") < 3:
    errs.append("need 3 face_hold or tight_face")
if types.count("follow") < 2:
    errs.append("need 2 follow")

heights = [s["height"] for s in shots]
run, prev = 1, heights[0]
for h in heights[1:]:
    run = run + 1 if h == prev else 1
    if run > 5:
        errs.append("more than 5 consecutive shots at height " + h)
    prev = h

rt = float(doc["runtime"])
if not (25 <= rt <= 180):
    errs.append("runtime outside 25-180s")

steps = {
    "establish": [2.0, 2.5, 3.0], "town_breath": [2.0, 2.5, 3.0],
    "follow": [1.5, 2.0, 2.5], "two_shot": [1.5, 2.0, 2.5],
    "face_hold": [1.0, 1.5, 2.0], "tight_face": [0.8, 1.1, 1.5],
    "loom": [1.5, 2.0, 2.5], "ground_insert": [2.0, 3.0, 4.0],
    "ortho_top": [1.0, 1.5, 2.0], "orbit": [3.0, 4.5, 6.0],
    "dutch": [1.5, 2.0, 2.5], "beam_rig": [2.0, 3.0, 4.0],
}
N = int(doc["seed"].rsplit("-", 1)[1])
for s in shots:
    allowed = steps.get(s["type"])
    if allowed and round(float(s["dur"]), 2) not in [round(a, 2) for a in allowed]:
        errs.append("shot %s dur not an allowed step" % s["n"])

prev_side = None
for s in shots:
    if s.get("side") == "centre" and prev_side == "centre":
        warns.append("shot %s centre twice in a row" % s["n"])
    prev_side = s.get("side")

print("shots:", len(shots))
print("sum(dur):", total, "runtime:", rt)
print("heights:", "".join(heights))
print("types:", len(set(types)), "distinct")
for w in warns:
    print("WARN ", w)
for e in errs:
    print("ERROR", e)
print("RESULT:", "FAIL" if errs else "PASS")
sys.exit(1 if errs else 0)
