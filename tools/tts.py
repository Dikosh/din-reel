#!/usr/bin/env python3
"""Озвучка сценария: ElevenLabs with-timestamps (финал) или бесплатный --draft (macOS say / espeak-ng).
Результат: <out>/voice.mp3 и <out>/words.json (тайминги каждого слова, привязка к сценам)."""
import argparse, base64, hashlib, json, os, shutil, sys, urllib.request, urllib.error
from common import load_json, die, tokens, scene_text, run, probe_duration, read_env, FFMPEG

# Голос для чернового режима по языку (macOS say -v <имя>). Список своих: say -v '?'
SAY_VOICES = {"ru": "Milena", "en": "Samantha", "de": "Anna", "fr": "Thomas", "es": "Monica", "it": "Alice", "uk": "Lesya"}
ESPEAK_LANG = {"ru": "ru", "en": "en", "de": "de", "fr": "fr", "es": "es", "it": "it", "uk": "uk", "kk": "ru"}


def build(script):
    toks, owner = [], []
    for i, sc in enumerate(script.get("scenes") or []):
        t = scene_text(sc)
        if not t:
            die("сцена %s: пустой текст озвучки" % sc.get("id", i))
        for w in tokens(t):
            toks.append(w)
            owner.append(sc["id"])
    if not toks:
        die("нет текста для озвучки")
    return toks, owner


def draft(text, outdir, toks, lang):
    """Бесплатный голос. Тайминги слов — оценка по длине слов (для сборки черновика достаточно)."""
    wav = os.path.join(outdir, "voice_draft.wav")
    txt = os.path.join(outdir, "_draft.txt")
    open(txt, "w", encoding="utf-8").write(text)
    if shutil.which("say"):
        voice = os.environ.get("REEL_DRAFT_VOICE") or SAY_VOICES.get(lang[:2], "Samantha")
        aiff = os.path.join(outdir, "voice.aiff")
        p = run(["say", "-v", voice, "-o", aiff, "-f", txt], check=False)
        if p.returncode != 0:
            die("say не смог голосом «%s» (%s). Список голосов: say -v '?'; задай REEL_DRAFT_VOICE=<имя>" % (voice, p.stderr.strip()[:200]))
        src = aiff
    elif shutil.which("espeak-ng") or shutil.which("espeak"):
        eb = shutil.which("espeak-ng") or shutil.which("espeak")
        run([eb, "-v", ESPEAK_LANG.get(lang[:2], "en"), "-f", txt, "-w", wav])
        src = wav
    else:
        die("для чернового голоса нужен macOS `say` или `espeak-ng`. Без них используй финальный голос ElevenLabs (без --draft).")
    run([FFMPEG, "-y", "-loglevel", "error", "-i", src, "-ar", "44100", "-b:a", "128k", os.path.join(outdir, "voice.mp3")])
    for f in (txt, wav):
        if os.path.exists(f):
            os.remove(f)
    dur = probe_duration(os.path.join(outdir, "voice.mp3"))
    weights = [len(w) + 1 for w in toks]
    k = dur / sum(weights)
    res, t = [], 0.0
    for w, wt in zip(toks, weights):
        e = t + wt * k
        res.append((t, min(e - k, dur)))
        t = e
    return dur, res


def api(text, voice, outdir, toks, key):
    vid = voice.get("voice_id")
    if not vid:
        die("в script.json → voice нет voice_id (id голоса ElevenLabs)")
    url = "https://api.elevenlabs.io/v1/text-to-speech/%s/with-timestamps?output_format=mp3_44100_128" % vid
    body = {"text": text, "model_id": voice.get("model_id", "eleven_v4"),
            "voice_settings": {"stability": voice.get("stability", 0.5),
                               "similarity_boost": voice.get("similarity_boost", 0.8)}}
    if voice.get("speed"):  # ElevenLabs: 0.7–1.2
        body["voice_settings"]["speed"] = float(voice["speed"])
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=180))
    except urllib.error.HTTPError as e:
        die("ElevenLabs HTTP %d: %s" % (e.code, e.read().decode("utf-8", "replace")[:400]))
    except Exception as e:
        die("запрос ElevenLabs не удался: %s" % e)
    al = r.get("alignment") or r.get("normalized_alignment")
    if not r.get("audio_base64") or not al:
        die("в ответе нет audio_base64/alignment")
    open(os.path.join(outdir, "voice.mp3"), "wb").write(base64.b64decode(r["audio_base64"]))
    ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    words, cur = [], None
    for c, s, e in zip(ch, st, en):
        if c.isspace():
            cur = None
            continue
        if cur is None:
            cur = [s, e]
            words.append(cur)
        cur[1] = e
    if len(words) != len(toks):
        die("слов в alignment (%d) != слов в тексте (%d): уберите из tts_text символы, которые голос читает отдельно" % (len(words), len(toks)))
    return probe_duration(os.path.join(outdir, "voice.mp3")), [tuple(w) for w in words]


def main():
    ap = argparse.ArgumentParser(description="TTS: voice.mp3 + words.json (тайминги слов по сценам).")
    ap.add_argument("script")
    ap.add_argument("--out", required=True, help="папка вывода, обычно assets/voice")
    ap.add_argument("--draft", action="store_true", help="бесплатно: say/espeak-ng, тайминги оценкой")
    ap.add_argument("--env", help="файл с ELEVENLABS_API_KEY (по умолчанию: переменная окружения, .reels/.env, .env)")
    ap.add_argument("--force", action="store_true", help="игнорировать кэш")
    a = ap.parse_args()
    script = load_json(a.script)
    lang = str(script.get("lang", "ru"))
    toks, owner = build(script)
    text = " ".join(toks)
    voice = script.get("voice") or {}
    mode = "draft" if a.draft else "api"
    h = hashlib.sha256(json.dumps([mode, text, voice], ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    os.makedirs(a.out, exist_ok=True)
    mp3, wj, hf = [os.path.join(a.out, n) for n in ("voice.mp3", "words.json", "voice.hash")]
    if not a.force and all(os.path.exists(p) for p in (mp3, wj, hf)) and open(hf).read().strip() == h:
        print("кэш: текст и настройки не изменились, синтез не вызывался (%s)" % wj)
        return
    if a.draft:
        dur, tm = draft(text, a.out, toks, lang)
    else:
        key = read_env("ELEVENLABS_API_KEY", [a.env] if a.env else [], required=True,
                       hint="(ключ берётся на elevenlabs.io → Profile → API keys). Без ключа: --draft")
        dur, tm = api(text, voice, a.out, toks, key)
    words = [{"w": w, "scene": o, "start": round(s, 3), "end": round(e, 3)} for w, o, (s, e) in zip(toks, owner, tm)]
    json.dump({"duration": round(dur, 3), "mode": mode, "words": words}, open(wj, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    open(hf, "w").write(h)
    print("OK [%s]: %d слов, %.2f с -> %s, %s" % (mode, len(words), dur, mp3, wj))


if __name__ == "__main__":
    main()
