#!/usr/bin/env python3
"""рилс №26 «Час простоя сеялки»: собирает index.html (компоненты style4 + scene6.js) и assets/mix-spec.json из voice/words.json, lines.json."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: open(os.path.join(ROOT, p), encoding="utf-8").read()
words = json.load(open(os.path.join(ROOT, "assets/voice/words.json"), encoding="utf-8"))
LJ = json.load(open(os.path.join(ROOT, "assets/voice/lines.json"), encoding="utf-8"))
DUR = LJ["total"]; L = [[l["start"], l["end"]] for l in LJ["lines"]]
T = {"L": L, "DUR": DUR, "words": words}
css = R("tools/style4/style4.css").replace("../../assets", "assets") + """
.mark{font-size:30px}
.cap{top:1500px;left:60px;width:960px;transform-origin:50% 50%}
.cap span.p{font-size:54px}
.cap.dk .p{background:#fff;color:#1B2A4A}
.card{will-change:auto}
"""
scene = R("tools/scene.js").replace("/*T*/", json.dumps(T, ensure_ascii=False))
html = f"""<!DOCTYPE html>
<html lang="ru">
  <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=1080, height=1920">
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
{css}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <div id="stage" class="clip frame" data-start="0" data-duration="{DUR}" data-track-index="0" data-layout-allow-overflow data-layout-allow-overlap style="position:absolute;inset:0">
<script>window.__lastT=0;window.__hf=window.__hf||{{}};window.__hf.buildReady=window.__hf.buildReady||{{}};window.__hf.buildReady.scene=new Promise(function(r){{window.__sceneReady=r}});addEventListener("hf-seek",function(e){{window.__lastT=e.detail.time}});</script>
<script>
{R("tools/style4/components.js")}
</script>
<script>
{scene}
</script>
      </div>
      <audio id="mix" class="clip" src="assets/mix.wav" data-start="0" data-duration="{DUR}" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.to({{}}, {{ duration: {DUR} }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
print("index.html", len(html), "длина", DUR)

# ---- SFX ----
import re as _re
clean = lambda s: _re.sub(r"[.,:;«»!?—]", "", s).lower()
def w(text, after=0.0):
    for x in words:
        if clean(x["text"]) == text.lower() and x["start"] >= after - 1e-6: return x["start"]
    raise KeyError(text)
STOP = [1.0, 1.3, 1.6, 2.2, 2.7, 3.2, 3.7, 4.2, 4.7, 5.2]
S = [["pop", 0.12, -11], ["pop", 0.62, -12]]
S += [["tap2", t, -17] for t in STOP]
S += [["stamp", w("парка"), -10]]
S += [["whoosh", L[1][0] + 0.05, -12], ["pop", w("час", L[1][0] - 0.1) - 0.1, -11], ["pop", w("восьми") - 0.1, -12]]
S += [["tap2", w("двенадцать") - 0.5 + i * 0.1, -19] for i in range(12)] + [["pop", w("футбольных") - 0.2, -13]]
S += [["whoosh", L[2][0] - 0.1, -12]] + [["tap", w("десяти", L[2][0]) - 0.1 + k * 0.085, -18] for k in range(11)] + [["pop", w("прогнозу") - 0.2, -12], ["pop", w("казгидромета") - 0.4, -13]]
S += [["whoosh", L[3][0] - 0.3, -12], ["pop", w("впритык"), -12], ["pop", w("тысяч") - 0.3, -12]]
S += [["tap2", w("гектаров", L[3][0]) - 0.2 + k * 0.09, -18] for k in range(10)] + [["stamp", w("сеялок", L[3][0]) + 0.1, -10]]
S += [["swoosh-b", L[4][0] - 0.1, -14]] + [["tap", w("восемьсот") + k * (w("сорок") - w("восемьсот") + 0.6) / 10, -18] for k in range(10)]
S += [["correct", w("сорок") + 0.5, -11], ["pop", w("день", w("почти", L[4][0])) - 0.2, -11], ["stamp", w("день", w("почти", L[4][0])), -9], ["pop", w("почти", L[4][0]) + 0.7, -13]]
S += [["swoosh-c", L[5][0] - 0.1, -14], ["pop", w("день", L[5][0]) + 0.2, -12], ["stamp", w("влезет"), -9], ["pop", w("сутки") - 0.1, -12], ["scratch", w("ремонта") - 0.1, -16], ["stamp", w("сотни") - 0.3, -9], ["pop", w("ремонта") + 0.1, -13]]
S += [["swoosh-a", L[6][0] - 0.1, -14], ["pop", w("семяовоз") - 0.3, -11], ["pop", w("заправщика") - 0.3, -11], ["pop", w("ремонт", L[6][0]) - 0.3, -11], ["whoosh", w("вечерней") - 0.3, -13], ["pop", w("гектары", L[6][0]) - 0.1, -12], ["stamp", w("часы"), -10]]
S += [["whoosh", L[7][0] - 0.1, -12], ["pop", w("показываем") + 0.2, -12], ["sparkle", w("сколько"), -13], ["correct-big", w("каждая") + 0.2, -10]] + [["sparkle", L[7][0] + 1.2 + k * 0.3, -18] for k in range(4)]
S += [["whoosh", L[8][0] - 0.9, -10], ["pop", L[8][0] + 0.3, -11], ["finale", w("инженеру") - 0.35, -9], ["pop", w("инженеру"), -11], ["ding", w("готовит"), -12], ["pop", w("разберём"), -12], ["pop", w("прошлый"), -12], ["pop", w("пиши") - 0.1, -12], ["pop", w("отправь") - 0.1, -12]]
S = [x for x in S if 0 < x[1] < DUR - 0.3]
json.dump({"length": DUR, "music": "assets/bgm/music.mp3", "voice": "assets/voice/vo.wav", "sfx": [[n, round(a, 3), d] for n, a, d in S]}, open(os.path.join(ROOT, "assets/mix-spec.json"), "w"), ensure_ascii=False, indent=0)
print("звуков", len(S))
