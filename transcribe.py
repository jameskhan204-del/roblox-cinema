import json, sys

AUDIO = sys.argv[1] if len(sys.argv) > 1 else "voice.mp3"
OUT = "words.json"

from faster_whisper import WhisperModel

model = WhisperModel("base", device="cpu", compute_type="int8")
segments, info = model.transcribe(AUDIO, word_timestamps=True, beam_size=5)

words = []
for seg in segments:
    for w in seg.words:
        t = w.word.strip()
        if not t:
            continue
        words.append({"word": t,
                      "start": round(float(w.start), 3),
                      "end": round(float(w.end), 3)})

if not words:
    print("ERROR no words transcribed")
    sys.exit(1)

json.dump(words, open(OUT, "w"), indent=0)
print("words:", len(words))
print("duration:", words[-1]["end"])
print("head:", " ".join(w["word"] for w in words[:12]))
print("tail:", " ".join(w["word"] for w in words[-8:]))
