# REVIEW — черновая сборка примера (draft1)

Собрано без единого ключа: бесплатный голос macOS `say`, синтезированные звуки. Команды и вывод реальные (macOS, Python 3.x, ffmpeg, Node, `hyperframes@0.10.10`).

```bash
mkdir -p reels && cp -R examples/demo-mug reels/demo-mug
python3 tools/lint_script.py reels/demo-mug/script.json
python3 tools/build.py reels/demo-mug --init --draft-voice
```

## Линт
```
Итого: 9 сцен, 70 слов, ~34.8 с, ERROR=0, WARN=0
```

## Сборка (≈ 45 с на ноутбуке с GPU, первый запуск + скачивание GSAP)
```
Итого: dur=31.77 (timeline 31.74) res=1080,1920 LUFS=-14.3 TP=-3.2 spikes=8 stills=0 ERROR=0 WARN=0
renders/draft1.mp4            31.77 с   12.1 МБ
renders/draft1-phone.mp4      31.77 с    1.6 МБ
```
`spikes=8` — резкие смены кадра на переходах (whip в s01→s02 и т. д.), так задумано. `stills=0` — статичных кусков дольше 1 с нет.

## Проверка глазами (`renders/qa-draft1/contact.jpg`, `bursts.jpg`)
- Все 9 сцен читаются без звука; надписи в безопасной зоне, чипы не перекрывают объекты.
- Хук: кружка с паром и надпись «ГДЕ ДЫРКА?» уже в первые 0,5 с; CTA «КРЫШКА / Demo Mug / demo-mug.example».

## Что осталось владельцу (в примере не делалось)
Платный голос (`--final-voice`, нужен `voice_id`), настоящие звуки (`cues.json`), финал `--quality high`, публикация. Цифры физики упрощены и помечены «иллюстрация».
