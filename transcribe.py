import json, os, subprocess
import numpy as np
from faster_whisper import WhisperModel
raw = subprocess.run(["ffmpeg","-v","error","-i","voice.wav","-f","s16le","-ac","1","-ar","16000","-"], capture_output=True, check=True).stdout
audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32)/32768.0
model = WhisperModel("base", device="cpu", compute_type="int8", download_root=os.environ.get("WHISPER_MODEL_DIR") or None)
segments, info = model.transcribe(audio, language="en", word_timestamps=True, vad_filter=True)
words=[]; full=[]
for seg in segments:
    full.append(seg.text.strip())
    for w in seg.words or []:
        words.append({"word": w.word.strip(), "start": round(w.start,3), "end": round(w.end,3), "prob": round(w.probability,3)})
out={"transcript":" ".join(full),"words":words}
json.dump(out, open("words.json","w"), indent=1)
print(out["transcript"]); print("N words:", len(words))
for w in words: print(f'{w["start"]:6.2f} {w["word"]}')
