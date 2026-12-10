# Пример: demo-mug

Вымышленный бренд **Demo Mug** и тема «Куда уходит тепло из кружки». Показывает, как выглядит готовый проект ролика и что получаешь на выходе.

| файл | что это |
|---|---|
| `brief.md` | бриф |
| `script.json` | главный файл — сценарий (по нему строится всё) |
| `SCRIPT.md` | то же для чтения человеком + источники фактов |
| `hooks.md` | 6 вариантов хука с оценками |
| `scorecard.json` | карта оценок (ворота ≥ 7) |
| `INSTAGRAM.md` | подпись, комментарий, ответ в директ |
| `REVIEW.md` | отчёт о черновой сборке с реальными командами |

## Попробовать (без ключей, ≈ 1 минута)
Из корня плагина:
```bash
mkdir -p ~/reels-test/reels && cp -R examples/demo-mug ~/reels-test/reels/demo-mug && cd ~/reels-test
python3 <путь к плагину>/tools/build.py reels/demo-mug --init --draft-voice
```
Результат: `reels/demo-mug/renders/draft1.mp4` (черновик с голосом `say`) и `renders/qa-draft1/contact.jpg`.

Свой голос ElevenLabs: впиши свой `voice_id` в `script.json → voice`, положи `ELEVENLABS_API_KEY` в `.reels/.env` и запусти с `--final-voice`.
