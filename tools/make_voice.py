"""Make the English Mode voice clips for Pixel Guardians with Kokoro (af_heart, speed 0.92).

Run where Kokoro works (needs internet the first time to fetch the model):
    pip install kokoro soundfile
    # ffmpeg must be installed too (brew install ffmpeg / apt install ffmpeg)
    python tools/make_voice.py
Then commit the new audio/ folder (or zip it and send it to Claude).
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from kokoro import KPipeline

VOICE, SPEED = "af_heart", 0.92
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
lines = json.load(open(os.path.join(here, "voice_lines.json"), encoding="utf-8"))
out = os.path.join(root, "audio"); os.makedirs(out, exist_ok=True)
pipe = KPipeline(lang_code="a")  # American English
done = []
for i, ln in enumerate(lines, 1):
    mp3 = os.path.join(out, ln["file"] + ".mp3")
    if not os.path.exists(mp3):
        chunks = [a for _, _, a in pipe(ln["text"], voice=VOICE, speed=SPEED)]
        audio = np.concatenate([np.asarray(c) for c in chunks])
        wav = mp3[:-4] + ".wav"
        sf.write(wav, audio, 24000)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav,
                        "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse",
                        "-ac", "1", "-b:a", "64k", mp3], check=True)
        os.remove(wav)
    done.append(ln["file"])
    print(f"{i}/{len(lines)}  {ln['text']}")
json.dump({"voice": VOICE, "speed": SPEED, "files": done}, open(os.path.join(out, "manifest.json"), "w"))
print("Done:", len(done), "clips in", out)
