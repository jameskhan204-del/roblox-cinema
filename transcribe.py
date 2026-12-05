import json, subprocess, sys

AUDIO = sys.argv[1] if len(sys.argv) > 1 else "voice.mp3"
OUT = "words.json"
SR = 16000

import numpy as np
from faster_whisper import WhisperModel

# decode with ffmpeg and hand whisper a float32 array.
# this avoids faster-whisper's internal PyAV call, which breaks on some
# av/faster-whisper version pairs (metadata_errors kwarg).
raw = subprocess.run(
    ["ffmpeg", "-v", "quiet", "-i", AUDIO, "-f", "s16le",
     "-acodec", "pcm_s16le", "-ac", "1", "-ar", str(SR), "-"],
    capture_output=True,
)
if raw.returncode != 0 or not raw.stdout:
    print("ERROR ffmpeg could not decode", AUDIO)
    print(raw.stderr.decode("utf-8", "replace")[-800:])
    sys.exit(1)

audio = np.frombuffer(raw.stdout, np.int16).astype(np.float32) / 32768.0
print("decoded %.2f s of audio" % (len(audio) / SR))

model = WhisperModel("base", device="cpu", compute_type="int8")
segments, info = model.transcribe(audio, word_timestamps=True, beam_size=5,
                                  language="en")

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
