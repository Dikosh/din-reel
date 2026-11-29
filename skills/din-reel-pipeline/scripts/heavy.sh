#!/bin/sh
# число реальных node-процессов render/snapshot (оболочки-обёртки не считаем)
# `heavy.sh`       — печатает число
# `heavy.sh wait`  — ждёт, пока число станет меньше 2, затем печатает его
n() { ps -axo comm=,args= | awk '$1 ~ /(^|\/)node$/ && $0 ~ /plugin-cli\.mjs (render|snapshot)/' | wc -l | tr -d ' '; }
if [ "$1" = "wait" ]; then
  while [ "$(n)" -ge 2 ]; do sleep 30; done
fi
n
