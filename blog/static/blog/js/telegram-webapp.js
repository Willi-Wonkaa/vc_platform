// Сайт внутри Telegram Mini App (подключается base.html только в сессии Mini App,
// после telegram-web-app.js). Делает полный сайт похожим на приложение:
//  - системная кнопка «Назад» Telegram ходит по истории сайта (иначе Android закрывает
//    приложение), на первой странице — скрыта;
//  - вертикальный свайп при прокрутке таблиц не закрывает приложение;
//  - ссылки на t.me открываются в самом Telegram, внешние сайты — во внешнем браузере
//    (в webview они застревают без способа вернуться).
(function () {
    var tg = window.Telegram && window.Telegram.WebApp;
    if (!tg) {
        // SDK с telegram.org не загрузился — подхватываем локальную копию и перезапускаемся.
        var self = document.currentScript;
        var fallback = self && self.getAttribute('data-sdk-fallback');
        if (fallback && !window.__vcSdkRetry) {
            window.__vcSdkRetry = true;
            var sdk = document.createElement('script');
            sdk.src = fallback;
            sdk.onload = function () {
                var again = document.createElement('script');
                again.src = self.src;
                document.head.appendChild(again);
            };
            document.head.appendChild(sdk);
        }
        return;
    }
    if (!tg || !tg.initData && !document.body.hasAttribute('data-webapp-session')) return;
    try { tg.ready(); tg.expand(); } catch (e) { /* старый клиент */ }
    try { if (tg.disableVerticalSwipes) tg.disableVerticalSwipes(); } catch (e) { /* Bot API < 7.7 */ }

    var KEY = 'vc-webapp-depth';
    function depth() {
        try { return parseInt(sessionStorage.getItem(KEY) || '0', 10) || 0; } catch (e) { return 0; }
    }
    function setDepth(n) {
        try { sessionStorage.setItem(KEY, String(Math.max(0, n))); } catch (e) { /* приватный режим */ }
    }
    // Глубина навигации внутри Mini App: back-переход уменьшает, обычный — увеличивает.
    var nav = performance.getEntriesByType && performance.getEntriesByType('navigation')[0];
    var type = nav ? nav.type : 'navigate';
    if (type === 'back_forward') setDepth(depth() - 1);
    else if (type === 'navigate' && document.referrer && document.referrer.indexOf(location.origin) === 0) setDepth(depth() + 1);

    function syncBack() {
        if (!tg.BackButton) return;
        if (depth() > 0) tg.BackButton.show();
        else tg.BackButton.hide();
    }
    if (tg.BackButton) {
        tg.BackButton.onClick(function () {
            var backdrop = document.getElementById('modal-backdrop');
            if (typeof closeModal === 'function' && backdrop && !backdrop.hidden) {
                closeModal();
                return;
            }
            history.back();
        });
    }
    // Мягкая навигация сайта (modal.js) ходит через pushState — тоже считаем глубину.
    var push = history.pushState;
    history.pushState = function () {
        var result = push.apply(history, arguments);
        setDepth(depth() + 1);
        syncBack();
        return result;
    };
    window.addEventListener('popstate', function () { setDepth(depth() - 1); syncBack(); });
    syncBack();
    window.addEventListener('pageshow', syncBack);

    document.addEventListener('click', function (e) {
        var a = e.target.closest && e.target.closest('a[href]');
        if (!a || e.defaultPrevented) return;
        var href = a.href;
        if (/^https:\/\/t\.me\//.test(href) && tg.openTelegramLink) {
            e.preventDefault();
            tg.openTelegramLink(href);
            return;
        }
        var external = /^https?:\/\//.test(href) && href.indexOf(location.origin) !== 0;
        if (external && tg.openLink) {
            e.preventDefault();
            tg.openLink(href);
        }
    }, true);
})();
