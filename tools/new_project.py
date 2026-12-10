#!/usr/bin/env python3
"""Создаёт папку проекта ролика из шаблона сцены: python3 new_project.py <slug> [--dir reels]
Копирует templates/scene (HyperFrames-каркас + движок), кладёт пустые assets/{voice,sfx,bgm}, renders/, snaps/.
GSAP (анимационная библиотека) скачивается один раз через npm в кэш плагина, в плагин не вшита."""
import argparse, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "templates", "scene")
GSAP_VER = "3.12.5"


def ensure_gsap(dst):
    cache = os.path.join(os.path.expanduser("~"), ".cache", "din-reel", "gsap-%s.min.js" % GSAP_VER)
    if not os.path.isfile(cache):
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        tmp = os.path.join(os.path.dirname(cache), "_npm")
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp)
        print("скачиваю GSAP %s через npm (один раз)…" % GSAP_VER)
        p = subprocess.run(["npm", "pack", "gsap@%s" % GSAP_VER, "--silent"], cwd=tmp, capture_output=True, text=True)
        if p.returncode != 0:
            sys.exit("ERROR: npm pack gsap не удался: %s\nУстанови Node.js 18+ и проверь интернет." % p.stderr[-300:])
        tgz = [f for f in os.listdir(tmp) if f.endswith(".tgz")][0]
        subprocess.run(["tar", "-xzf", tgz, "package/dist/gsap.min.js"], cwd=tmp, check=True)
        shutil.copy(os.path.join(tmp, "package", "dist", "gsap.min.js"), cache)
        shutil.rmtree(tmp, ignore_errors=True)
    shutil.copy(cache, os.path.join(dst, "assets", "js", "gsap.min.js"))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("slug", help="короткое имя латиницей, напр. mug-cooling")
    ap.add_argument("--dir", default="reels", help="куда класть проекты (по умолчанию ./reels)")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,40}", a.slug):
        sys.exit("ERROR: slug — латиница, цифры и дефис, например mug-cooling")
    dst = os.path.abspath(os.path.join(a.dir, a.slug))
    if os.path.exists(dst):
        sys.exit("ERROR: проект уже существует: %s" % dst)
    shutil.copytree(TEMPLATE, dst)
    for d in ("assets/voice", "assets/sfx", "assets/bgm", "renders", "snaps"):
        os.makedirs(os.path.join(dst, d), exist_ok=True)
    ensure_gsap(dst)
    for f in ("package.json", "meta.json"):
        p = os.path.join(dst, f)
        s = open(p, encoding="utf-8").read().replace("__SLUG__", a.slug)
        open(p, "w", encoding="utf-8").write(s)
    print("OK: %s\nДальше: напиши brief.md и script.json (агент din-reel-writer), затем lint_script.py" % dst)


if __name__ == "__main__":
    main()
