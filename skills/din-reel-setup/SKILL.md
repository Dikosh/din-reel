---
name: din-reel-setup
description: Первая настройка din-reel в проекте — проверка окружения (Python, ffmpeg, Node, HyperFrames, ключи), создание профиля бренда .reels/BRAND.md и папки для ключей. Использовать при первом запуске, при ошибках «не найден ffmpeg/npx/ключ», или когда просят «настрой din-reel», «установи», «что мне нужно для роликов».
---

# din-reel-setup

**PLUGIN** = `${CLAUDE_SKILL_DIR}/../..`.

## 1. Проверить окружение
```bash
python3 PLUGIN/tools/doctor.py
```
Печатает ✓/✗: Python ≥ 3.9, `ffmpeg` с libx264/aac, Node ≥ 18, `npx`, навык HyperFrames, голос для черновика (`say` на macOS или `espeak-ng`), ключи (значения не показывает). Записывает `.reels/plugin_root`.

Чего не хватает — поставь вместе с пользователем:
- macOS: `brew install ffmpeg node`; Linux: пакетный менеджер + `espeak-ng`.
- Навык HyperFrames (нужен для сцены): `npx skills add heygen-com/hyperframes`.

Обязательное для черновика — только Python, ffmpeg, Node. Ключи — необязательные ступени.

## 2. Профиль бренда
Если нет `.reels/BRAND.md`:
1. `mkdir -p .reels && cp PLUGIN/templates/BRAND.template.md .reels/BRAND.md`.
2. Проведи пользователя по разделам шаблона вопросами по одному-два за раз (продукт, аудитория и боли, предметная область для фактчека и источники, тон и запреты, ударение в названии продукта, кодовое слово и лид-магнит, палитра). Пиши в файл, не придумывай за него. Для примера смотри `PLUGIN/examples/demo-mug`.
3. Перенеси палитру, `cta_word`, `cta_line`, `contact`, `banned` в блок `brand` будущих `script.json`.

## 3. Ключи (по ступеням)
Создай `.reels/.env` (он в `.gitignore` плагина; в твоём проекте добавь `.reels/.env` в `.gitignore`!). Шаблон — `PLUGIN/.env.example`. **Значения ключей в чат не вставляй и не печатай**: пусть пользователь вставит их в файл сам.

| ступень | что нужно | где взять | цена |
|---|---|---|---|
| черновик | ничего | — | 0 |
| платный голос | `ELEVENLABS_API_KEY` + `voice_id` в `script.json` | elevenlabs.io → API keys, Voices | тариф ElevenLabs |
| настоящие звуки | подписка/доступ Epidemic Sound через MCP Higgsfield (необязательно) | higgsfield.ai | см. условия сервиса |
| публикация и статистика | `IG_ACCESS_TOKEN`, `IG_USER_ID` | Meta for Developers, приложение + Instagram Graph API | бесплатно |

Каждая ступень включается только когда пользователь готов; без неё конвейер работает на более простом варианте.

## 4. Проверка
`python3 PLUGIN/tools/doctor.py` ещё раз (`--deep` — реальные проверки ключей, только по желанию). Затем пробный прогон на примере:
```bash
mkdir -p reels && cp -R PLUGIN/examples/demo-mug reels/demo-mug
python3 PLUGIN/tools/build.py reels/demo-mug --init --draft-voice
```
Первая сборка скачивает GSAP (один раз, через npm), потом строит сцену и рендерит черновик ≈ 30 с видео за 1–2 минуты. Это показывает, что вся цепочка работает без единого ключа. Результат: `reels/demo-mug/renders/draft1.mp4` и `renders/qa-draft1/contact.jpg`.
