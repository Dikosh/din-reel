#!/usr/bin/env python3
"""Озвучка v5 («боли»): ОДИН дубль eleven_v4 на весь текст (Станислав) → слова из alignment → atempo → vo.wav, words.json, lines.json.
Фонетика только в синтезе: Excel→эксель, WhatsApp→вотсап; в субтитрах пишем как в сценарии. REUSE=1 — без запроса."""
import json, os, subprocess, base64, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "assets/voice")
VOICE = "ogi2DyUAKJb7CEdqqvlU"; TEMPO = float(os.environ.get("TEMPO", "1.10")); START, TAIL = 0.1, 1.3
LINES = [
 "Инженер, если каждая из десяти сеялок простаивает час в день, к концу посева это почти целый день сева всего парка.",
 "Час одной сеялки — около восьми гектаров. Почти двенадцать футбольных полей.",
 "На сев у района на севере — около десяти дней в мае, по прогнозу Казгидромета.",
 "Возьмём парк впритык под эти дни: на десять тысяч гектаров — десять сеялок.",
 "За весь сев час в день на каждой — восемьсот сорок гектаров. Почти день всего парка.",
 "Этот день не влезет в график. А сутки ремонта одной сеялки — ещё около сотни гектаров.",
 "Простой — по делу: ждали семяовоз, заправщика, ремонт. А в вечерней сводке — гектары, не часы простоя.",
 "Мы показываем, сколько стояла каждая сеялка, — каждый день.",
 "Отправь инженеру, который готовит технику к посевной. Разберём простой твоих сеялок за прошлый сезон — пиши «простой».",
]
DISPLAY = {"простой": "ПРОСТОЙ"}
def key():
    for l in open(os.environ.get("REEL_ENV", os.path.join(ROOT, "..", ".env")), encoding="utf-8"):
        if l.startswith("ELEVENLABS_API_KEY="): return l.split("=", 1)[1].strip().strip('"')
    raise SystemExit("нет ключа")
text = "\n\n".join(LINES)
raw, alj = os.path.join(OUT, "take-v5.mp3"), os.path.join(OUT, "take-v5.json")
if not os.environ.get("REUSE"):
    body = json.dumps({"text": text, "model_id": "eleven_v4", "language_code": "ru", "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_192", data=body, headers={"xi-api-key": key(), "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=180))
    open(raw, "wb").write(base64.b64decode(r["audio_base64"])); json.dump(r["alignment"], open(alj, "w"), ensure_ascii=False)
al = json.load(open(alj)); src = "".join(al["characters"]); S, E = al["character_start_times_seconds"], al["character_end_times_seconds"]
if src != text: print("внимание: выравнивание отличается от текста")
# замены отдельных фраз: take-v5-l{i}.mp3/.json (один запрос на фразу, тот же голос и настройки)
REPL = {}
for i in range(len(LINES)):
    mp, js = os.path.join(OUT, f"take-v5-l{i}.mp3"), os.path.join(OUT, f"take-v5-l{i}.json")
    if os.path.exists(mp) and os.path.exists(js):
        a2 = json.load(open(js)); REPL[i] = (mp, "".join(a2["characters"]), a2["character_start_times_seconds"], a2["character_end_times_seconds"])
OLD = {0: 'Инженер, если каждая из десяти сеялок стоит час в день, к концу посева это почти целый день сева всего парка.', 6: 'Стоят по делу: ждали семяовоз, заправщика, ремонт. А в вечерней сводке — гектары, не часы простоя.'}  # тексты общего дубля (озвучка фраз 1 и 7 заменена отдельными дублями)
GAP_MIN, GAP_MAX = 0.1, 0.7
segs, words, lines_out, pos, cum = [], [], [], 0, 0.0
bounds = []
for i, line in enumerate(LINES):
    kk = OLD.get(i, line) if i in REPL else line
    a0 = src.index(kk, pos); a1 = a0 + len(kk) - 1; pos = a1 + 1; bounds.append((a0, a1))
for i, line in enumerate(LINES):
    a0, a1 = bounds[i]
    if i in REPL:
        fp, sr, SS, EE = REPL[i]; b0 = sr.index(line); b1 = b0 + len(line) - 1
        while not sr[b1].isalnum(): b1 -= 1
        frm, to = max(0, SS[b0] - 0.05), EE[b1] + 0.1; seg_src = fp; cs, ce, base = SS, EE, b0
    else:
        last = a1
        while not src[last].isalnum(): last -= 1
        nxt = bounds[i + 1][0] if i + 1 < len(LINES) else None
        frm = max(0, S[a0] - 0.05); to = E[last] + 0.1
        if nxt is not None and nxt in range(len(S)): to = min(to, S[nxt] - 0.03)
        seg_src = raw; cs, ce, base = S, E, a0
    segs.append((seg_src, frm, to, cum))
    k = 0; ws = []; ln = line
    for wd in ln.split(" "):
        j = ln.index(wd, k); k = j + len(wd); t = wd.strip(".,:;«»!?—").lower()
        ws.append({"id": f"w{len(words)+len(ws)}", "text": wd.replace(t, DISPLAY[t]) if t in DISPLAY else wd, "start": cum + cs[base + j] - frm, "end": cum + ce[base + j + len(wd) - 1] - frm, "sec": i + 1})
    words += ws
    lines_out.append({"sec": i + 1, "text": line, "start": ws[0]["start"], "end": ws[-1]["end"]})
    gap = GAP_MIN
    if i + 1 < len(LINES):
        a0n = bounds[i + 1][0]; gl = a1
        while not src[gl].isalnum(): gl -= 1
        gap = min(GAP_MAX, max(0.1, S[a0n] - E[gl] - 0.15))
    cum += (to - frm) + gap
rawtotal = cum
f = lambda x: round(x / TEMPO + START, 3)
for x in words: x["start"], x["end"] = f(x["start"]), f(x["end"])
for l in lines_out: l["start"], l["end"] = f(l["start"]), f(l["end"])
total = round(words[-1]["end"] + TAIL, 2)
srcs = sorted({sg[0] for sg in segs}); idx = {p: n for n, p in enumerate(srcs)}
fc = "".join(f"[{idx[sp]}:a]atrim={fr:.3f}:{to:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={to-fr-0.06:.3f}:d=0.06,adelay={round(c*1000)}|{round(c*1000)}[a{n}];" for n, (sp, fr, to, c) in enumerate(segs))
fc += "".join(f"[a{n}]" for n in range(len(segs))) + f"amix=inputs={len(segs)}:normalize=0:duration=longest,atempo={TEMPO},adelay={round(START*1000)}|{round(START*1000)},apad=whole_dur={total},loudnorm=I=-15:TP=-1.5,aresample=48000[o]"
cmd = ["ffmpeg", "-v", "error", "-y"]
for sp in srcs: cmd += ["-i", sp]
subprocess.run(cmd + ["-filter_complex", fc, "-map", "[o]", "-t", str(total), os.path.join(OUT, "vo.wav")], check=True)
json.dump(words, open(os.path.join(OUT, "words.json"), "w"), ensure_ascii=False, indent=0)
json.dump({"total": total, "lines": lines_out}, open(os.path.join(OUT, "lines.json"), "w"), ensure_ascii=False, indent=1)
for l in lines_out: print(f'{l["start"]:6.2f}-{l["end"]:6.2f} {l["text"]}')
print("длина", total, "слов", len(words))
