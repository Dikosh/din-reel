# Формат сценария `script.json`

Единственный источник правды о ролике. Текст голоса, надписи, звуки и биты привязаны к **словам голоса** (`anchor_word`), а не к секундам: секунды потом считает `tools/timeline.py` из реальной озвучки (`words.json`). Поэтому правка текста не ломает сцену.

## Верхний уровень
| поле | зачем |
|---|---|
| `id`, `title`, `lang` (`ru`/`en`…) | идентификатор, заголовок, язык (от него зависит темп слов/с и штампы ИИ-текста в линтере) |
| `fps` 30, `width` 1080, `height` 1920 | кадр |
| `hook_type` | тип хука: `потеря` · `парадокс` · `открытая петля` · `число` · `вопрос-ловушка` · `расследование` (по нему считается статистика) |
| `voice` | `provider` `elevenlabs`, `voice_id` (твой), `model_id`, `stability`, `similarity_boost`, `speed` |
| `brand` | `name`, `contact`, `cta_word`, `cta_line`, `palette{bg,bg2,accent,ink,light,good,bad,mute}`, `banned[]` |
| `scenes[]` | сцены по порядку |

## Сцена
| поле | смысл |
|---|---|
| `id` | `s01`… |
| `stage` | `hook` → `retain` → `block1` → `rehook` → `block2` → `payoff` → `cta` (скелет досмотра, см. `hooks.md`) |
| `narrative_role` | одним словом зачем сцена: `hook`, `bridge`, `proof`, `turn`… |
| `voice.text` | что читает голос |
| `voice.tts_text` | то же, но с ударениями (знак U+0301 после ударной гласной) и подсказками чтения; **якоря ищутся именно в нём**; если поля нет — в `text` |
| `voice.pause_after` | пауза после сцены, с (≥ 0,3 вставляется настоящей тишиной) |
| `on_screen[]` | надписи: `{text, anchor_word, hold_min}` — появляются на слове, держатся минимум `hold_min` с |
| `chips[]` | мелкие плашки-источники/нормы внизу (≤ 1 строка) |
| `visual` | что на экране: `{kind, motif, data, subject, change, camera, carries_from_prev}` |
| `beats[]` | шаги мотива: `{anchor_word, what}` — k-й бит запускает k-й шаг мотива |
| `transition_out` | `{move: cut|whip|morph|dolly, dur}` |
| `sfx[]` | `{type: whoosh|hit|pop|tick|riser|swell, anchor_word, offset, gain_db}` |
| `facts[]` | `{claim, source_ref}` — каждое проверяемое утверждение с источником (без источника линтер ругается) |
| `open_loop` | `opens` / `keeps` / `closes` / `none` |

## Мотивы (`visual.motif` + `visual.data`)
| motif | data |
|---|---|
| `number` | `value` («500+», «12,5 %»), `unit`, `sub`, `fill` 0–1, `color` |
| `bars` | `items[{label,value,color}]`, `max`, `unit`, `highlight` (индекс), `hide_values` |
| `curve` | `points[[x,y]…]`, `ymin`, `ymax`, `draw` (длительность, с), `x_label`, `y_label`, `marks` |
| `compare` | `left{title,lines[]}`, `right{…}`, `left_color`, `right_color`, `vs` |
| `stamp` | `lines[]` (строки «документа»), `text` (штамп), `color` |
| `checklist` | `items[]`, пункты отмечаются на битах |
| `flow` | `nodes[]`, схема по шагам |
| `icon` | `name` (`cup`, `clock`, `coin`, `phone`, `box`, `bolt`, `drop`, `house`, `person`, `check`, `cross`), `glow`, `caption`, `pair` |
| `rings` | `color`, `cy` — пульсирующие кольца (финал) |

Нужного кадра нет в мотивах? Опиши сцену в `visual.subject`/`change` и дорисуй её в `assets/js/custom.js` (`window.CUSTOM['s05'] = …`), см. `motion-style.md`.

## Правила, которые проверяет `lint_script.py`
- первая сцена `hook`, последняя `cta`; все `stage` из списка; у каждой сцены заполнен `visual.change` (что меняется в кадре);
- хук ≤ 12 слов (первую фразу ≤ 1,5 с проверяешь на слух); для ролика > 30 с есть `rehook`;
- каждый `anchor_word` реально есть в тексте сцены;
- кодовое слово встречается **только** в финальной сцене;
- звуков 6–10 на ролик; у каждой цифры в голосе есть запись в `facts` с источником;
- нет штампов ИИ-текста («давайте разберёмся», «и вот почему», «не X, а Y» в шаблонном виде…), нет слов из `brand.banned`;
- оценка длины ≤ 60 с (по темпу слов/с языка).

Запуск: `python3 <плагин>/tools/lint_script.py reels/<slug>/script.json` — код 1 при ERROR. WARN — решает оркестратор.
