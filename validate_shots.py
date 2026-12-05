import json, sys, os

doc = json.load(open("shots.json"))
shots = doc["shots"]
errs, warns = [], []

if os.path.exists("words.json"):
    words = json.load(open("words.json"))
    if isinstance(words, dict):
        words = words.get("words", [])
else:
    words = []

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
rt = float(doc["runtime"])
if abs(total - rt) > 0.10:
    errs.append("sum(dur)=%.3f vs runtime=%.3f" % (total, rt))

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

if not (25 <= rt <= 180):
    warns.append("runtime %.1f outside 25-180s" % rt)

# cut accuracy against the real voice
if words:
    ends = [round(float(w["end"]), 3) for w in words]
    tol = 0.05
    for s in shots:
        c = round(float(s["cut_at"]), 3)
        if c == 0.0:
            continue
        nearest = min(ends, key=lambda e: abs(e - c))
        if abs(nearest - c) > tol:
            errs.append("shot %s cuts at %.3f, not on a word boundary (nearest %.3f)"
                        % (s["n"], c, nearest))
    drift = abs(round(float(shots[-1]["cut_at"]) + float(shots[-1]["dur"]), 3) - ends[-1])
    if drift > 0.10:
        errs.append("picture ends %.3fs off the audio" % drift)
    print("audio length:", ends[-1])
else:
    warns.append("no words.json - cut accuracy not checked")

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
