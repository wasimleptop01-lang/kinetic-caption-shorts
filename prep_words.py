import json
script = open("script.txt").read().split()
wj = json.load(open("words.json"))["words"]
assert len(script) == 125, len(script)
assert len(wj) == 129, len(wj)
# Ryan-voice ASR mapping (verified by reading words.json):
# - script 0..52  <-> ASR 0..52 (1:1; script "ten" heard as "10",
#   "facebook dot com slash hacked" garbled to "this .com. It'll all act"
#   but token count/positions match 1:1)
# - script 53 "two-factor" = ASR 53 "two" + 54 "factor"
# - script 54..56 <-> ASR 55..57 (offset +1)
# - script 57 "login" = ASR 58 "log" + 59 "in"
# - script 58..123 <-> ASR 60..125 (offset +2)
# - script 124 "anytime." = ASR 126 "in" + 127 "a" + 128 "time."
out = []
for i, tok in enumerate(script):
    if i <= 52:
        w = wj[i]; s, e, a = w["start"], w["end"], w["word"]
    elif i == 53:
        s = wj[53]["start"]; e = wj[54]["end"]; a = wj[53]["word"] + " " + wj[54]["word"]
    elif i <= 56:
        w = wj[i + 1]; s, e, a = w["start"], w["end"], w["word"]
    elif i == 57:
        s = wj[58]["start"]; e = wj[59]["end"]; a = wj[58]["word"] + " " + wj[59]["word"]
    elif i <= 123:
        w = wj[i + 2]; s, e, a = w["start"], w["end"], w["word"]
    else:
        s = wj[126]["start"]; e = wj[128]["end"]; a = "in a time."
    out.append({"display": tok, "start": s, "end": e, "asr": a})
json.dump(out, open("display_words.json", "w"), indent=1)
print("display words:", len(out), "| coverage:", out[0]["start"], "->", out[-1]["end"])
