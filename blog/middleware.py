"""Middleware специфичные для TG Mini App (architecture.md §2.1, §3) и для
трекинга активности (аналитика/дашборд логов)."""
import time

from django.utils import timezone

# Кто может встраивать Mini App во фрейм (Telegram Web/Desktop открывают его в <iframe>).
TELEGRAM_FRAME_ANCESTORS = "frame-ancestors 'self' https://web.telegram.org https://*.telegram.org"
WEBAPP_ENTRY_PATH = '/webapp/'

ANALYTICS_EXCLUDED_PREFIXES = ('/static/', '/analytics/', '/admin/', '/join/')


class TelegramWebAppFrameMiddleware:
    """Разрешает встраивание сайта в `<iframe>` только для сессий, вошедших через
    Mini App (`views.webapp_auth` ставит `request.session['is_webapp_session'] = True`)
    и странице входа `/webapp/`: убирает X-Frame-Options, ставит CSP `frame-ancestors`
    только для доменов Telegram.
    Обычный веб-вход по логину/паролю по-прежнему защищён `XFrameOptionsMiddleware`
    (DENY) — этот middleware должен идти позже него в `MIDDLEWARE`, чтобы иметь
    возможность переопределить уже выставленный заголовок.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        in_mini_app = bool(getattr(request, 'session', None) and request.session.get('is_webapp_session'))
        if in_mini_app or request.path == WEBAPP_ENTRY_PATH:
            # Нестандартный `ALLOWALL` браузеры трактуют по-разному; современный способ —
            # CSP frame-ancestors (только Telegram) без X-Frame-Options.
            # XFrameOptionsMiddleware стоит снаружи (обрабатывает ответ позже нас) и
            # дописал бы DENY — флаг exempt отключает его для этого ответа.
            response.xframe_options_exempt = True
            if 'X-Frame-Options' in response:
                del response['X-Frame-Options']
            response['Content-Security-Policy'] = TELEGRAM_FRAME_ANCESTORS
        return response


class HardBanMiddleware:
    """REQ-ROLE-005: человек из стоп-листа с уже открытой сессией разлогинивается при
    следующем запросе и видит нейтральную страницу. Ставится после AuthenticationMiddleware
    и ДО ImpersonationMiddleware (проверяем того, кто реально вошёл). Статика и /healthz/ —
    без проверки."""
    SKIP_PREFIXES = ('/static/', '/healthz/')

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, 'user', None)
        if (user is not None and user.is_authenticated and not request.path.startswith(self.SKIP_PREFIXES)
                and not (getattr(request, 'session', None) is not None and request.session.get('impersonator_id'))):
            from blog.services import hard_ban
            if hard_ban.is_user_banned(user):
                from blog.views.hard_ban import hard_ban_denied
                from blog.logging_utils import get_web_logger
                get_web_logger(__name__).warning('Стоп-лист: активная сессия user=%s разлогинена', user.pk)
                return hard_ban_denied(request)
        return self.get_response(request)


class ImpersonationMiddleware:
    """REQ-ADM-002: сессия «под пользователем» (`session['impersonator_id']`) помечает
    все логи запроса — `actor()` дописывает `[via admin=<id>]`. Ставится после
    AuthenticationMiddleware и до трекинга/техбота."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        from blog.logging_utils import reset_impersonation, set_impersonation
        admin_id = request.session.get('impersonator_id') if getattr(request, 'session', None) is not None else None
        user = getattr(request, 'user', None)
        if not (admin_id and user is not None and user.is_authenticated):
            return self.get_response(request)
        request.impersonator_id = admin_id
        token = set_impersonation(user.pk, admin_id)
        try:
            return self.get_response(request)
        finally:
            reset_impersonation(token)


class ActivityTrackingMiddleware:
    """Пишет структурированные события активности (analytics_web_sessions/
    analytics_web_page_views) для дашборда аналитики. Должен идти после
    `AuthenticationMiddleware` в MIDDLEWARE, чтобы иметь `request.user`.

    `WebPageView` создаётся в `process_view` (после разрешения URL, но до вызова
    самого view) — так его id доступен уже во время рендера шаблона через
    `request.analytics_page_view_id` (подставляется в `<body data-page-view-id>`,
    `base.html`, для heartbeat из `analytics.js`). `load_ms` дозаписывается после
    ответа. Сбой аналитики никогда не должен ронять ответ пользователю — вся
    запись обёрнута в try/except с логированием в веб-канал.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        started = time.monotonic()
        response = self.get_response(request)
        try:
            self._finalize(request, time.monotonic() - started)
        except Exception:
            from blog.logging_utils import get_web_logger
            get_web_logger(__name__).exception('Сбой ActivityTrackingMiddleware (finalize)')
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        try:
            self._start(request)
        except Exception:
            from blog.logging_utils import get_web_logger
            get_web_logger(__name__).exception('Сбой ActivityTrackingMiddleware (start)')
        return None

    def _trackable(self, request):
        path = request.path
        if path.startswith(ANALYTICS_EXCLUDED_PREFIXES):
            return False
        if request.method != 'GET':
            return False
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return False
        session = getattr(request, 'session', None)
        if session is None:
            return False
        from blog.services.ops_events import is_monitoring
        return not is_monitoring(request)  # REQ-ADM-006: монитор не в аналитике

    def _start(self, request):
        if not self._trackable(request):
            return
        session = request.session
        if not session.session_key:
            session.save()  # форсируем создание session_key для гостей без куки-сессии

        from data_base import data_controller as dc
        from blog.services.roles import role_slug

        user = request.user if getattr(request, 'user', None) and request.user.is_authenticated else None
        now = timezone.now()

        web_session = dc.get_or_create_web_session(
            session.session_key,
            user=user,
            role_snapshot=role_slug(user) if user else 'guest',
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            seen_at=now,
        )

        view_name = request.resolver_match.url_name if request.resolver_match else ''
        page_view = dc.create_web_page_view(web_session, request.path, view_name)
        request.analytics_page_view_id = page_view.id

    def _finalize(self, request, elapsed_seconds):
        page_view_id = getattr(request, 'analytics_page_view_id', None)
        if page_view_id is None:
            return
        from data_base import data_controller as dc
        dc.set_page_view_load_ms(page_view_id, int(elapsed_seconds * 1000))


class OpsMonitorMiddleware:
    """Технический бот (2026-11-13): каждое действие на сайте → `interaction_log`
    (страница / форма без значений полей), ответ дольше 3 с → событие «ошибка» со всем,
    что известно о запросе и человеке (IP, браузер, сессия, время…). Сбой учёта не
    влияет на ответ. Ставится после AuthenticationMiddleware."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        started = time.monotonic()
        response = self.get_response(request)
        from blog.services import ops_events
        ops_events.track_web_request(request, response, int((time.monotonic() - started) * 1000))
        return response
