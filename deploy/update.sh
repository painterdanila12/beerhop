#!/bin/sh
# Автооновлення на сервері: таймер bh-update.timer користувача beerhop, раз на 2 хвилини.
# Якщо в GHCR з'явився новий образ — перезапускає сайт. Інакше нічого не робить.
# Відкат на версію: BH_TAG=<sha коміту> у deploy/.env, потім цей скрипт.
set -eu
cd "$(dirname "$0")"
docker compose pull --quiet
docker compose up -d --no-build --remove-orphans   # перестворює лише контейнери, в яких змінився образ
docker image prune -f --filter "label=studio.danilapainter.project=beerhop" >/dev/null
