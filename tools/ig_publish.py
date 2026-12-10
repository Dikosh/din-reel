#!/usr/bin/env python3
"""Публикация рилса в Instagram через официальный API (Instagram Graph API, content publishing).

Нужно: бизнес- или авторский аккаунт Instagram, приложение Meta с правами instagram_content_publish,
токен и ID аккаунта (см. skills/din-reel-publish/references/instagram-api.md). Переменные окружения или .reels/.env:
  IG_ACCESS_TOKEN, IG_USER_ID, (необязательно) IG_API_HOST=graph.facebook.com, IG_API_VERSION=v21.0

  ig_publish.py --check                                   права токена и дневной лимит публикаций; ничего не публикует
  ig_publish.py --video renders/final-ig.mp4 --caption-file INSTAGRAM.md --thumb-offset-ms 400
                                                          СУХОЙ ПРОГОН: проверит файлы и покажет, что будет опубликовано
  ... добавь --yes                                         реальная публикация (только после явного «да» владельца)

Видео: --video <файл> (загрузка с компьютера, resumable) или --video-url <публичная ссылка> (+ --cover-url для обложки-картинки).
Пробный рилс (Trial Reels, показывается только не-подписчикам): --trial manual|auto.
Последняя строка вывода: @result {json}; тот же JSON пишется в --result (по умолчанию .reels/published/<время>.json)."""
import argparse, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from common import read_env, die


def api(host, ver, token, method, path, params=None):
    params = dict(params or {})
    params["access_token"] = token
    url = "https://%s/%s/%s" % (host, ver, path)
    data = None
    if method == "GET":
        url += "?" + urllib.parse.urlencode(params)
    else:
        data = urllib.parse.urlencode(params).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method), timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        try:
            er = json.loads(body).get("error", {})
            msg = "%s (code %s/%s)" % (er.get("message", body[:200]), er.get("code", "?"), er.get("error_subcode", "-"))
        except json.JSONDecodeError:
            msg = body[:200]
        raise RuntimeError("%s %s: %s" % (method, path, msg))


def caption_from(path):
    txt = open(path, encoding="utf-8").read()
    m = re.search(r"##\s*Подпись\s*\n(.*?)(?=\n##\s|\Z)", txt, re.S) or re.search(r"##\s*Caption\s*\n(.*?)(?=\n##\s|\Z)", txt, re.S)
    return (m.group(1) if m else txt).strip()


def upload_resumable(uri, token, path):
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        body = f.read()
    req = urllib.request.Request(uri, data=body, method="POST", headers={
        "Authorization": "OAuth " + token, "offset": "0", "file_size": str(size), "Content-Type": "application/octet-stream"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError("загрузка файла: HTTP %d %s" % (e.code, e.read().decode("utf-8", "replace")[:200]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--video")
    ap.add_argument("--video-url")
    ap.add_argument("--caption-file")
    ap.add_argument("--thumb-offset-ms", type=int)
    ap.add_argument("--cover-url")
    ap.add_argument("--trial", choices=["manual", "auto"])
    ap.add_argument("--no-feed", action="store_true", help="не показывать в основной ленте профиля (только вкладка Reels)")
    ap.add_argument("--yes", action="store_true", help="реально опубликовать (без флага — сухой прогон)")
    ap.add_argument("--result")
    ap.add_argument("--env")
    a = ap.parse_args()
    envf = [a.env] if a.env else []
    token = read_env("IG_ACCESS_TOKEN", envf, required=True, hint="(инструкция: skills/din-reel-publish/references/instagram-api.md)")
    uid = read_env("IG_USER_ID", envf, required=True)
    host = read_env("IG_API_HOST", envf) or "graph.facebook.com"
    ver = read_env("IG_API_VERSION", envf) or "v21.0"

    def done(obj, code=0):
        path = a.result
        if not path and (a.yes or a.check):
            os.makedirs(os.path.join(".reels", "published"), exist_ok=True)
            path = os.path.join(".reels", "published", time.strftime("%Y%m%d-%H%M%S") + ".json")
        if path:
            json.dump(obj, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("@result " + json.dumps(obj, ensure_ascii=False))
        sys.exit(code)

    try:
        perms = api(host, ver, token, "GET", "me/permissions")
        granted = [p["permission"] for p in perms.get("data", []) if p.get("status") == "granted"]
    except RuntimeError as e:
        granted = None
        print("WARN: права токена не прочитались (%s) — для токена Instagram Login это нормально" % e)
    try:
        lim = api(host, ver, token, "GET", "%s/content_publishing_limit" % uid, {"fields": "config,quota_usage"})
        quota = (lim.get("data") or [{}])[0]
    except RuntimeError as e:
        quota = {"error": str(e)}
    print("права:", ", ".join(granted) if granted is not None else "—")
    print("лимит публикаций (за 24 ч):", json.dumps(quota))
    if granted is not None and "instagram_content_publish" not in granted:
        done({"error": "у токена нет instagram_content_publish", "granted": granted}, 3)
    if a.check:
        done({"ok": True, "granted": granted, "quota": quota})

    if not (a.video or a.video_url):
        die("нужен --video <файл> или --video-url <ссылка>")
    if a.video and not os.path.isfile(a.video):
        die("нет файла: %s" % a.video)
    if not a.caption_file or not os.path.isfile(a.caption_file):
        die("нужен --caption-file (INSTAGRAM.md с разделом «## Подпись» или обычный текст)")
    caption = caption_from(a.caption_file)
    if len(caption) > 2200:
        die("подпись %d символов, лимит 2200" % len(caption))
    tags = re.findall(r"#\w+", caption)
    if len(tags) > 30:
        die("в подписи %d хэштегов, лимит 30" % len(tags))
    plan = {"video": a.video or a.video_url, "caption_chars": len(caption), "hashtags": len(tags),
            "thumb_offset_ms": a.thumb_offset_ms, "cover_url": a.cover_url, "trial": a.trial, "feed": not a.no_feed}
    print("План публикации:", json.dumps(plan, ensure_ascii=False))
    print("Подпись:\n----\n%s\n----" % caption)
    if not a.yes:
        print("СУХОЙ ПРОГОН: ничего не опубликовано. Для публикации — тот же вызов с --yes (только после явного «да» владельца).")
        done({"dry_run": True, **plan})

    p = {"media_type": "REELS", "caption": caption, "share_to_feed": "false" if a.no_feed else "true"}
    if a.thumb_offset_ms is not None:
        p["thumb_offset"] = str(a.thumb_offset_ms)
    if a.cover_url:
        p["cover_url"] = a.cover_url
    if a.trial:
        p["trial_params"] = json.dumps({"graduation_strategy": {"manual": "MANUAL", "auto": "SS_PERFORMANCE"}[a.trial]})
    try:
        if a.video_url:
            p["video_url"] = a.video_url
        else:
            p["upload_type"] = "resumable"
        c = api(host, ver, token, "POST", "%s/media" % uid, p)
        print("контейнер", c.get("id"))
        if not a.video_url:
            uri = c.get("uri") or "https://rupload.facebook.com/ig-api-upload/%s/%s" % (ver, c["id"])
            print("загружаю %s (%.1f МБ)…" % (a.video, os.path.getsize(a.video) / 1e6))
            up = upload_resumable(uri, token, a.video)
            if not up.get("success", True):
                done({"error": "загрузка не подтверждена: %s" % json.dumps(up), "container": c["id"]}, 5)
        status = ""
        for _ in range(120):                       # до 10 минут
            time.sleep(5)
            s = api(host, ver, token, "GET", c["id"], {"fields": "status_code,status"})
            if s.get("status_code") != status:
                print("статус:", s.get("status_code"), s.get("status") or "")
            status = s.get("status_code")
            if status == "FINISHED":
                break
            if status in ("ERROR", "EXPIRED"):
                done({"error": "обработка видео: %s" % (s.get("status") or status), "container": c["id"]}, 5)
        if status != "FINISHED":
            done({"error": "видео не обработалось за 10 минут", "container": c["id"]}, 6)
        pub = api(host, ver, token, "POST", "%s/media_publish" % uid, {"creation_id": c["id"]})
        m = api(host, ver, token, "GET", pub["id"], {"fields": "permalink,shortcode,timestamp"})
        print("опубликовано:", m.get("permalink"))
        done({"ok": True, "id": pub["id"], "permalink": m.get("permalink"), "shortcode": m.get("shortcode"),
              "timestamp": m.get("timestamp"), "trial": a.trial})
    except RuntimeError as e:
        hint = ""
        if "resumable" in str(e).lower() or "upload_type" in str(e).lower():
            hint = " Подсказка: загрузка с компьютера (resumable) доступна не всем приложениям; выложи файл по публичной ссылке и используй --video-url."
        done({"error": str(e) + hint}, 1)


if __name__ == "__main__":
    main()
