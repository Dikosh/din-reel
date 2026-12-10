#!/usr/bin/env python3
"""Линтер script.json: структура, якоря, темп, hook/cta, источники фактов, штампы ИИ-текста, правила скелета досмотра.
Код выхода 1 при ERROR; WARN — на усмотрение оркестратора."""
import argparse, re, sys
from common import load_json, find_anchor, tokens, scene_text, wps_of

STAGES = ["hook", "retain", "block1", "rehook", "block2", "payoff", "cta"]

# Штампы «ИИ-текста» и слабые открытия: по языкам. Свои запреты — script.json → brand.banned (список подстрок).
AI_TELLS = {
    "ru": [r"\bне\s+[^,.]{1,40},\s*а\s", r"давайте\s+разберёмся", r"давайте\s+разберемся", r"и\s+вот\s+почему",
           r"никто\s+об\s+этом\s+не\s+говорит", r"вы\s+не\s+поверите", r"всем\s+привет", r"сегодня\s+расскажу",
           r"сегодня\s+мы\s+расскажем", r"знаете\s+ли\s+вы", r"в\s+современном\s+мире"],
    "en": [r"\bit'?s\s+not\s+[^,.]{1,40},\s*it'?s\b", r"let'?s\s+dive\s+in", r"you\s+won'?t\s+believe", r"nobody\s+talks\s+about",
           r"hey\s+guys", r"in\s+today'?s\s+video", r"did\s+you\s+know", r"in\s+today'?s\s+world"],
}
WEAK_OPENERS = {"ru": [r"^зачем\b", r"^почему\b.*\?$", r"^на\s+дворе\b"], "en": [r"^why\b.*\?$", r"^welcome\b"]}


def main():
    ap = argparse.ArgumentParser(description="Проверка сценария script.json (WARN/ERROR). Код 1 при ERROR.")
    ap.add_argument("script", help="путь к script.json")
    ap.add_argument("--max-sec", type=float, default=60.0, help="WARN, если оценка длины больше (по умолчанию 60)")
    a = ap.parse_args()
    s = load_json(a.script)
    lang = str(s.get("lang", "ru"))[:2]
    WPS = wps_of(s)
    scenes = s.get("scenes") or []
    brand = s.get("brand") or {}
    out = []
    err = lambda m: out.append(("ERROR", m))
    warn = lambda m: out.append(("WARN", m))
    if not scenes:
        err("нет сцен")
    for k in ("id", "title", "lang", "fps", "width", "height"):
        if k not in s:
            err("в script.json нет поля '%s'" % k)
    if (s.get("width"), s.get("height")) != (1080, 1920):
        warn("размер %sx%s, для Reels/TikTok/Shorts нужен 1080x1920" % (s.get("width"), s.get("height")))
    if not (s.get("voice") or {}).get("voice_id"):
        warn("нет voice.voice_id — финальный голос ElevenLabs без него не озвучится (черновой --draft работает)")
    total, pause_total, n_sfx = 0, 0.0, 0
    all_text = []
    code_word = str((brand.get("cta_word") or (s.get("cta") or {}).get("code_word") or "")).strip()
    seen_ids = set()
    last_stage_i = -1
    for i, sc in enumerate(scenes):
        sid = sc.get("id", "#%d" % i)
        if sid in seen_ids:
            err("%s: повторяющийся id сцены" % sid)
        seen_ids.add(sid)
        text = ((sc.get("voice") or {}).get("text") or "").strip()
        words = tokens(scene_text(sc) or text)
        n = len(words)
        total += n
        pause_total += float((sc.get("voice") or {}).get("pause_after") or 0)
        all_text.append((sid, text))
        if not text:
            err("%s: пустой voice.text" % sid)
        if not str((sc.get("visual") or {}).get("change", "")).strip():
            err("%s: пустой visual.change (что меняется в кадре)" % sid)
        st = sc.get("stage")
        if st not in STAGES:
            err("%s: stage '%s' не из %s" % (sid, st, "|".join(STAGES)))
        else:
            si = STAGES.index(st)
            if si < last_stage_i and st not in ("rehook", "block1", "block2"):
                warn("%s: stage '%s' идёт раньше предыдущего по скелету" % (sid, st))
            last_stage_i = max(last_stage_i, si)
        for kind in ("on_screen", "beats", "sfx"):
            for it in sc.get(kind) or []:
                aw = it.get("anchor_word")
                if not aw:
                    err("%s: %s без anchor_word" % (sid, kind))
                elif find_anchor(tokens(scene_text(sc)), aw) is None:
                    err("%s: anchor_word '%s' (%s) не найден в тексте озвучки (tts_text, если есть, иначе text) — таймлайн ищет слова там" % (sid, aw, kind))
        n_sfx += len(sc.get("sfx") or [])
        d = n / WPS
        if d > 4.5:
            warn("%s: ~%.1f с по оценке (%d слов) — смени план внутри сцены" % (sid, d, n))
        facts = sc.get("facts") or []
        for f in facts:
            if not str(f.get("source_ref", "")).strip():
                err("%s: факт без source_ref: %s" % (sid, str(f.get("claim", ""))[:50]))
        if re.search(r"\d", text) and not facts and st not in ("cta", "hook"):
            warn("%s: в тексте есть число, а facts пуст — число без источника не идёт в ролик" % sid)
        for pat in AI_TELLS.get(lang, []):
            if re.search(pat, text, re.I):
                warn("%s: штамп ИИ-текста по шаблону /%s/: «%s»" % (sid, pat, text[:60]))
        for b in brand.get("banned") or []:
            if str(b).lower() in text.lower() or any(str(b).lower() in str(o.get("text", "")).lower() for o in sc.get("on_screen") or []):
                err("%s: запрещённое слово/оборот из brand.banned: «%s»" % (sid, b))
        if code_word and st != "cta" and code_word.lower() in text.lower():
            warn("%s: кодовое слово «%s» звучит не в конце — CTA только в финальной сцене" % (sid, code_word))
    if scenes:
        first, last = scenes[0], scenes[-1]
        if first.get("stage") != "hook":
            err("первая сцена должна быть stage=hook")
        htext = ((first.get("voice") or {}).get("text") or "")
        hw = len(tokens(htext))
        if hw > 12:
            err("текст хука %d слов (>12): первая фраза должна влезать в ~1,5–2 с" % hw)
        for pat in WEAK_OPENERS.get(lang, []):
            if re.search(pat, htext.strip(), re.I):
                warn("хук начинается слабо (/%s/): описание обстановки и вопрос-экзамен листают" % pat)
        if not first.get("on_screen"):
            warn("у хука нет on_screen: без звука кадр 0 должен нести мысль надписью 3–7 слов")
        if last.get("stage") != "cta":
            err("последняя сцена должна быть stage=cta")
        if not any(sc.get("stage") == "rehook" for sc in scenes) and total / WPS > 30:
            warn("в ролике длиннее 30 с нет stage=rehook (повторный хук после первого блока)")
        if not (s.get("hook_type") or (s.get("meta") or {}).get("hook_type")):
            warn("не указан hook_type (тип хука) — по нему считается статистика, какие хуки работают")
        if not code_word:
            warn("нет кодового слова (brand.cta_word) — CTA без слова нельзя измерить")
    est = (total / WPS) + pause_total
    if n_sfx and not 6 <= n_sfx <= 10:
        warn("SFX-кью %d, ориентир 6–10 на ролик" % n_sfx)
    if est > 75:
        err("ожидаемая длина %.1f с > 75" % est)
    elif est > a.max_sec:
        warn("ожидаемая длина %.1f с > %.0f" % (est, a.max_sec))
    for lvl, m in out:
        print("%s: %s" % (lvl, m))
    ne = sum(1 for l, _ in out if l == "ERROR")
    nw = len(out) - ne
    print("Итого: %d сцен, %d слов, ~%.1f с, ERROR=%d, WARN=%d" % (len(scenes), total, est, ne, nw))
    sys.exit(1 if ne else 0)


if __name__ == "__main__":
    main()
