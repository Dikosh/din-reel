#!/usr/bin/env python3
"""Проверка окружения: что установлено и какие этапы конвейера тебе доступны. Ключи не печатаются.
  doctor.py            быстрая проверка
  doctor.py --deep     + проверка ключа ElevenLabs и токена Instagram запросами к их API (расходов нет)
Записывает .reels/plugin_root (путь к плагину), чтобы агенты находили инструменты."""
import argparse, json, os, platform, re, shutil, subprocess, sys, urllib.error, urllib.request
from common import read_env, FFMPEG, FFPROBE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OK, NO, OPT = "✓", "✗", "–"


def ver(cmd):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return (p.stdout or p.stderr).strip().splitlines()[0]
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--deep", action="store_true")
    a = ap.parse_args()
    rows, need = [], []

    def row(mark, name, info, hint=""):
        rows.append((mark, name, info))
        if mark == NO and hint:
            need.append("%s: %s" % (name, hint))

    row(OK if sys.version_info >= (3, 9) else NO, "Python 3.9+", platform.python_version(), "установи Python 3.9+")
    ff = ver([FFMPEG, "-version"])
    row(OK if ff else NO, "ffmpeg", (ff or "не найден")[:60], "macOS: brew install ffmpeg · Linux: apt install ffmpeg · Windows: winget install ffmpeg")
    if ff:
        enc = subprocess.run([FFMPEG, "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
        row(OK if "libx264" in enc and re.search(r"\baac\b", enc) else NO, "ffmpeg: libx264 + aac", "кодеки для Instagram", "нужна сборка ffmpeg с libx264 и aac")
    row(OK if ver([FFPROBE, "-version"]) else NO, "ffprobe", "", "ставится вместе с ffmpeg")
    nv = ver(["node", "-v"])
    major = int(re.sub(r"\D.*", "", nv.lstrip("v"))) if nv and re.match(r"v\d+", nv) else 0
    row(OK if major >= 18 else NO, "Node.js 18+", nv or "не найден", "https://nodejs.org (нужен для HyperFrames — рендера сцены)")
    row(OK if shutil.which("npx") else NO, "npx", "", "ставится вместе с Node.js")
    skill = [p for p in (os.path.expanduser("~/.claude/skills/hyperframes"), ".claude/skills/hyperframes") if os.path.isdir(p)]
    row(OK if skill else NO, "скилл hyperframes", skill[0] if skill else "не найден",
        "npx skills add heygen-com/hyperframes   (сборщик ролика читает его правила)")
    draft = shutil.which("say") or shutil.which("espeak-ng") or shutil.which("espeak")
    row(OK if draft else OPT, "черновой голос (бесплатно)", os.path.basename(draft) if draft else "нет say/espeak-ng — черновик придётся озвучивать ElevenLabs")
    el = read_env("ELEVENLABS_API_KEY")
    row(OK if el else OPT, "ELEVENLABS_API_KEY", "задан" if el else "не задан — будет только черновой голос")
    ig = read_env("IG_ACCESS_TOKEN") and read_env("IG_USER_ID")
    row(OK if ig else OPT, "Instagram API (IG_ACCESS_TOKEN + IG_USER_ID)", "заданы" if ig else "не заданы — публикация вручную, статистика недоступна")
    if a.deep:
        if el:
            try:
                req = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": el})
                j = json.load(urllib.request.urlopen(req, timeout=20))
                row(OK, "ElevenLabs: ключ рабочий", "тариф %s, осталось символов: %s" % (j.get("tier"), (j.get("character_limit", 0) or 0) - (j.get("character_count", 0) or 0)))
            except urllib.error.HTTPError as e:
                row(NO, "ElevenLabs: ключ", "HTTP %d" % e.code, "ключ не принят; проверь на elevenlabs.io → API keys (нужны права text-to-speech)")
            except Exception as e:
                row(OPT, "ElevenLabs", "не проверил: %s" % e)
        if ig:
            host = read_env("IG_API_HOST") or "graph.facebook.com"
            try:
                url = "https://%s/%s/%s?fields=username&access_token=%s" % (host, read_env("IG_API_VERSION") or "v21.0", read_env("IG_USER_ID"), read_env("IG_ACCESS_TOKEN"))
                j = json.load(urllib.request.urlopen(url, timeout=20))
                row(OK, "Instagram: токен рабочий", "аккаунт @%s" % j.get("username"))
            except urllib.error.HTTPError as e:
                row(NO, "Instagram: токен", "HTTP %d" % e.code, "токен не принят или истёк; см. references/instagram-api.md")
            except Exception as e:
                row(OPT, "Instagram", "не проверил: %s" % e)
    w = max(len(r[1]) for r in rows)
    for m, n, i in rows:
        print("%s  %-*s  %s" % (m, w, n, i))
    must = all(r[0] == OK for r in rows if r[1] in ("Python 3.9+", "ffmpeg", "ffprobe", "Node.js 18+", "npx"))
    print()
    print("Что доступно:")
    print("  %s сценарий, фактчек, маркетинг, сборка черновика" % (OK if must and draft else (OK if must else NO)))
    print("  %s финальный голос ElevenLabs" % (OK if el else OPT))
    print("  %s публикация и статистика через Instagram API" % (OK if ig else OPT))
    if need:
        print("\nЧто поставить:")
        for n in need:
            print("  - " + n)
    os.makedirs(".reels", exist_ok=True)
    open(os.path.join(".reels", "plugin_root"), "w").write(ROOT + "\n")
    sys.exit(0 if must else 1)


if __name__ == "__main__":
    main()
