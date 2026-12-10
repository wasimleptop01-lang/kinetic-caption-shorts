# Kinetic Caption Shorts

A code-only pipeline for building vertical short videos (1080×1920) in which
**every spoken word triggers a visual change** — kinetic captions that
highlight word by word, panel highlights that step in time with the narration,
a stepped push-in zoom per word, and bounce-in verdict chips. No video editor,
no stock footage, no templates: every frame is drawn programmatically with
Pillow and encoded with ffmpeg.

The pipeline was written for a short educational video series and is published
here as the working code behind it, including the full renderer for the first
episode.

## How it works

| Step | Script | What it does |
|------|--------|--------------|
| 1 | `transcribe.py` | Transcribes the narration (`voice.wav`) with faster-whisper and writes word-level timestamps to `words.json`. |
| 2 | `prep_words.py` | Aligns the *script's* exact words to the ASR timings, producing `display_words.json` — captions always show the correct script text, timed by the real audio. (The mapping in this file is the worked instance for the example episode; the offsets must be re-derived per episode by comparing `words.json` with the script.) |
| 3 | `music_gen.py` | Synthesizes an original music bed from scratch with numpy (chord pads, sub-bass, shimmer, a riser and impact into the end card) and ducks it −6 dB under the spoken words using the word timings. |
| 4 | `build_video.py` | Renders the video frame by frame: scenes keyed to word indices, per-word zoom and highlight stepping, kinetic captions (current word in gold, underlined), and an end card. Pipes raw frames to ffmpeg and muxes `final_audio.wav`. |
| 5 | `qc_sync.py` | Automated sync check: samples frames just before/after sampled word boundaries in the rendered MP4 and verifies the picture actually changes on the word — a word↔visual sync spot-check (18 words in the example). |

The method behind the pipeline — one visual beat per spoken phrase, verified
against the actual audio rather than the script — is documented in
[`docs/word-by-word-alignment.md`](docs/word-by-word-alignment.md).

## Example

`examples/ep01/` contains the script and the aligned word timings
(`display_words.json`) for the first episode the pipeline produced, a
53-second explainer on what to do in the first ten minutes after a Facebook
account is hacked. `build_video.py` is that episode's renderer, so its scene
text and layout are episode-specific; the caption, timing, music and QC
machinery is the reusable part.

## Requirements

- Python 3.10+
- ffmpeg on the PATH
- Python packages: `faster-whisper`, `Pillow`, `numpy`, `scipy`
  (see `requirements.txt`)
- DejaVu fonts (the renderer loads DejaVu Sans / Sans Mono from
  `/usr/share/fonts/truetype/dejavu/` — adjust `FD` in `build_video.py`
  for other systems)

## Usage

Work in one folder per episode:

```bash
# 1. Put your narration recording and its exact script in the folder
#    voice.wav   — the narration audio
#    script.txt  — the narration text, word for word

# 2. Transcribe with word timestamps
python3 transcribe.py            # -> words.json

# 3. Align script words to the timings (adapt the mapping first — see above)
python3 prep_words.py            # -> display_words.json

# 4. Synthesize the music bed (set DUR in music_gen.py to your audio length)
python3 music_gen.py             # -> music_bed.wav

# 5. Mix narration + bed into final_audio.wav (e.g. with ffmpeg),
#    then render
python3 build_video.py           # -> ep01-video.mp4

# 6. Verify word↔visual sync on the render
python3 qc_sync.py
```

The end card can show a circular headshot: put your own photo at
`headshot.jpg` next to the scripts (or set `HEADSHOT_PATH`). No photo is
included in this repository; without one, a plain placeholder disc is drawn.

## License

MIT — see [`LICENSE`](LICENSE).
