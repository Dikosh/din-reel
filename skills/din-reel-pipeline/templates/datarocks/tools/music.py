#!/usr/bin/env python3
import json, os, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
key = next(l.split("=", 1)[1].strip().strip('"') for l in open(os.environ.get("REEL_ENV", os.path.join(ROOT, "..", ".env")), encoding="utf-8") if l.startswith("ELEVENLABS_API_KEY="))
dur = json.load(open(os.path.join(ROOT, "assets/voice/lines.json")))["total"]
MOOD = ("modern agro-tech theme in bright daylight, starts on the first beat with a light driving pulse and soft low synth, "
        "a subtle ticking clock texture with small rising steps as hours pile up, mild tension building until 75 percent, "
        "then a clean warm resolving lift and everything becomes calm and even, "
        "from 80 percent a confident steady groove at 100 bpm with warm plucks and deep bass, inviting and trustworthy, resolved final chord at the end")
body = json.dumps({"prompt": f"Instrumental background music for a short company reel. {MOOD}. No vocals, no lead melody in the voice range, leaves room for a voiceover.",
                   "music_length_ms": round((dur + 2.0) * 1000), "model_id": "music_v2_5", "force_instrumental": True}).encode()
req = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192", data=body, headers={"xi-api-key": key, "Content-Type": "application/json"})
open(os.path.join(ROOT, "assets/bgm/music.mp3"), "wb").write(urllib.request.urlopen(req, timeout=300).read())
print("ok music.mp3")
