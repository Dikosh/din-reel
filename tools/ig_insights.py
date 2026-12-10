#!/usr/bin/env python3
"""Статистика рилсов из Instagram API → локальная база .reels/stats.sqlite → отчёт и накопительный insights.md.

Что собирает по каждому рилсу: просмотры, охват, лайки, комментарии, сохранения, пересылки, репосты, среднее время
просмотра, skip rate (доля пролистнувших в первые 3 с — если API отдаёт для аккаунта). Снимок хранится с возрастом ролика,
поэтому «через 48 ч» сравнивается честно между роликами. Расчёт «индекс спроса» — по твоим весам.

  ig_insights.py --sync                         собрать свежие цифры по всем рилсам (запускай раз в день или перед новым сценарием)
  ig_insights.py --link SHORTCODE --slug mug-cooling --hook-type "цифра первой" --duration 47 [--code-word РАЗБОР]
                                                привязать рилс к проекту/типу хука (ig_publish.py печатает permalink)
  ig_insights.py --dm SHORTCODE 12              вписать число личных сообщений с кодовым словом (API их не отдаёт)
  ig_insights.py --report [--age 48] [--md .reels/insights.md]   таблица + выводы по типам хуков

Ключи: IG_ACCESS_TOKEN, IG_USER_ID (+ IG_API_HOST, IG_API_VERSION) — окружение или .reels/.env."""
import argparse, json, os, sqlite3, statistics, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from common import read_env, die

METRICS = ["views", "reach", "likes", "comments", "saved", "shares", "reposts", "total_interactions",
           "ig_reels_avg_watch_time", "ig_reels_video_view_total_time", "reels_skip_rate"]
DB = os.path.join(".reels", "stats.sqlite")


def db():
    os.makedirs(".reels", exist_ok=True)
    c = sqlite3.connect(DB)
    c.executescript("""CREATE TABLE IF NOT EXISTS reels(shortcode TEXT PRIMARY KEY, media_id TEXT, permalink TEXT, published_at TEXT,
        caption TEXT, slug TEXT, hook_type TEXT, duration REAL, code_word TEXT, dm INTEGER DEFAULT 0, code_comments INTEGER DEFAULT 0);
      CREATE TABLE IF NOT EXISTS snaps(media_id TEXT, taken_at TEXT, age_h REAL, metrics TEXT);""")
    return c


def get(host, ver, token, path, params=None):
    q = dict(params or {})
    q["access_token"] = token
    url = "https://%s/%s/%s?%s" % (host, ver, path, urllib.parse.urlencode(q))
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            er = json.loads(e.read().decode()).get("error", {})
            raise RuntimeError("%s: %s (code %s)" % (path, er.get("message"), er.get("code")))
        except json.JSONDecodeError:
            raise RuntimeError("%s: HTTP %d" % (path, e.code))


def insights(host, ver, token, mid):
    def parse(j):
        return {d["name"]: (d.get("values") or [{}])[0].get("value", (d.get("total_value") or {}).get("value")) for d in j.get("data", [])}
    try:
        return parse(get(host, ver, token, "%s/insights" % mid, {"metric": ",".join(METRICS)}))
    except RuntimeError:
        out = {}
        for m in METRICS:                         # какая-то метрика недоступна аккаунту — берём остальные по одной
            try:
                out.update(parse(get(host, ver, token, "%s/insights" % mid, {"metric": m})))
            except RuntimeError:
                pass
        return out


def sync(a, c, host, ver, token, uid):
    media, after = [], None
    while len(media) < a.limit:
        p = {"fields": "id,caption,media_product_type,permalink,timestamp,shortcode", "limit": 50}
        if after:
            p["after"] = after
        j = get(host, ver, token, "%s/media" % uid, p)
        media += j.get("data", [])
        after = (j.get("paging") or {}).get("cursors", {}).get("after")
        if not (j.get("paging") or {}).get("next"):
            break
    now = datetime.now(timezone.utc)
    n = 0
    for m in media:
        if m.get("media_product_type") != "REELS":
            continue
        sc = m.get("shortcode") or m["permalink"].rstrip("/").split("/")[-1]
        c.execute("INSERT INTO reels(shortcode,media_id,permalink,published_at,caption) VALUES(?,?,?,?,?) "
                  "ON CONFLICT(shortcode) DO UPDATE SET media_id=excluded.media_id, permalink=excluded.permalink, "
                  "published_at=excluded.published_at, caption=excluded.caption",
                  (sc, m["id"], m["permalink"], m["timestamp"], (m.get("caption") or "")[:300]))
        pub = datetime.strptime(m["timestamp"].replace("+0000", "+00:00"), "%Y-%m-%dT%H:%M:%S%z")
        age = (now - pub).total_seconds() / 3600
        met = insights(host, ver, token, m["id"])
        if met:
            c.execute("INSERT INTO snaps VALUES(?,?,?,?)", (m["id"], now.isoformat(), age, json.dumps(met)))
            n += 1
        word = c.execute("SELECT code_word FROM reels WHERE shortcode=?", (sc,)).fetchone()[0]
        if word:                                   # сколько комментариев содержат кодовое слово (нужны права на комментарии)
            try:
                cm = get(host, ver, token, "%s/comments" % m["id"], {"fields": "text", "limit": 100}).get("data", [])
                c.execute("UPDATE reels SET code_comments=? WHERE shortcode=?",
                          (sum(1 for x in cm if word.lower() in (x.get("text") or "").lower()), sc))
            except RuntimeError:
                pass
    c.commit()
    print("OK: рилсов с метриками: %d (снимки добавлены в %s)" % (n, DB))


def row_metrics(c, mid, age):
    """Последний снимок не позже age часов от публикации (или самый свежий, если таких нет)."""
    rows = c.execute("SELECT age_h, metrics FROM snaps WHERE media_id=? ORDER BY age_h", (mid,)).fetchall()
    if not rows:
        return None, None
    ok = [r for r in rows if r[0] <= age + 6]
    r = (ok[-1] if ok else rows[0])
    return r[0], json.loads(r[1])


def ratio(a, b):
    return (a / b) if isinstance(a, (int, float)) and isinstance(b, (int, float)) and b else None


def report(a, c):
    w = dict(kv.split("=") for kv in a.weights.split(","))
    wc, wd, ws, wv = (float(w.get(k, 0)) for k in ("code", "dm", "shares", "saves"))
    rows = []
    for sc, mid, link, slug, hook, dur, word, dm, cc in c.execute(
            "SELECT shortcode,media_id,permalink,slug,hook_type,duration,code_word,dm,code_comments FROM reels ORDER BY published_at"):
        age, m = row_metrics(c, mid, a.age)
        if not m or age is None or age < a.age * 0.5:
            continue
        views = m.get("views")
        avg = m.get("ig_reels_avg_watch_time")
        wsec = avg / 1000 if isinstance(avg, (int, float)) else None
        demand = None
        if views:
            demand = ((cc or 0) * wc + (dm or 0) * wd + (m.get("shares") or 0) * ws + (m.get("saved") or 0) * wv) / views * 1000
        rows.append(dict(sc=sc, slug=slug or sc, hook=hook or "—", age=age, views=views, reach=m.get("reach"), skip=m.get("reels_skip_rate"),
                         wsec=wsec, wshare=ratio(wsec, dur), sh=ratio(m.get("shares"), m.get("reach")), sv=ratio(m.get("saved"), m.get("reach")),
                         demand=demand, cc=cc, dm=dm))
    if not rows:
        print("Нет рилсов с возрастом ≥ %.0f ч. Сначала --sync (и подожди, пока ролики «подрастут»)." % (a.age * 0.5))
        return
    f = lambda v, p=1: "—" if v is None else ("%.*f" % (p, v))
    pc = lambda v: "—" if v is None else "%.1f%%" % (v * 100 if v <= 1 else v)
    lines = ["| ролик | хук | возраст, ч | просмотры | охват | skip 3 с | смотрят, с | досмотр | пересылки/охват | сохр./охват | индекс спроса |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: -(r["views"] or 0)):
        lines.append("| %s | %s | %.0f | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["slug"], r["hook"], r["age"], r["views"], r["reach"], f(r["skip"]), f(r["wsec"]), pc(r["wshare"]), pc(r["sh"]), pc(r["sv"]), f(r["demand"])))
    by = {}
    for r in rows:
        by.setdefault(r["hook"], []).append(r)
    lines += ["", "**По типам хуков (медианы):**", "", "| тип хука | роликов | просмотры | skip 3 с | пересылки/охват |", "|---|---|---|---|---|"]
    med = lambda xs: statistics.median([x for x in xs if x is not None]) if any(x is not None for x in xs) else None
    for h, rs in sorted(by.items(), key=lambda kv: -(med([r["views"] for r in kv[1]]) or 0)):
        lines.append("| %s | %d | %s | %s | %s |" % (h, len(rs), f(med([r["views"] for r in rs]), 0), f(med([r["skip"] for r in rs])), pc(med([r["sh"] for r in rs]))))
    txt = "\n".join(lines)
    print(txt)
    if a.md:
        os.makedirs(os.path.dirname(a.md) or ".", exist_ok=True)
        with open(a.md, "a", encoding="utf-8") as fh:
            fh.write("\n## Срез на возрасте ≥ %.0f ч (%s)\n\n%s\n" % (a.age, time.strftime("%Y-%m-%d"), txt))
        print("\nдописано в %s" % a.md)
    print("\nКак читать: skip 3 с — доля, ушедшая за 3 секунды (меньше = лучше хук); досмотр — какую часть ролика смотрят в среднем; "
          "пересылки и сохранения на охват — сигнал ценности; индекс спроса = (кодовые слова×%g + личные×%g + пересылки×%g + сохранения×%g) на 1000 просмотров." % (wc, wd, ws, wv))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--sync", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--age", type=float, default=48.0, help="возраст среза, часов")
    ap.add_argument("--limit", type=int, default=100)
    ap.add_argument("--md")
    ap.add_argument("--weights", default="code=5,dm=10,shares=3,saves=2")
    ap.add_argument("--link")
    ap.add_argument("--slug")
    ap.add_argument("--hook-type")
    ap.add_argument("--duration", type=float)
    ap.add_argument("--code-word")
    ap.add_argument("--dm", nargs=2, metavar=("SHORTCODE", "N"))
    ap.add_argument("--env")
    a = ap.parse_args()
    c = db()
    if a.link:
        c.execute("INSERT OR IGNORE INTO reels(shortcode) VALUES(?)", (a.link,))
        for col, v in (("slug", a.slug), ("hook_type", a.hook_type), ("duration", a.duration), ("code_word", a.code_word)):
            if v is not None:
                c.execute("UPDATE reels SET %s=? WHERE shortcode=?" % col, (v, a.link))
        c.commit()
        print("OK: привязано %s" % a.link)
    if a.dm:
        c.execute("INSERT OR IGNORE INTO reels(shortcode) VALUES(?)", (a.dm[0],))
        c.execute("UPDATE reels SET dm=? WHERE shortcode=?", (int(a.dm[1]), a.dm[0]))
        c.commit()
        print("OK: личные сообщения %s = %s" % a.dm)
    if a.sync:
        envf = [a.env] if a.env else []
        token = read_env("IG_ACCESS_TOKEN", envf, required=True, hint="(см. skills/din-reel-publish/references/instagram-api.md)")
        uid = read_env("IG_USER_ID", envf, required=True)
        host = read_env("IG_API_HOST", envf) or "graph.facebook.com"
        ver = read_env("IG_API_VERSION", envf) or "v21.0"
        try:
            sync(a, c, host, ver, token, uid)
        except RuntimeError as e:
            die(str(e))
    if a.report:
        report(a, c)
    if not any((a.sync, a.report, a.link, a.dm)):
        ap.print_help()


if __name__ == "__main__":
    main()
