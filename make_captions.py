import json, sys
from collections import OrderedDict

OUT = "captions.ass"
W, H = 720, 1280

ACCENT = OrderedDict((k, None) for k in [
    "twelve", "never", "hundred", "eleven", "fifty-nine", "fifty",
    "minute", "nobody", "tonight", "speaks", "every", "door", "opens", "once",
])

HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: %d
PlayResY: %d
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Plain,DejaVu Sans,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,7,3,2,40,40,150,1
Style: Acc,DejaVu Sans,96,&H00165AC8,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,7,3,2,40,40,150,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" % (W, H)


def ts(t):
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return "%d:%02d:%05.2f" % (h, m, s)


def clean(w):
    return w.replace("{", "(").replace("}", ")").replace("\n", " ").strip()


def main():
    words = json.load(open("words.json"))
    if isinstance(words, dict):
        words = words.get("words", [])
    if not words:
        print("ERROR empty words.json")
        return 1

    lines = [HEAD]
    for i, w in enumerate(words):
        start = float(w["start"])
        end = float(w["end"])
        if end <= start:
            end = start + 0.12
        if i + 1 < len(words):
            nxt = float(words[i + 1]["start"])
            if nxt > end:
                end = min(nxt, end + 0.25)
        key = clean(w["word"]).lower().strip(".,!?")
        style = "Acc" if key in ACCENT else "Plain"
        lines.append("Dialogue: 0,%s,%s,%s,,0,0,0,,{\\fad(40,0)}%s"
                     % (ts(start), ts(end), style, clean(w["word"])))

    open(OUT, "w").write("\n".join(lines) + "\n")
    print("wrote", OUT, "cues:", len(words))
    print("accented:", sum(1 for w in words
                           if clean(w["word"]).lower().strip(".,!?") in ACCENT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
