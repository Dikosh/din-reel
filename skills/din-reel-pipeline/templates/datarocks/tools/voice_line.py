#!/usr/bin/env python3
"""Один запрос ElevenLabs на одну фразу v5 (тот же голос и настройки): python3 tools/voice_line.py 5 → assets/voice/take-v5-l5.{mp3,json}"""
import json, os, sys, base64, urllib.request
sys.argv_i = int(sys.argv[1]); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "assets/voice")
exec(open(os.path.join(ROOT, "tools/voice.py")).read().split("def key")[0].split("LINES = [")[0].replace("import json, os, subprocess, base64, urllib.request", ""))
src = open(os.path.join(ROOT, "tools/voice.py"), encoding="utf-8").read(); ns = {}
exec("LINES = [" + src.split("LINES = [")[1].split("\nDISPLAY")[0], ns)
line = ns["LINES"][sys.argv_i]
k = next(l.split("=", 1)[1].strip().strip('"') for l in open(os.environ.get("REEL_ENV", os.path.join(ROOT, "..", ".env")), encoding="utf-8") if l.startswith("ELEVENLABS_API_KEY="))
body = json.dumps({"text": line, "model_id": "eleven_v4", "language_code": "ru", "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}).encode()
req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/ogi2DyUAKJb7CEdqqvlU/with-timestamps?output_format=mp3_44100_192", data=body, headers={"xi-api-key": k, "Content-Type": "application/json"})
r = json.load(urllib.request.urlopen(req, timeout=180))
open(os.path.join(OUT, f"take-v5-l{sys.argv_i}.mp3"), "wb").write(base64.b64decode(r["audio_base64"])); json.dump(r["alignment"], open(os.path.join(OUT, f"take-v5-l{sys.argv_i}.json"), "w"), ensure_ascii=False)
print("ok", line)
