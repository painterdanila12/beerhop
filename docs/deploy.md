# beerhop.top на сервері netcup: як викласти

Сайт статичний: GitHub Actions збирає його разом із nginx в один образ і кладе в GHCR, сервер сам раз на 2 хвилини забирає новий образ.

```
браузер ── beerhop.top ──► Cloudflare ══ тунель ══► контейнер tunnel ─► web (nginx зі сторінками)
git push у main ──► GitHub Actions: збирання + перевірка ──► ghcr.io/painterdanila12/beerhop ◄── сервер забирає (deploy/update.sh)
```

- У GitHub немає ні ключів, ні доступу до сервера.
- Назовні на сервері не відкрито жодного порту, запити приходять тунелем Cloudflare.
- Контейнер `web` без root, без інтернету, файлова система лише для читання.
- Проєкт живе в rootless Docker окремого користувача `beerhop`: він не бачить інших проєктів на сервері (DONUT DASH, «Маю роботу») і не чіпає системний Docker.
- Тестова копія на Cloudflare Pages (`beerhop.danilapainter.studio`) працює як і раніше, незалежно від сервера.

На будь-якій адресі, крім `beerhop.top` і `www.beerhop.top`, сервер закриває сайт від пошуковиків (`X-Robots-Tag` і `robots.txt` з `Disallow`). Тому спершу сайт відкрито на проміжній адресі **`beer.danilapainter.studio`** (закрита від пошуковиків) — і нічого не зіпсувати.

## Що потрібно один раз

### 1. Образ у GHCR

1. `git push` у `main` → вкладка **Actions** → workflow **site** має бути зеленим.
2. Новий пакет GitHub створює **приватним**. Сайт і так публічний, секретів в образі немає, тому найпростіше зробити пакет публічним: github.com/painterdanila12 → **Packages** → `beerhop` → **Package settings** → **Change visibility** → Public. Тоді `docker login` на сервері не потрібен.
   Якщо пакет лишається приватним: на сервері один раз виконати `docker login ghcr.io -u painterdanila12` з токеном (classic PAT) лише з правом `read:packages`.

### 2. Тунель Cloudflare

1. Cloudflare → **Zero Trust** → **Networks** → **Tunnels** → **Create a tunnel** → **Cloudflared**, назва `beerhop`.
2. На кроці встановлення нічого не встановлювати: скопіювати лише **токен** (довгий рядок після `--token`).
3. **Public Hostname**: subdomain `beer`, domain `danilapainter.studio`, service `HTTP` → `web:8080`.

Сам `beerhop.top` і `www` додати в тунель **лише після** переїзду старого сайту на `parkove.beerhop.top` (див. «Перемкнути beerhop.top» нижче).

### 3. Сервер (netcup, Debian), з root

```sh
apt install -y uidmap dbus-user-session slirp4netns iptables systemd-container curl git   # systemd-container — це machinectl
adduser --disabled-password --gecos "" beerhop
loginctl enable-linger beerhop          # контейнери й таймер працюють і без входу користувача
```

Далі від імені `beerhop`. Входити саме через `machinectl shell beerhop@`, а не через `su`, інакше не буде `systemctl --user`.

```sh
curl -fsSL https://get.docker.com/rootless | FORCE_ROOTLESS_INSTALL=1 sh    # свій dockerd у ~/bin
echo 'export PATH=$HOME/bin:$PATH DOCKER_HOST=unix:///run/user/$(id -u)/docker.sock' >> ~/.profile && . ~/.profile
docker info | grep -i rootless           # має бути «rootless»

# docker compose: установник rootless його не ставить — модуль у домашню папку, з перевіркою контрольної суми
A=$(uname -m); mkdir -p ~/.docker/cli-plugins && cd ~/.docker/cli-plugins
curl -fsSLO "https://github.com/docker/compose/releases/latest/download/docker-compose-linux-$A"
curl -fsSL "https://github.com/docker/compose/releases/latest/download/docker-compose-linux-$A.sha256" | sha256sum -c -
mv "docker-compose-linux-$A" docker-compose && chmod +x docker-compose && cd
docker compose version
```

Репозиторій приватний, тому папку `deploy/` найпростіше скопіювати з Mac (на Mac, з `~/beerhop`):

```sh
ssh root@<IP сервера> mkdir -p /home/beerhop/beerhop     # rsync сам не створює вкладені папки
rsync -a --exclude secrets deploy/ root@<IP сервера>:/home/beerhop/beerhop/deploy/
ssh root@<IP сервера> chown -R beerhop:beerhop /home/beerhop/beerhop
```

Знову на сервері, від імені `beerhop`:

```sh
cd ~/beerhop/deploy
mkdir -m 700 secrets
cp tunnel.env.example secrets/tunnel.env && nano secrets/tunnel.env   # токен з кроку 2
chmod 600 secrets/tunnel.env

docker compose pull
docker compose up -d --no-build
docker compose ps                  # обидва running, web — healthy
curl -sI https://beer.danilapainter.studio | head -n 1      # HTTP/2 200
```

Автооновлення:

```sh
mkdir -p ~/.config/systemd/user
cp systemd/bh-update.* ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now bh-update.timer
systemctl --user list-timers        # bh-update.timer у списку
```

## Перемкнути beerhop.top

1. Старий сайт уже працює на `parkove.beerhop.top`, а кнопки «Замовити» в `src/site.json` ведуть туди.
2. Cloudflare → DNS: прибрати записи `beerhop.top` і `www`, які ведуть на старий сайт.
3. Тунель `beerhop` → **Public Hostname** → додати `beerhop.top` і `www.beerhop.top` → `HTTP` → `web:8080`.
4. Перевірити: `curl -sI https://beerhop.top | grep -i robots`: рядка **не** має бути (сайт відкритий для пошуковиків).
5. `beer.danilapainter.studio` можна лишити або прибрати з тунелю.

## Щоденне

- **Оновлення**: нічого робити не треба. Push у `main`, що змінює `src/`, `assets/` або `deploy/nginx.conf` → **Actions** (зелена галочка) → за ≤ 2 хв нова версія на сервері.
- **Кеш Cloudflare**: файли `assets/…?v=N` Cloudflare кешує на 30 днів. Не відкривати `?v=N` нової версії, поки сама сторінка не почала посилатися на неї (тобто поки сервер не оновився): інакше під новим номером закешується старий файл. Якщо таке сталося — підняти `VERSION` у `build.py` ще раз.
- **Логи**: `cd ~/beerhop/deploy && docker compose logs -f web`
- **Відкат**: у `deploy/.env` рядок `BH_TAG=<sha коміту>` (список — у Packages на GitHub), потім `./update.sh`. Повернутися на свіжу версію — прибрати рядок.
- **Зміни в `deploy/docker-compose.yml` чи `update.sh`** сервер сам не забирає (поруч секрети). Після такої зміни знову `rsync` з Mac (як вище), потім `docker compose up -d --no-build`.

## Перевірити образ на Mac

```sh
docker build -f deploy/Dockerfile -t bh-web .
docker run --rm --read-only --tmpfs /tmp --cap-drop ALL -p 18080:8080 bh-web   # http://127.0.0.1:18080
```
