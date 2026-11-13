# Защита сайта от сканеров и Cloudflare

> 2026-11-13. Повод: техбот получал поток «гость · открыл /.env.uat, /.env~, /app/.env…» —
> автоматические сканеры ищут забытые файлы с паролями. У нас таких файлов по этим путям
> нет (Django их не отдаёт), это шум, а не взлом.

## Что уже сделано в коде (без Cloudflare)

1. **Техбот не видит сканы.** Запрос гостя, на который сайт ответил 404, не пишется ни в
   поток действий, ни в «Новые IP» (`blog/services/ops_events.py::track_web_request`).
   Действия вошедших людей (в т.ч. их 404) — как раньше.
2. **nginx режет сканы до Django** (`deploy/linux/nginx-vc-platform.conf`): `/.env*`, `/.git`,
   `*.php`, `/wp-*`, `/owa/`, `/phpmyadmin`… → `444` (соединение закрывается без ответа, в
   лог не пишется). `/.well-known/` не трогается — он нужен certbot.
   **На сервер применяется вручную** (деплой nginx не перезаписывает):
   ```bash
   # на сервере, в /etc/nginx/sites-enabled/<конфиг сайта> — добавить блок location ~* (...)
   # из deploy/linux/nginx-vc-platform.conf ПЕРЕД location /static/ (в оба server: 80 и 443)
   nginx -t && systemctl reload nginx
   curl -s -o /dev/null -w "%{http_code}\n" https://<домен>/.env   # 000 — соединение закрыто
   curl -s -o /dev/null -w "%{http_code}\n" https://<домен>/        # 200
   ```
3. **Настоящий IP за Cloudflare** — `CF-Connecting-IP` (`ops_events.client_ip`).

Этого достаточно, чтобы сканы перестали беспокоить. Cloudflare — дополнительный слой.

## ⚠️ Прежде чем включать Cloudflare

- **Нужен свой домен.** `193-109-79-228.sslip.io` в Cloudflare не добавить — это чужой домен.
- **Cloudflare в России замедляют.** Мы уже проверяли (Worker для сайта, 2026-11-13): путь
  до Cloudflare «замирает» после ~12–16 КБ, большие CSS/JS не догружаются. Если включить
  проксирование (оранжевое облако), сайт может не открываться у части волонтёров без VPN.
  **Проверьте на нескольких телефонах с мобильным интернетом РФ до переключения DNS.**
  Если не работает — оставайтесь на п. 1–2 выше (и при желании fail2ban, ниже), либо
  используйте российский аналог: [DDoS-Guard](https://ddos-guard.ru/),
  [Yandex Cloud Smart Web Security](https://yandex.cloud/ru/services/smartwebsecurity),
  [Qrator](https://qrator.net/ru/).

## Инструкция: Cloudflare (бесплатный план)

1. **Домен.** Купите домен (например, на [reg.ru](https://www.reg.ru/) или
   [nic.ru](https://www.nic.ru/)); `.ru` удобнее — VPN-приложения пускают его напрямую.
2. **Аккаунт:** [dash.cloudflare.com/sign-up](https://dash.cloudflare.com/sign-up).
3. **Добавить сайт:** Add a site → домен → план **Free**
   ([инструкция](https://developers.cloudflare.com/fundamentals/manage-domains/add-site/)).
   Cloudflare покажет два NS-сервера — пропишите их у регистратора вместо его NS
   (смена занимает от минут до суток).
4. **DNS:** запись `A`, имя `@`, значение `193.109.79.228`, **Proxied** (оранжевое облако).
   Для `www` — `CNAME www → @`, тоже Proxied.
5. **HTTPS:** SSL/TLS → Overview → **Full (strict)**
   ([про режимы](https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/full-strict/)).
   На сервере нужен сертификат на новый домен: либо `certbot --nginx -d <домен> -d www.<домен>`
   (сделать ДО включения оранжевого облака или на время выключить его), либо
   [Origin CA сертификат Cloudflare](https://developers.cloudflare.com/ssl/origin-configuration/origin-ca/).
   Также: SSL/TLS → Edge Certificates → **Always Use HTTPS** — вкл.
6. **Правило против сканеров:** Security → WAF → Custom rules → Create rule
   ([инструкция](https://developers.cloudflare.com/waf/custom-rules/create-dashboard/)),
   «Edit expression», вставить, Action — **Block**:
   ```
   (starts_with(http.request.uri.path, "/.") and not starts_with(http.request.uri.path, "/.well-known/"))
   or ends_with(http.request.uri.path, ".php")
   or ends_with(http.request.uri.path, ".env")
   or starts_with(http.request.uri.path, "/wp-")
   or starts_with(http.request.uri.path, "/owa/")
   or starts_with(http.request.uri.path, "/phpmyadmin")
   or starts_with(http.request.uri.path, "/vendor/")
   or starts_with(http.request.uri.path, "/cgi-bin")
   ```
7. **Боты:** Security → Bots → **Bot Fight Mode** — вкл.
   ([описание](https://developers.cloudflare.com/bots/get-started/bot-fight-mode/)).
   Бот Telegram работает через polling и через Cloudflare не ходит — не затронут.
   Если Mini App или вход через Telegram начнут сбоить — выключить и проверить.
8. **(Опц.) Лимит запросов:** Security → WAF → Rate limiting rules — например, больше
   100 запросов за 10 с с одного IP → Block на 10 мин
   ([инструкция](https://developers.cloudflare.com/waf/rate-limiting-rules/create-zone-dashboard/)).
9. **Сайт под новым доменом** — в `/opt/vc_platform/.env` на сервере:
   `ALLOWED_HOSTS` и `CSRF_TRUSTED_ORIGINS` (добавить `https://<домен>`), `WEBAPP_URL=https://<домен>`;
   перезапуск `systemctl restart vc-platform vc-bot`. В @BotFather: `/setdomain` для входа
   через Telegram и новая ссылка Mini App (`/mybots → Bot Settings → Menu Button / Web App`).
10. **Закрыть сервер от обхода Cloudflare** (иначе сканеры ходят прямо на IP): в nginx
    пускать только [IP Cloudflare](https://www.cloudflare.com/ips/) и брать настоящий IP
    ([инструкция](https://developers.cloudflare.com/support/troubleshooting/restoring-visitor-ips/restoring-original-visitor-ips/)):
    ```nginx
    # /etc/nginx/conf.d/cloudflare.conf (списки — с https://www.cloudflare.com/ips-v4 и ips-v6)
    set_real_ip_from 173.245.48.0/20;   # … все диапазоны из списка
    real_ip_header CF-Connecting-IP;
    ```
    и в `server { … }` сайта: `allow <диапазоны Cloudflare>; deny all;` — но **только после
    п. 4–9 и проверки**, иначе сайт по старому адресу перестанет открываться.
11. **Проверка:** `https://<домен>/` открывается; `https://<домен>/.env` → страница Cloudflare
    «Sorry, you have been blocked»; в техботе в потоке IP посетителей, а не Cloudflare.

## Без Cloudflare: fail2ban (по желанию)

Банит IP, которые долбят несуществующие пути: `apt install fail2ban`, фильтр на
`444`/`404` в `/var/log/nginx/access.log` (для 444 нужно временно включить access_log в
блоке сканеров). Инструкция: [fail2ban + nginx](https://www.digitalocean.com/community/tutorials/how-to-protect-an-nginx-server-with-fail2ban-on-ubuntu-20-04).
