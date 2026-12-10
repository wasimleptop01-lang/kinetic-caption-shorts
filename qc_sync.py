import json, subprocess
import numpy as np
words = json.load(open("display_words.json"))
checks = [0, 5, 9, 18, 25, 33, 41, 49, 53, 64, 75, 81, 90, 99, 108, 115, 121, 124]
def frame(t):
    raw = subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.3f}","-i","ep01-video.mp4","-frames:v","1","-f","rawvideo","-pix_fmt","gray","-s","270x480","-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).astype(np.float32)
passed = 0
for i in checks:
    s = words[i]["start"]
    d = np.abs(frame(max(0, s-0.09)) - frame(s+0.09)).mean()
    ok = d > 0.15
    passed += ok
    print(f'word {i:3d} "{words[i]["display"]}" start={s:5.2f}s  meanDiff={d:6.2f}  {"PASS" if ok else "FAIL"}')
print(f"SYNC: {passed}/{len(checks)} PASS")
