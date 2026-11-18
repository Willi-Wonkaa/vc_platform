// Лоадер Mini App (/webapp/): берёт initData из Telegram WebApp SDK, отправляет на
// webapp_auth и переходит по redirect. Адрес входа и локальная копия SDK — в data-атрибутах
// своего <script>. Если SDK с telegram.org не загрузился — подхватывает локальную копию.
(function () {
    var self = document.currentScript;
    var authUrl = self.getAttribute('data-auth-url');
    var fallback = self.getAttribute('data-sdk-fallback');
    var msg = document.getElementById('msg');

    function say(text) { msg.textContent = text; }

    function loadSdk(done) {
        if (window.Telegram && window.Telegram.WebApp) return done();
        if (!fallback) return done();
        var s = document.createElement('script');
        s.src = fallback;
        s.onload = done;
        s.onerror = done;
        document.head.appendChild(s);
    }

    function login(tg) {
        try { tg.ready(); tg.expand(); } catch (e) { /* старый клиент */ }
        var initData = tg.initData || '';
        if (!initData) {
            say('Не удалось получить данные Telegram. Закройте и откройте приложение заново через кнопку в боте.');
            return;
        }
        fetch(authUrl, {
            method: 'POST',
            credentials: 'same-origin',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: 'init_data=' + encodeURIComponent(initData),
        })
        .then(function (r) {
            return r.json().catch(function () { return {}; }).then(function (data) {
                return { ok: r.ok, status: r.status, data: data };
            });
        })
        .then(function (res) {
            if (res.data.redirect) {
                window.location.replace(res.data.redirect);
            } else {
                say(res.data.error || ('Не удалось войти (код ' + res.status + '). Попробуйте ещё раз.'));
            }
        })
        .catch(function () {
            say('Нет связи с сервером. Проверьте интернет и откройте приложение заново.');
        });
    }

    loadSdk(function () {
        var tg = window.Telegram && window.Telegram.WebApp;
        if (!tg) {
            say('Не загрузился модуль Telegram. Откройте приложение через кнопку «Личный кабинет» в Telegram-боте.');
            return;
        }
        login(tg);
    });
})();
