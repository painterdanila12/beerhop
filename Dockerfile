# Сборка сайта и раздача через nginx.
FROM python:3.12-alpine AS build
WORKDIR /app
COPY src ./src
COPY assets ./assets
RUN python3 src/build.py

FROM nginx:1.27-alpine
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
