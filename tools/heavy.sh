#!/bin/sh
# Сколько тяжёлых процессов HyperFrames (render/snapshot) работает сейчас.
#   heavy.sh        — печатает число
#   heavy.sh wait   — ждёт, пока число станет меньше 2 (на ноутбуке больше двух рендеров подряд вешают машину)
n() { ps -axo args= | grep -E "hyperframes(@[^ ]*)? (render|snapshot)|plugin-cli\.mjs (render|snapshot)" | grep -v grep | wc -l | tr -d ' '; }
if [ "$1" = "wait" ]; then
  while [ "$(n)" -ge 2 ]; do sleep 30; done
fi
n
