#!/usr/bin/env python3
"""FB Problem Series EP01 — 'Facebook account hacked? 5 things in the first
10 minutes.' Vertical 1080x1920 Reel built to the owner's per-word standard:
kinetic captions from Whisper word timestamps (display text = exact script,
125/125 words), stepped push-in zoom per word, panel highlight stepping per
word, bounce chips, headshot end card. Navy/gold brand. No FILES BY NZ material."""
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

B = os.path.dirname(os.path.abspath(__file__)) + "/"
W, H, FPS = 1080, 1920, 30
DUR = 53.5
NAVY = (11, 38, 65); NAVY2 = (18, 54, 94); DARK = (8, 26, 46)
GOLD = (212, 175, 55); WHITE = (245, 247, 250); DIM = (148, 160, 178)
RED = (198, 52, 52); GREEN = (34, 139, 76); PANEL = (10, 22, 40)
FD = "/usr/share/fonts/truetype/dejavu/"
def F(sz, bold=True): return ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), sz)
def FM(sz, bold=False): return ImageFont.truetype(FD + ("DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf"), sz)

words = json.load(open(B + "display_words.json"))
script = [w["display"] for w in words]
starts = [w["start"] for w in words]
N = len(words)
assert N == 125

def cur_word(t):
    cw = 0
    for i, s in enumerate(starts):
        if s <= t: cw = i
        else: break
    return cw

SCENES = [(0, 17, "hook"), (18, 32, "step1"), (33, 48, "step2"), (49, 63, "step3"),
          (64, 80, "step4"), (81, 98, "step5"), (99, 124, "end")]
def scene_of(cw):
    for a, b, n in SCENES:
        if a <= cw <= b: return a, b, n
    return SCENES[-1]

PHRASES = [(0, 5), (6, 8), (9, 17), (18, 19), (20, 32), (33, 34), (35, 48),
           (49, 50), (51, 63), (64, 65), (66, 74), (75, 80), (81, 82), (83, 98),
           (99, 108), (109, 124)]
def phrase_of(cw):
    for a, b in PHRASES:
        if a <= cw <= b: return a, b
    return PHRASES[-1]

HEAD = os.environ.get("HEADSHOT_PATH", B + "headshot.jpg")  # your own photo; not included in this repo
head = (Image.open(HEAD).convert("RGB") if os.path.exists(HEAD)
        else Image.new("RGB", (600, 600), NAVY2))  # placeholder disc if no headshot supplied

def base_canvas():
    im = Image.new("RGB", (W, H), NAVY)
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 12], fill=GOLD)
    dr.rectangle([0, H - 12, W, H], fill=GOLD)
    return im

def footer(dr):
    f = F(34, bold=False); t = "Md Nazmul Islam  ·  Data & Web Services"
    dr.text(((W - dr.textlength(t, font=f)) / 2, 1862), t, font=f, fill=GOLD)

def ctext(dr, cx, y, text, f, color):
    dr.text((cx - dr.textlength(text, font=f) / 2, y), text, font=f, fill=color)

def headline(dr, text, y=96, fsz=60, color=WHITE):
    f = F(fsz)
    while dr.textlength(text, font=f) > W - 110 and fsz > 30:
        fsz -= 4; f = F(fsz)
    ctext(dr, W / 2, y, text, f, color)

_chip_cache = {}
def chip_img(text, color, fsz=42, txtcolor=WHITE, padx=28, h=76):
    key = (text, color, fsz, txtcolor)
    if key in _chip_cache: return _chip_cache[key]
    f = F(fsz); tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    tw = tmp.textlength(text, font=f)
    im = Image.new("RGBA", (int(tw) + padx * 2, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([0, 0, im.width - 1, h - 1], h // 2, fill=color + (255,))
    dr.text((padx, (h - fsz) / 2 - 4), text, font=f, fill=txtcolor + (255,))
    _chip_cache[key] = im
    return im

def paste_bounce(img, chip, x, y, t_trig, t):
    if t < t_trig: return
    p = min(1.0, (t - t_trig) / 0.15)
    s = 0.8 + 0.2 * (1 - (1 - p) ** 3)
    w2, h2 = max(2, int(chip.width * s)), max(2, int(chip.height * s))
    c = chip.resize((w2, h2), Image.LANCZOS)
    img.paste(c, (int(x + chip.width / 2 - w2 / 2), int(y + chip.height / 2 - h2 / 2)), c)

def panel(img, title, rows, hi, top=560, hi_color=GOLD, toggles=None, red_row=None):
    """Settings/browser mock panel. rows: list of strings. hi: highlighted row idx.
    toggles: dict row_idx -> bool (draw a switch at right). red_row: idx drawn red."""
    dr = ImageDraw.Draw(img)
    x0, x1 = 70, W - 70
    rh = 118
    box_h = 118 + rh * len(rows) + 30
    dr.rounded_rectangle([x0, top, x1, top + box_h], 22, fill=PANEL, outline=(70, 95, 130), width=3)
    for k, col in enumerate([(224, 95, 85), (240, 190, 80), (90, 190, 110)]):
        dr.ellipse([x0 + 34 + k * 52, top + 34, x0 + 34 + k * 52 + 30, top + 64], fill=col)
    dr.text((x0 + 220, top + 32), title, font=FM(38), fill=DIM)
    y = top + 118
    for i, txt in enumerate(rows):
        is_red = (red_row is not None and i == red_row)
        if i == hi:
            dr.rounded_rectangle([x0 + 22, y - 6, x1 - 22, y + rh - 14], 12,
                                 outline=RED if is_red else hi_color, width=5)
        f = FM(38, bold=(i == hi))
        maxw = (x1 - x0 - 90) - (150 if toggles and i in toggles else 0)
        while dr.textlength(txt, font=f) > maxw and f.size > 24:
            f = FM(f.size - 2, bold=(i == hi))
        dr.text((x0 + 46, y + 22), txt, font=f, fill=(255, 130, 120) if is_red else WHITE)
        if toggles and i in toggles:
            on = toggles[i]
            sx, sy = x1 - 190, y + 18
            dr.rounded_rectangle([sx, sy, sx + 120, sy + 62], 31, fill=GREEN if on else (70, 90, 115))
            cx = sx + 88 if on else sx + 32
            dr.ellipse([cx - 24, sy + 7, cx + 24, sy + 55], fill=WHITE)
        y += rh
    return top + box_h

def head_circle(diam):
    im = ImageOps.fit(head, (diam, diam), Image.LANCZOS)
    mask = Image.new("L", (diam, diam), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, diam, diam], fill=255)
    out = Image.new("RGBA", (diam + 16, diam + 16), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse([0, 0, diam + 16, diam + 16], fill=GOLD + (255,))
    out.paste(im, (8, 8), mask)
    return out
HEAD_BIG = head_circle(430); HEAD_SMALL = head_circle(240)

STEPS = {
    "step1": dict(num="1", title="REPORT IT TO FACEBOOK",
                  panel_title="facebook.com/hacked",
                  rows=["My account is compromised", "This is my account", "Continue  →  secure it"],
                  verdict="✓  REPORTED TO FACEBOOK"),
    "step2": dict(num="2", title="CHANGE YOUR PASSWORD",
                  panel_title="Settings — Password",
                  rows=["New password: ••••••••••••", "Log out of all devices", "Keep only this phone signed in"],
                  verdict="✓  PASSWORD CHANGED"),
    "step3": dict(num="3", title="TURN ON 2FA",
                  panel_title="Two-factor authentication",
                  rows=["Authentication app", "Text message (SMS) code", "Save your backup codes"],
                  verdict="✓  2FA IS ON", toggles={0: True, 1: False}),
    "step4": dict(num="4", title="CHECK EMAILS & PHONES",
                  panel_title="Settings — Contact info",
                  rows=["Email — yourname@mail.com ✓", "Phone — +880 1XXX ✓", "Email — unknown@mail.com"],
                  verdict="✓  UNKNOWN REMOVED", red_from=75, red_row=2),
    "step5": dict(num="5", title="WARN YOUR FRIENDS",
                  panel_title="Your profile — New post",
                  rows=["Warning: my account was hacked", "Do not open links from it", "I am taking it back now"],
                  verdict="✓  FRIENDS WARNED"),
}

def draw_scene(cw, t):
    a, b, name = scene_of(cw)
    spoken_in = cw - a + 1
    scene_len = b - a + 1
    img = base_canvas(); dr = ImageDraw.Draw(img)
    if name == "hook":
        chip = chip_img("!  ACCOUNT COMPROMISED", RED, 40)
        paste_bounce(img, chip, W // 2 - chip.width // 2, 190, starts[0], t)
        if cw >= 0: ctext(dr, W / 2, 330, "YOUR FACEBOOK", F(92), WHITE)
        if cw >= 2: ctext(dr, W / 2, 450, "ACCOUNT", F(92), WHITE)
        if cw >= 4: ctext(dr, W / 2, 570, "GOT HACKED?", F(92), GOLD)
        if cw >= 6:
            ctext(dr, W / 2, 740, "DO NOT PANIC.", F(64), WHITE)
        if cw >= 9:
            dr.line([250, 880, 830, 880], fill=GOLD, width=8)
            ctext(dr, W / 2, 930, "DO THESE 5 THINGS", F(84), GOLD)
        if cw >= 13:
            ctext(dr, W / 2, 1060, "IN THE FIRST", F(64), WHITE)
        if cw >= 16:
            pill = chip_img("10 MINUTES", GOLD, 54, txtcolor=NAVY, padx=44, h=92)
            paste_bounce(img, pill, W // 2 - pill.width // 2, 1180, starts[16], t)
    elif name in STEPS:
        s = STEPS[name]
        # progress dots
        n = int(s["num"])
        for k in range(5):
            cx = W // 2 - 4 * 46 + k * 92
            dr.ellipse([cx - 17, 66, cx + 17, 100], fill=GOLD if k < n else (70, 90, 115))
        dr.ellipse([120, 150, 290, 320], fill=GOLD)
        ctext(dr, 205, 178, s["num"], F(110), NAVY)
        dr.text((330, 168), "STEP " + s["num"] + " OF 5", font=F(52), fill=GOLD)
        headline(dr, s["title"], 360, 64, WHITE)
        hi = min(len(s["rows"]) - 1, (spoken_in - 1) * len(s["rows"]) // scene_len)
        red_row = s.get("red_row") if ("red_from" in s and cw >= s["red_from"]) else None
        if red_row is not None: hi = red_row
        bottom = panel(img, s["panel_title"], s["rows"], hi, top=560,
                       toggles=s.get("toggles"), red_row=red_row)
        if spoken_in >= scene_len - 3:
            chip = chip_img(s["verdict"], GREEN, 44)
            paste_bounce(img, chip, 80, bottom + 44, starts[b - 3], t)
    elif name == "end":
        p = min(1.0, max(0.0, (t - starts[99]) / 0.6)); sc = 1 - (1 - p) ** 3
        d = int(446 * sc)
        if d > 8:
            hc = HEAD_BIG.resize((d, d), Image.LANCZOS)
            img.paste(hc, (W // 2 - d // 2, 430 - d // 2), hc)
            dr = ImageDraw.Draw(img)
        if cw >= 101: ctext(dr, W / 2, 700, "Md Nazmul Islam", F(72), GOLD)
        if cw >= 102: ctext(dr, W / 2, 800, "Data & Web Services", F(44, bold=False), DIM)
        if cw >= 99 + 0: pass
        if cw >= 103:
            dr.line([240, 900, 840, 900], fill=GOLD, width=6)
            ctext(dr, W / 2, 950, "FOLLOW THIS PAGE", F(84), WHITE)
        if cw >= 105:
            ctext(dr, W / 2, 1080, "A SIMPLE FACEBOOK FIX", F(54), GOLD)
            ctext(dr, W / 2, 1155, "EVERY WEEK", F(54), GOLD)
        if cw >= 121:
            pill = chip_img("MESSAGE THIS PAGE FOR HELP", GOLD, 46, txtcolor=NAVY, padx=40, h=88)
            paste_bounce(img, pill, W // 2 - pill.width // 2, 1290, starts[121], t)
        if cw >= 115:
            ctext(dr, W / 2, 1420, "Facebook  •  Pages  •  Websites", F(44, bold=False), DIM)
        if t > words[-1]["end"]:
            ctext(dr, W / 2, 1420, "Facebook  •  Pages  •  Websites", F(44, bold=False), DIM)
    if name != "end":
        zoom = min(1.06, 1 + 0.006 * max(0, spoken_in - 1))
        if zoom > 1.0:
            zw, zh = int(W / zoom), int(H / zoom)
            x0, y0 = (W - zw) // 2, int((H - zh) * 0.45)
            img = img.crop((x0, y0, x0 + zw, y0 + zh)).resize((W, H), Image.LANCZOS)
    if name == "end" and t < starts[99] + 2.1:
        r = 9 * (1 - (t - starts[99]) / 2.1)
        if r > 0.3: img = img.filter(ImageFilter.GaussianBlur(r))
    return img

def draw_captions(img, cw, t):
    dr = ImageDraw.Draw(img)
    if t <= words[-1]["end"] + 0.15:
        dr.rounded_rectangle([30, 1546, W - 30, 1836], 26, fill=NAVY2)
        a, b = phrase_of(cw)
        toks = [(i, script[i]) for i in range(a, b + 1)]
        fsz = 52
        while True:
            f = F(fsz); lines = []; line = []
            for i, tok in toks:
                trial = line + [(i, tok)]
                txt = " ".join(x[1] for x in trial)
                if dr.textlength(txt, font=f) > W - 170 and line:
                    lines.append(line); line = [(i, tok)]
                else: line = trial
            if line: lines.append(line)
            if len(lines) <= 2 or fsz <= 38: break
            fsz -= 4
        lh = fsz + 18; total = lh * len(lines)
        y = 1546 + (290 - total) / 2 + 6
        for line in lines:
            txt = " ".join(x[1] for x in line)
            x = (W - dr.textlength(txt, font=f)) / 2
            for i, tok in line:
                col = GOLD if i == cw else (WHITE if i < cw else DIM)
                dr.text((x, y), tok, font=f, fill=col)
                tw = dr.textlength(tok, font=f)
                if i == cw: dr.line([x, y + fsz + 8, x + tw, y + fsz + 8], fill=GOLD, width=5)
                x += tw + dr.textlength(" ", font=f)
            y += lh
    footer(dr)
    return img

def main():
    nframes = int(DUR * FPS)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", B + "final_audio.wav",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium",
           "-c:a", "aac", "-b:a", "160k", "-shortest", B + "ep01-video.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fn in range(nframes):
        t = fn / FPS
        cw = cur_word(t)
        img = draw_captions(draw_scene(cw, t), cw, t)
        p.stdin.write(img.tobytes())
        if fn % 300 == 0: print("frame", fn, "t=%.1f" % t, "word", cw, script[cw], flush=True)
    p.stdin.close(); p.wait()
    print("ffmpeg rc:", p.returncode)

if __name__ == "__main__":
    main()
