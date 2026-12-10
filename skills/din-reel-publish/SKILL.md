---
name: din-reel-publish
description: Финал и публикация ролика din-reel — настоящие звуки из своей библиотеки (Epidemic Sound через MCP Higgsfield, бесплатные паки или свои записи), баланс под голос, рендер high, версия для Instagram, обложка, подпись, закреплённый комментарий, кодовое слово; публикация через Instagram Graph API ТОЛЬКО после явного «да». Использовать после принятого черновика: «сделай финал», «опубликуй рилс», «подготовь к публикации».
---

# din-reel-publish

**PLUGIN** = `${CLAUDE_SKILL_DIR}/../..`. Работай в папке `reels/<slug>/`. Предполагается принятый черновик (`din-reel`, этап 7).

## A. Звуки (необязательно, но заметно «дороже»)
Подробно — `references/sfx-and-music.md`. Коротко:
1. Выпиши кью из `timeline.json` (сцена:номер, тип whoosh/hit/pop/tick/riser/swell, момент).
2. На каждый кью найди настоящий звук: поиск в каталоге (Epidemic Sound через MCP Higgsfield: `search_sound_effects` → `preview_sound_effect` → `download_sound_effect`), либо свой пак/бесплатный.
3. **Лицензия: одно скачивание = один трек в одном ролике, файлы между роликами не переносить, в публичный репозиторий не класть.**
4. Положи файлы в `assets/sfx/es/` и опиши `assets/sfx/cues.json` (формат — в шапке `tools/sfx_library.py`).
5. Баланс: `python3 PLUGIN/tools/sfx_library.py timeline.json --cues assets/sfx/cues.json --out assets/sfx/sfx_lib.wav --root .` затем `python3 PLUGIN/tools/sfx_balance.py timeline.json --voice assets/voice/voice.mp3 --sfx assets/sfx/sfx_lib.wav` — выводит, на сколько dB поправить каждый кью. Удары −2…−4 dB под голосом, мягкие −6…−10 dB. Правь `gain_db`/`rms_db` в `cues.json`, повтори.

## B. Финальная сборка
```bash
python3 PLUGIN/tools/build.py . --quality high --name final [--final-voice] [--bgm <трек из твоей библиотеки>]
```
`--final-voice` — только если голос ещё не платный. В конце `render.py` делает `final.mp4`, версию для Instagram `final-ig.mp4` (H.264 high, 30 fps), phone-версию и QA. Требуется: `qa.py` ERROR=0, LUFS ≈ −14, TP ≤ −2. Контакт-лист — снова глазами.

## C. Упаковка
- **Обложка:** `python3 PLUGIN/tools/cover.py renders/final.mp4 --t <секунда> --out cover.jpg [--paint x,y,w,h,#цвет]` — кадр, где уже виден главный объект и надпись; закрась лишнее; смещение для API печатается в мс.
- **Подпись (`INSTAGRAM.md`, раздел `## Подпись`):** 1–2 строки сути + кодовое слово и что за него получат + ≤ 5 хештегов; ≤ 2200 символов; без штампов ИИ-текста.
- **Закреплённый комментарий** и **заготовка ответа в директ** на кодовое слово (с лид-магнитом).
- Покажи владельцу: ролик (`final-ig.mp4`), обложку, подпись, комментарий.

## D. Публикация — только после «да»
Спроси одним вопросом: «Публикуем этот ролик с этой подписью и обложкой?» — и **жди «да»**. До «да» — только сухой прогон:
```bash
python3 PLUGIN/tools/ig_publish.py --check
python3 PLUGIN/tools/ig_publish.py --video renders/final-ig.mp4 --caption-file INSTAGRAM.md --thumb-offset-ms <мс>
```
После «да» — тот же вызов с `--yes` (опции `--trial manual|auto` — пробный показ не подписчикам; `--no-feed`). Справка по токену и ограничениям — `references/instagram-api.md`. Вывод `@result {…}` с `permalink`/`id` покажи владельцу.

## E. После публикации
`python3 PLUGIN/tools/ig_insights.py --link <shortcode> --slug <slug> --hook-type "<тип>" --duration <с> --code-word <СЛОВО>`; через 24–72 ч — навык `din-reel-insights`.
