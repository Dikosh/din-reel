# Instagram Graph API: публикация и статистика

Нужен профессиональный аккаунт Instagram (Business или Creator), связанный со страницей Facebook, и приложение на https://developers.facebook.com. Условия API меняются — сверяйся с актуальной документацией Meta: *Instagram Platform → Content Publishing*.

## Что понадобится
- **`IG_USER_ID`** — числовой id Instagram-аккаунта (через Graph API: `GET /me/accounts?fields=instagram_business_account`).
- **`IG_ACCESS_TOKEN`** — токен с правами `instagram_basic`, `instagram_content_publish`, `instagram_manage_insights` (+ `pages_show_list`, `pages_read_engagement`). Долгоживущий токен или системный пользователь Business Manager (не истекает).
- Хост и версия по умолчанию: `graph.facebook.com`, `v21.0` (`IG_API_HOST`, `IG_API_VERSION` в `.reels/.env`). Если твой токен выдан для `graph.instagram.com` — поставь хост соответственно.
- Ключи кладёшь в `.reels/.env` сам, в чат не вставляешь.

## Проверка
```bash
python3 PLUGIN/tools/doctor.py --deep
python3 PLUGIN/tools/ig_publish.py --check
```
`--check` читает имя аккаунта по токену, ничего не публикует.

## Как публикует `ig_publish.py`
1. `POST /{ig-user-id}/media` — `media_type=REELS`, `upload_type=resumable`, подпись, `share_to_feed`, `thumb_offset` (мс) или `cover_url`, для пробного показа `trial_params={"graduation_strategy":"MANUAL"|"SS_PERFORMANCE"}`. Ответ — id контейнера и `uri` загрузки.
2. Загрузка файла на `uri` (`Authorization: OAuth <token>`, `offset: 0`, `file_size`).
3. Опрос `status_code` контейнера до `FINISHED`.
4. `POST /{ig-user-id}/media_publish` — пост выходит.
Альтернатива: `--video-url https://…` — публичная ссылка на файл (Meta скачивает сама), `--cover-url` для обложки.
Результат пишется в `.reels/published/<время>.json`.

## Ограничения (на момент написания, проверяй)
- Ролик: MP4/MOV, H.264 + AAC, 9:16, длительность и размер ограничены (ориентир — до 90 с и несколько сотен МБ; точные цифры смотри в документации Meta). Наш `final-ig.mp4` (30–60 с, 1080×1920) укладывается.
- Есть суточный лимит публикаций через API на аккаунт (десятки) — для одного ролика в день не мешает.
- Загрузка «resumable» зависит от типа приложения/входа; если контейнер не создаётся — используй `--video-url`.
- Подпись ≤ 2200 символов, ≤ 30 хештегов (мы советуем ≤ 5).

## Статистика
`ig_insights.py --sync` читает метрики `views, reach, likes, comments, saved, shares, reposts, total_interactions, ig_reels_avg_watch_time, ig_reels_video_view_total_time, reels_skip_rate` (набор зависит от версии API; недоступные пропускает) и складывает в `.reels/stats.sqlite`.

## Безопасность
Токен = ключ от аккаунта. Не печатай его, не клади в репозиторий, отзови и перевыпусти, если засветил. Публикация — только с флагом `--yes` и только после «да» владельца.
