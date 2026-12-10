#!/bin/sh
# Запуск HyperFrames CLI закреплённой версии: sh hf.sh <команда> [аргументы] (из папки проекта).
# Версия закреплена, потому что сцена-заготовка проверена на ней; поменять: HYPERFRAMES_VERSION=0.10.10
VER="${HYPERFRAMES_VERSION:-0.10.10}"
exec npx --yes "hyperframes@$VER" "$@"
