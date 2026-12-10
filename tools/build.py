#!/usr/bin/env python3
"""Механическая сборка ролика одной командой: линт → голос → паузы → таймлайн → сцена ← таймлайн → звук → микс → рендер → QA.

  build.py <проект> --init --draft-voice               первая сборка с нуля: бесплатный голос, черновой рендер
  build.py <проект> --final-voice                       финальный голос ElevenLabs (после утверждения текста!)
  build.py <проект> --bgm путь/к/музыке.mp3             подложка из твоей библиотеки (режется под голос)
  build.py <проект> --quality high --name final         чистовая (после «да» владельца)

--init дописывает в папку проекта недостающие файлы каркаса сцены (index.html, assets/js/*, шрифты), ничего не перезаписывая.
Сам сценарий (script.json) и сцены, нарисованные вручную (custom.js), не трогает. Все шаги печатают команды и итоги."""
import argparse, json, os, shutil, subprocess, sys
from common import die, load_json, probe_duration
import new_project

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable


def sh(cmd, cwd=None, soft=False):
    show = [os.path.join("tools", os.path.basename(x)) if x.startswith(HERE) else (os.path.relpath(x) if os.path.isabs(x) and os.path.exists(x) else x) for x in cmd[1:]]
    print("\n$ " + " ".join(show), flush=True)
    p = subprocess.run(cmd, cwd=cwd)
    if p.returncode != 0 and not soft:
        die("шаг упал (код %d)" % p.returncode)
    return p.returncode


def init(proj):
    for root, dirs, files in os.walk(new_project.TEMPLATE):
        rel = os.path.relpath(root, new_project.TEMPLATE)
        for d in dirs:
            os.makedirs(os.path.join(proj, rel, d), exist_ok=True)
        for f in files:
            dst = os.path.join(proj, rel, f)
            if not os.path.exists(dst):
                shutil.copy(os.path.join(root, f), dst)
    for d in ("assets/voice", "assets/sfx", "assets/bgm", "renders", "snaps"):
        os.makedirs(os.path.join(proj, d), exist_ok=True)
    slug = os.path.basename(proj.rstrip("/"))
    for f in ("package.json", "meta.json"):
        p = os.path.join(proj, f)
        s = open(p, encoding="utf-8").read().replace("__SLUG__", slug)
        open(p, "w", encoding="utf-8").write(s)
    if not os.path.exists(os.path.join(proj, "assets", "js", "gsap.min.js")):
        new_project.ensure_gsap(proj)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("project")
    ap.add_argument("--init", action="store_true")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--draft-voice", action="store_true", help="бесплатный голос (macOS say / espeak-ng)")
    g.add_argument("--final-voice", action="store_true", help="ElevenLabs (платно, один раз на утверждённый текст)")
    ap.add_argument("--bgm", help="трек из твоей музыкальной библиотеки")
    ap.add_argument("--bgm-db", type=float, default=-20)
    ap.add_argument("--quality", default="draft", choices=["draft", "standard", "high"])
    ap.add_argument("--name")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--env")
    a = ap.parse_args()
    proj = os.path.abspath(a.project)
    if not os.path.isfile(os.path.join(proj, "script.json")):
        die("в %s нет script.json" % proj)
    if a.init or not os.path.isfile(os.path.join(proj, "index.html")):
        init(proj)
    if not (a.draft_voice or a.final_voice):
        a.draft_voice = True
    sj = os.path.join(proj, "script.json")
    sh([PY, os.path.join(HERE, "lint_script.py"), sj])
    tts = [PY, os.path.join(HERE, "tts.py"), sj, "--out", os.path.join(proj, "assets", "voice")]
    tts += ["--draft"] if a.draft_voice else (["--env", a.env] if a.env else [])
    sh(tts)
    script = load_json(sj)
    if any(float((s.get("voice") or {}).get("pause_after") or 0) >= 0.3 for s in script["scenes"]):
        sh([PY, os.path.join(HERE, "pauses.py"), proj])
    tlp = os.path.join(proj, "timeline.json")
    sh([PY, os.path.join(HERE, "timeline.py"), sj, os.path.join(proj, "assets", "voice", "words.json"), "--out", tlp])
    sh([PY, os.path.join(HERE, "sync_tl.py"), proj])
    tl = load_json(tlp)
    sfx_dir = os.path.join(proj, "assets", "sfx")
    sh([PY, os.path.join(HERE, "sfx.py"), tlp, "--out", os.path.join(sfx_dir, "sfx.wav")])
    sfx = os.path.join(sfx_dir, "sfx.wav")
    cues = os.path.join(sfx_dir, "cues.json")
    if os.path.isfile(cues):
        sh([PY, os.path.join(HERE, "sfx_library.py"), tlp, "--cues", cues, "--out", os.path.join(sfx_dir, "sfx_lib.wav"), "--root", proj])
        sfx = os.path.join(sfx_dir, "sfx_lib.wav")
    mix = [PY, os.path.join(HERE, "mix.py"), "--voice", os.path.join(proj, "assets", "voice", "voice.mp3"), "--sfx", sfx,
           "--duration", "%.3f" % tl["duration"], "--out", os.path.join(proj, "assets", "mix.wav")]
    if a.bgm:
        sh(["sh", os.path.join(HERE, "bgm_pick.sh"), a.bgm, "%.2f" % probe_duration(os.path.join(proj, "assets", "voice", "voice.mp3")), proj])
        mix += ["--bgm", os.path.join(proj, "assets", "bgm", "music.mp3"), "--bgm-db", str(a.bgm_db)]
    sh(mix)
    sh(["sh", os.path.join(HERE, "hf.sh"), "check"], cwd=proj, soft=True)
    if a.no_render:
        print("\nOK: без рендера (--no-render)")
        return
    r = [PY, os.path.join(HERE, "render.py"), proj, "--quality", a.quality]
    if a.name:
        r += ["--name", a.name]
    sh(r)
    print("\nГотово. Смотри renders/ (видео, *-phone.mp4) и renders/qa-*/contact.jpg, bursts.jpg.")


if __name__ == "__main__":
    main()
