#!/usr/bin/env python3
"""Сканер секретов и персональных данных перед публикацией репозитория/проекта.
  scan_secrets.py <папка> [--deny слово1,слово2 ...] [--deny-file файл]
Ищет: токены и ключи (ElevenLabs, Meta/Instagram EAA/IGAA, GitHub, Google, AWS, приватные ключи), .env-файлы, строки KEY=длинное значение,
номера телефонов, e-mail, IP-адреса (кроме 127.0.0.1/0.0.0.0/документационных), SSH-адреса user@host, а также слова из --deny (имена клиентов, свои названия).
Код выхода 1, если что-то найдено. Значения находок печатаются обрезанными."""
import argparse, os, re, sys

BIN_EXT = {".png", ".jpg", ".jpeg", ".gif", ".mp3", ".mp4", ".wav", ".woff", ".woff2", ".ttf", ".ico", ".pdf", ".sqlite", ".zip", ".tgz", ".gz", ".mov"}
SKIP_DIR = {".git", "node_modules", "__pycache__", ".cache"}
PATTERNS = [
    ("токен Meta/Instagram", r"\b(?:EAA|IGAA|IGQ)[A-Za-z0-9_\-]{20,}"),
    ("ключ ElevenLabs (sk_…)", r"\bsk_[a-f0-9]{24,}\b"),
    ("ключ sk-…", r"\bsk-[A-Za-z0-9_\-]{20,}"),
    ("токен GitHub", r"\b(?:ghp|gho|ghu|ghs|ghr|github_pat)_[A-Za-z0-9_]{20,}"),
    ("ключ Google", r"\bAIza[0-9A-Za-z_\-]{30,}"),
    ("ключ AWS", r"\bAKIA[0-9A-Z]{16}\b"),
    ("приватный ключ", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("присвоение секрета", r"(?i)\b[A-Z0-9_]*(?:API_KEY|SECRET|TOKEN|PASSWORD|PASSWD)[A-Z0-9_]*\s*[=:]\s*['\"]?[A-Za-z0-9_\-/+=]{16,}"),
    ("телефон", r"(?<![\w.])\+?\d{1,2}[\s\-(]*\d{3}[\s\-)]*\d{3}[\s\-]*\d{2}[\s\-]*\d{2}(?![\w])"),
    ("e-mail", r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"),
    ("IP-адрес", r"\b(?!127\.0\.0\.1|0\.0\.0\.0|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.)\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"),
    ("ssh user@host", r"\b(?:ubuntu|root|admin|deploy)@[\w.\-]+"),
]
ALLOW_EMAIL = re.compile(r"(noreply@anthropic\.com|example\.(com|org)|@mail\.example)", re.I)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root")
    ap.add_argument("--deny", default="", help="слова через запятую, которых не должно быть (регистр не важен)")
    ap.add_argument("--deny-file", help="файл со словами, по одному в строке")
    a = ap.parse_args()
    deny = [w.strip().lower() for w in a.deny.split(",") if w.strip()]
    if a.deny_file:
        deny += [l.strip().lower() for l in open(a.deny_file, encoding="utf-8") if l.strip() and not l.startswith("#")]
    found = 0
    for d, dirs, files in os.walk(a.root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIR]
        for fn in files:
            p = os.path.join(d, fn)
            rel = os.path.relpath(p, a.root)
            if fn == ".env" or (fn.startswith(".env.") and fn != ".env.example") or fn.endswith((".pem", ".key")):
                print("ФАЙЛ СЕКРЕТОВ: %s" % rel)
                found += 1
                continue
            if os.path.splitext(fn)[1].lower() in BIN_EXT:
                continue
            try:
                txt = open(p, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            for i, line in enumerate(txt.splitlines(), 1):
                for name, pat in PATTERNS:
                    for m in re.finditer(pat, line):
                        v = m.group(0)
                        if name == "e-mail" and ALLOW_EMAIL.search(v):
                            continue
                        if name == "телефон" and re.fullmatch(r"[\d\s.\-]*", v) and len(re.sub(r"\D", "", v)) < 10:
                            continue
                        print("%s:%d  %s  «%s»" % (rel, i, name, v[:6] + "…" + v[-3:] if len(v) > 14 else v))
                        found += 1
                low = line.lower()
                for w in deny:
                    if w in low:
                        print("%s:%d  запрещённое слово «%s»" % (rel, i, w))
                        found += 1
    print("Найдено: %d" % found)
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
