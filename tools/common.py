"""Общие функции din-reel: поиск ffmpeg, нормализация слов, поиск якорей, чтение ключей из окружения."""
import json, os, shutil, subprocess, sys, unicodedata


def _bin(name, env):
    return os.environ.get(env) or shutil.which(name) or name


FFMPEG = _bin("ffmpeg", "FFMPEG")
FFPROBE = _bin("ffprobe", "FFPROBE")

# Реальный темп озвучки, слов в секунду (с паузами между фразами). Подбирался по ElevenLabs eleven_v4
# для русского с speed 1.08; для других языков — ориентир, уточняй по своему голосу (script.json: "wps").
WPS_BY_LANG = {"ru": 2.1, "en": 2.5, "kk": 2.0, "uk": 2.1, "de": 2.2, "es": 2.7, "fr": 2.6}
WPS_DEFAULT = 2.3


def wps_of(script):
    if script.get("wps"):
        return float(script["wps"])
    return WPS_BY_LANG.get(str(script.get("lang", "ru"))[:2], WPS_DEFAULT)


def die(msg, code=1):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(code)


def load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        die("файл не найден: %s" % path)
    except json.JSONDecodeError as e:
        die("битый JSON в %s: %s" % (path, e))


def norm(w):
    """lower, ё->е, без знака ударения U+0301 и пунктуации (работает для любого алфавита)."""
    w = unicodedata.normalize("NFD", w.lower())
    w = w.replace("́", "")
    w = unicodedata.normalize("NFC", w).replace("ё", "е")
    return "".join(c for c in w if c.isalnum())


def tokens(text):
    """Слова текста (по пробелам), как они пойдут в озвучку."""
    return text.split()


def scene_text(scene):
    v = scene.get("voice") or {}
    return (v.get("tts_text") or v.get("text") or "").strip()


def find_anchor(word_list, anchor):
    """Индекс первого вхождения anchor в список слов, либо None. Якорь из нескольких слов — последовательностью."""
    a = [norm(x) for x in anchor.split() if norm(x)]
    if not a:
        return None
    ws = [norm(x) for x in word_list]
    for i in range(len(ws) - len(a) + 1):
        if ws[i:i + len(a)] == a:
            return i
    return None


def run(cmd, check=True):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True)
    except FileNotFoundError:
        die("не найден инструмент: %s (установи его, см. README → «Установка»)" % cmd[0])
    if check and p.returncode != 0:
        die("команда упала (%s): %s" % (os.path.basename(cmd[0]), p.stderr[-600:]))
    return p


def probe_duration(path):
    p = run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path])
    try:
        return float(p.stdout.strip())
    except ValueError:
        die("не удалось узнать длительность %s" % path)


def read_env(name, env_files=(), required=False, hint=""):
    """Значение переменной: окружение → перечисленные .env → ./.reels/.env → ./.env → ~/.config/din-reel/.env.
    Значение никогда не печатается."""
    if os.environ.get(name):
        return os.environ[name]
    cand = list(env_files) + [os.path.join(os.getcwd(), ".reels", ".env"), os.path.join(os.getcwd(), ".env"),
                              os.path.expanduser("~/.config/din-reel/.env")]
    for p in cand:
        if not p or not os.path.isfile(p):
            continue
        try:
            for line in open(p, encoding="utf-8"):
                line = line.strip()
                if line.startswith(name + "="):
                    v = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if v:
                        return v
        except OSError:
            pass
    if required:
        die("нет %s: задай переменную окружения или строку %s=... в .reels/.env %s" % (name, name, hint))
    return None


def project_dir(p):
    d = os.path.abspath(p or ".")
    if not os.path.isfile(os.path.join(d, "script.json")):
        die("в %s нет script.json — укажи папку проекта" % d)
    return d
