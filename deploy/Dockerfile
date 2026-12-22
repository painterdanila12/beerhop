# beerhop.top: збирання сайту (Python, лише стандартна бібліотека) і роздача через nginx без root.
FROM python:3.12-alpine AS build
WORKDIR /app
COPY src ./src
COPY assets ./assets
RUN python3 src/build.py

# nginx-unprivileged: працює від користувача nginx (uid 101) на порту 8080, root йому не потрібен
FROM nginxinc/nginx-unprivileged:1.27-alpine

# Мітка: за нею update.sh чистить лише старі образи цього проєкту, не чіпаючи інші на сервері
LABEL org.opencontainers.image.source="https://github.com/painterdanila12/beerhop" \
      studio.danilapainter.project="beerhop"

COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 8080
