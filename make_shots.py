import json, sys, re

"""Build shots.json from real word timings in words.json.

Cut times are computed proportionally from the audio length, weighted by shot
type, then snapped to the nearest spoken word boundary. Durations are never
typed by hand and never drift off the voice.
"""

# (type, height, lens, move, side, weight)
PLAN = [
    ("establish",     "H", 30, "crane_down", "centre", 1.20),
    ("ground_insert", "G", 28, "static",     "left",   1.00),
    ("loom",          "L", 24, "tilt_up",    "right",  0.85),
    ("town_breath",   "H", 35, "drift",      "centre", 1.10),
    ("follow",        "E", 35, "forward",    "left",   0.80),
    ("face_hold",     "E", 50, "static",     "centre", 0.75),
    ("face_hold",     "E", 50, "micro_push", "right",  0.75),
    ("follow",        "E", 35, "backward",   "left",   0.70),
    ("tight_face",    "E", 85, "static",     "centre", 0.50),
    ("loom",          "L", 24, "tilt_up",    "right",  0.85),
    ("ground_insert", "G", 28, "static",     "left",   0.90),
    ("orbit",         "E", 35, "orbit_360",  "centre", 1.40),
]

SUBJ = {"follow": "kid_a", "face_hold": "kid_a", "tight_face": "kid_a",
        "orbit": "kid_a"}


def main():
    words = json.load(open("words.json"))
    if isinstance(words, dict):
        words = words.get("words", [])
    if not words:
        print("ERROR words.json is empty")
        return 1

    ends = [round(float(w["end"]), 3) for w in words]
    audio_len = ends[-1]

    wsum = sum(p[5] for p in PLAN)
    targets, acc = [], 0.0
    for p in PLAN:
        acc += p[5]
        targets.append(audio_len * acc / wsum)

    # snap each target to the nearest word end, strictly increasing
    bounds, min_gap = [], audio_len * 0.02
    cursor_t = 0.0
    for i, tgt in enumerate(targets):
        if i == len(targets) - 1:
            bound = audio_len
        else:
            best = None
            for e in ends:
                if e > cursor_t + min_gap and e >= tgt - 0.9:
                    if best is None or abs(e - tgt) < abs(best - tgt):
                        best = e
                    if e >= tgt:
                        break
            if best is None:
                best = audio_len
            bound = best
        if bound <= cursor_t + min_gap:
            print("ERROR shot %d collapsed (bound %.3f <= %.3f)" % (i + 1, bound, cursor_t))
            return 1
        bounds.append(bound)
        cursor_t = bound

    shots, prev_t, prev_i = [], 0.0, 0
    for n, (bound, spec) in enumerate(zip(bounds, PLAN), start=1):
        ty, h, lens, move, side, _w = spec
        dur = round(bound - prev_t, 3)
        w_out = max(prev_i, sum(1 for e in ends if e <= bound) - 1)
        shots.append({
            "n": n, "type": ty, "height": h, "lens": lens, "dur": dur,
            "cut_at": prev_t, "word_in": prev_i, "word_out": w_out,
            "subject": SUBJ.get(ty, "clock"), "move": move,
            "dist": 1, "side": side,
        })
        prev_t = bound
        prev_i = w_out + 1

    doc = {
        "seed": "SUBURBAN-STREET-TOY-PLASTIC-00",
        "genre": "wholesome",
        "structure": "the_rule",
        "rule": "The clock has never struck twelve; the town lives inside that last minute.",
        "motif": "clock",
        "environment": {"base": "suburban_street", "dressing": "clear_day",
                        "flavour": "suburban_brick"},
        "palette": "suburban_day",
        "lighting": "FLAT_DAY",
        "theme": "toy_plastic",
        "camera_language": "MIXED",
        "antagonist": "abstract_rule",
        "cast": "kid_protagonist",
        "signature_move": "orbit_360",
        "diegetic_ui": "in_world_sign",
        "caption_accent": "orange",
        "cut_speed": "wholesome",
        "runtime": round(audio_len, 2),
        "n_shots": len(shots),
        "shots": shots,
    }
    json.dump(doc, open("shots.json", "w"), indent=2)
    print("wrote shots.json  shots=%d  runtime=%.3f" % (len(shots), audio_len))
    for s in shots:
        print("  %2d %-13s %5.2fs  cut %5.2fs  words %d-%d"
              % (s["n"], s["type"], s["dur"], s["cut_at"], s["word_in"], s["word_out"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
