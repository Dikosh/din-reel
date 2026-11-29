# Бриф сборщику (`din-reel-builder`)

Передай в промпте:
1. Путь к сценарию (финальная версия после сведения) и к `.reels/BRAND.md`.
2. Папку нового проекта `<проекты>/<бренд>-<тема>/` — не перезаписывать старые.
3. Шаблон: `<SKILL_DIR>/templates/datarocks/` (или из профиля). Копировать только нужное: `tools/`, `assets/fonts`, `assets/sfx2`, лого, `hyperframes.json`; создать `meta.json`, `package.json` с именем проекта.
4. Что не показывать и запреты из профиля.
5. Что сдать (ниже).

## Как устроен шаблон datarocks
- `tools/voice.py` — один дубль ElevenLabs на весь текст (`LINES` = колонка «Голос»), выравнивание по символам → `assets/voice/vo.wav`, `words.json`, `lines.json`; `TEMPO` (≤1.10); `REUSE=1` — без запроса. Голос и env берутся из профиля (`VOICE`, `REEL_ENV`). Словарь `OLD` — тексты общего дубля для фраз, переозвученных отдельно; в новом проекте очистить.
- `tools/voice_line.py <i>` — переозвучить одну фразу тем же голосом (`take-v5-l<i>.*`), `voice.py` подхватит замену.
- `tools/music.py` — фон ElevenLabs Music под длину голоса.
- `tools/build.py` — собирает `index.html` из `style4` + `scene.js` (данные таймлайна подставляются в `/*T*/`) и `assets/mix-spec.json` (звуки по словам).
- `tools/mix.py` — микс −14 LUFS.
- `tools/style4/components.js` — глобал `DR`: iso, camera, field, mosaic, tractor, seeder, wire, icon, roleCard, plate, chip, cap, mountains, cta; `style4.css` — токены.
- В `scene.js`/`components.js` пример (агро-проект): контакт, лого, подписи — заменить по профилю.

## Правила сборщику
- Текст голоса = колонка «Голос». Если синтез искажает слово/ударение и без правки текста не исправить — остановиться и вернуть варианты оркестратору.
- STT-сверка по словам (`npx hyperframes transcribe` или whisper). Синтез платный: один дубль за раз.
- Безопасная зона: верх контента не выше y≈220, ничего важного ниже y≈1600, кроме субтитров; субтитры ≥1,1 с на группу, не склеивать через границу предложения, ≤28 символов.
- Кадр 0: объект уже движется, обложка видна. Новое каждые 5–8 с. Переходы — кроссфейд/зум ≥0,5 с, синусная кривая; переход в тёмный финал шторкой ~1,4–1,9 с. Финал заполнен сразу и непрерывно движется.
- Объекты не слипаются (зазор ≥40–60 px), чипы ≥30 px.
- Перед рендером: `df -h`, `sh <SKILL_DIR>/scripts/heavy.sh wait` (читать напечатанное число).
- Рендер только черновой: `npx hyperframes render --skill=hyperframes --quality draft --output renders/draftN.mp4`.

## Что сдать
- `renders/draftN.mp4`, `renders/draftN-phone.mp4` (540×960), `renders/contactN.png` (`ffmpeg -vf "fps=12/<dur>,scale=270:-1,tile=6x2"`), `REVIEW.md`;
- вывод: ffprobe длительность, `python3 <SKILL_DIR>/scripts/motion.py renders/draftN.mp4`, `check` (ошибки), LUFS, STT (сколько слов совпало);
- список слов с двусмысленным ударением и их секунды;
- честные слабые места.
