"""
Django settings for myproject project.
"""

from pathlib import Path
import environ

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False),
)
environ.Env.read_env(BASE_DIR / '.env')

SECRET_KEY = env('SECRET_KEY')
DEBUG = env('DEBUG')
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=[])

# ---------------------------------------------------------------------------
# Продакшн-настройки за обратным прокси (Beget / Passenger).
#
# На хостинге HTTPS терминируется фронтендом Beget, а до Django запрос доходит
# по HTTP с заголовком X-Forwarded-Proto. Без этих настроек Django считает
# соединение небезопасным и ломает secure-cookie, CSRF и редиректы.
#
# CSRF_TRUSTED_ORIGINS обязателен на Django 4+: для POST-форм и AJAX с HTTPS-домена
# нужно явно перечислить схему+хост, иначе получаем 403 CSRF. Берётся из .env
# (список полных origin'ов, напр. https://vc.iedanimk.beget.tech).
# ---------------------------------------------------------------------------
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
CSRF_TRUSTED_ORIGINS = env.list('CSRF_TRUSTED_ORIGINS', default=[])
USE_X_FORWARDED_HOST = True

# Secure-cookie управляются через .env, а не привязаны к DEBUG: пока на проде нет
# HTTPS (SSL ещё не выпущен), их нужно держать выключенными — иначе браузер не
# сохранит secure CSRF/session-cookie по http и вход в аккаунт падает с 403 CSRF.
# После выпуска SSL достаточно выставить COOKIE_SECURE=True в .env (без правки кода).
#
# По умолчанию в проде (DEBUG=False) — True: безопасно для целевого HTTPS. Локально
# (DEBUG=True) — всегда False, чтобы работал http://127.0.0.1.
_secure_cookies_default = not DEBUG
SESSION_COOKIE_SECURE = env.bool('COOKIE_SECURE', default=_secure_cookies_default)
CSRF_COOKIE_SECURE = env.bool('COOKIE_SECURE', default=_secure_cookies_default)
SECURE_SSL_REDIRECT = env.bool('SECURE_SSL_REDIRECT', default=False)

TG_BOT_TOKEN = env('TG_BOT_TOKEN', default='')
# Прокси для запросов бота к Telegram (socks5://… или http://…); пусто — напрямую.
TG_PROXY = env('TG_PROXY', default='')
# Кастомные эмодзи Telegram в сообщениях бота (шорткоды в tg_bot/templates_text).
# False — те же тексты с обычными эмодзи (если Telegram не пускает бота к кастомным).
TG_CUSTOM_EMOJI = env.bool('TG_CUSTOM_EMOJI', default=True)
# Свой адрес Bot API (прокси на Cloudflare Worker); важнее TG_PROXY. Пусто — api.telegram.org.
TG_API_URL = env('TG_API_URL', default='')
# Username бота без ведущего @ — нужен для Telegram Login Widget и deep-link
# «войти через бота» (t.me/<username>?start=weblogin) на странице входа.
TG_BOT_USERNAME = env('TG_BOT_USERNAME', default='')
# Технический бот (deploy/ошибки/входы/поток действий/нагрузка/бэкап) — отдельный процесс
# `manage.py run_ops_bot`. Доступ — только вайт-лист: люди из таблицы ops_subscribers
# (добавляются в боте: /allow @ник) и OPS_BOT_WHITELIST (@ники или telegram_id через запятую).
OPS_BOT_TOKEN = env('OPS_BOT_TOKEN', default='')
OPS_BOT_WHITELIST = {item.strip().lstrip('@').casefold() for item in env.list('OPS_BOT_WHITELIST', default=[]) if item.strip()}
# Бэкапы SQLite (кнопка в техботе и ежедневный в 23:55 МСК): сюда же, хранятся BACKUP_KEEP_DAYS.
BACKUP_DIR = env('BACKUP_DIR', default=str(BASE_DIR / 'backups'))
BACKUP_KEEP_DAYS = env.int('BACKUP_KEEP_DAYS', default=14)
# Публичный HTTPS-адрес сайта — нужен для кнопки запуска Mini App из бота
# (Telegram требует HTTPS; для локальной разработки — туннель вроде ngrok/cloudflared).
WEBAPP_URL = env('WEBAPP_URL', default='')
# Тестовый стенд (2026-11-20): непустое имя — плашка на всех страницах «это не прод».
STAND_NAME = env('STAND_NAME', default='')
# Мониторинг портов прода с тестового стенда (REQ-ADM-003): домен прода и порты; на проде пусто.
PORT_HEALTH_TARGET = env('PORT_HEALTH_TARGET', default='')
PORT_HEALTH_PORTS = env('PORT_HEALTH_PORTS', default='80,443,8443,587,53')
# REQ-ADM-006 (стенд): тестовый пользователь для сценария «вход → ЛК → мероприятия»; пусто — без сценария.
HEALTH_USER_LOGIN = env('HEALTH_USER_LOGIN', default='')
HEALTH_USER_PASSWORD = env('HEALTH_USER_PASSWORD', default='')
HEALTH_USER_NAME = env('HEALTH_USER_NAME', default='Мониторинг')  # маркер приветствия в ЛК
HEALTH_SESSION_FILE = env('HEALTH_SESSION_FILE', default=str(BASE_DIR / '.port_health_session.json'))
# REQ-ADM-006: красные оповещения. Прод: принимает их на /tech/health-ingest/ по этому секрету
# (пусто — приём выключен). Стенд: тот же секрет + запасные чаты для отправки напрямую
# (sendMessage через TG_API_URL токеном OPS_BOT_TOKEN), если прод не ответил.
HEALTH_INGEST_SECRET = env('HEALTH_INGEST_SECRET', default='')
HEALTH_ALERT_CHAT_IDS = [c.strip() for c in env.list('HEALTH_ALERT_CHAT_IDS', default=[]) if c.strip()]

# Mini App = полный сайт внутри Telegram. В Telegram Web/Desktop он открыт во фрейме
# (iframe) чужого домена: cookie с SameSite=Lax там не сохраняются — вход терялся бы на
# второй странице. При HTTPS и заданном WEBAPP_URL — SameSite=None (только вместе с
# Secure); CSRF по-прежнему защищён токеном и проверкой Origin. Переопределяется
# COOKIE_SAMESITE в .env. Встраивание во фрейм разрешено только сессиям Mini App
# (blog.middleware.TelegramWebAppFrameMiddleware).
_samesite_default = 'None' if (SESSION_COOKIE_SECURE and WEBAPP_URL.startswith('https://')) else 'Lax'
SESSION_COOKIE_SAMESITE = env('COOKIE_SAMESITE', default=_samesite_default)
CSRF_COOKIE_SAMESITE = SESSION_COOKIE_SAMESITE

# Секрет для webhook-эндпоинта Telegram (см. tg_bot/webhook.py). Входит в непубличный
# путь `/tg/webhook/<secret>/` и в заголовок X-Telegram-Bot-Api-Secret-Token.
# На shared-хостинге Beget бот работает через webhook, а не long polling.
TG_WEBHOOK_SECRET = env('TG_WEBHOOK_SECRET', default='')

# Optional explicit LibreOffice executable (Windows paths may contain spaces).
SOFFICE_BIN = env('SOFFICE_BIN', default='')

# Закрытый список telegram_id, кому доступен технический дашборд аналитики (/analytics/)
# — не бизнес-роль (менеджер/ТЛ), а конкретные люди, которым доверена техническая
# диагностика нагрузки и внутренние логи. Пример в .env: ANALYTICS_ADMIN_TG_IDS=123456,789012
ANALYTICS_ADMIN_TG_IDS = set(env.list('ANALYTICS_ADMIN_TG_IDS', default=[]))


INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'blog',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'blog.middleware.TelegramWebAppFrameMiddleware',
    'blog.middleware.HardBanMiddleware',
    'blog.middleware.ImpersonationMiddleware',
    'blog.middleware.ActivityTrackingMiddleware',
    'blog.middleware.OpsMonitorMiddleware',
]

ROOT_URLCONF = 'myproject.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'blog' / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'blog.context_processors.role_flags',
                'blog.context_processors.appearance',
            ],
        },
    },
]

WSGI_APPLICATION = 'myproject.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

if env('DB_ENGINE', default='sqlite') == 'postgres':
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': env('DB_NAME'),
            'USER': env('DB_USER'),
            'PASSWORD': env('DB_PASSWORD'),
            'HOST': env('DB_HOST'),
            'PORT': env('DB_PORT'),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': env('SQLITE_PATH', default=str(BASE_DIR / 'db.sqlite3')),  # копия БД для разборов
            # Сканер и бот пишут одновременно с аналитикой: резервируем запись до
            # чтений внутри atomic, чтобы не срывать повышение read-lock → write-lock.
            'OPTIONS': {
                'timeout': 20,
                'transaction_mode': 'IMMEDIATE',
                # Чтение страниц не блокируется записью сканера, бота и аналитики.
                'init_command': 'PRAGMA journal_mode=WAL;',
            },
        }
    }

# Отдельная БД архива удалённых аккаунтов (2026-11-13): удалённый тех. админом аккаунт
# со всеми данными хранится здесь 30 дней (blog/services/account_archive.py). В неё
# мигрирует только AccountArchive — см. blog/db_routers.py; `migrate --database=archive`.
DATABASES['archive'] = {
    'ENGINE': 'django.db.backends.sqlite3',
    'NAME': env('ARCHIVE_DB_PATH', default=str(BASE_DIR / 'archive.sqlite3')),
    'OPTIONS': {'timeout': 20},
}
DATABASE_ROUTERS = ['blog.db_routers.ArchiveRouter']


AUTH_USER_MODEL = 'blog.User'

AUTHENTICATION_BACKENDS = [
    'blog.auth_backends.WebLoginBackend',
    'blog.auth_backends.TelegramWebAppBackend',
]

# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'dashboard'
LOGOUT_REDIRECT_URL = 'login'


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = 'ru'

TIME_ZONE = 'Europe/Moscow'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'blog' / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}

# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ---------------------------------------------------------------------------
# Логирование (см. documentation/logging.md)
#
# Три независимых канала логов, каждый в свой файл в logs/ с ротацией:
#   - logs/web.log  — веб-приложение (вьюхи, сервисы, аутентификация Web/Mini App)
#   - logs/bot.log  — Telegram-бот (хендлеры aiogram, диспетчер уведомлений)
#   - logs/db.log   — прямой слой доступа к данным (data_base/data_controller.py)
#
# Каналы разведены по именам логгеров: логгер, чьё имя начинается на `vc.web`
# (или Django-логгеры), пишет в web.log; `vc.bot.*` — в bot.log; `vc.db.*` — в db.log.
# Код получает нужный логгер через blog.logging_utils.get_logger(...) или напрямую
# logging.getLogger('vc.web'/'vc.bot'/'vc.db').
# ---------------------------------------------------------------------------

LOG_DIR = env('LOG_DIR', default=str(BASE_DIR / 'logs'))
Path(LOG_DIR).mkdir(parents=True, exist_ok=True)

# Уровень логирования по каналам можно поднять/опустить через .env без правки кода.
LOG_LEVEL = env('LOG_LEVEL', default='INFO')

# Максимальный размер одного файла лога до ротации и число хранимых бэкапов.
LOG_MAX_BYTES = env.int('LOG_MAX_BYTES', default=5 * 1024 * 1024)  # 5 МБ
LOG_BACKUP_COUNT = env.int('LOG_BACKUP_COUNT', default=5)


def _rotating_handler(filename):
    return {
        # Ротация не теряет строки, если файл занят вторым процессом runall (Windows).
        'class': 'blog.log_handlers.SafeRotatingFileHandler',
        'filename': str(Path(LOG_DIR) / filename),
        'maxBytes': LOG_MAX_BYTES,
        'backupCount': LOG_BACKUP_COUNT,
        'encoding': 'utf-8',
        'formatter': 'verbose',
        'level': LOG_LEVEL,
    }


LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{asctime} {levelname} [{name}] {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} [{name}] {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
            'level': LOG_LEVEL,
        },
        'web_file': _rotating_handler('web.log'),
        'bot_file': _rotating_handler('bot.log'),
        'db_file': _rotating_handler('db.log'),
        # Ошибки → технический бот (blog/services/ops_events.py).
        'ops': {'class': 'blog.ops_logging.OpsAlertHandler', 'level': 'ERROR', 'formatter': 'verbose'},
    },
    'loggers': {
        # Веб-приложение (наш код) — vc.web.*
        'vc.web': {
            'handlers': ['web_file', 'ops'],
            'level': LOG_LEVEL,
            'propagate': False,
        },
        # Telegram-бот — vc.bot.*
        'vc.bot': {
            'handlers': ['bot_file', 'ops'],
            'level': LOG_LEVEL,
            'propagate': False,
        },
        # Прямой доступ к БД — vc.db.*
        'vc.db': {
            'handlers': ['db_file'],
            'level': LOG_LEVEL,
            'propagate': False,
        },
        # Ошибки самого Django (запросы, сервер) — в web.log, это часть веб-канала.
        'django': {
            'handlers': ['web_file'],
            'level': 'INFO',
            'propagate': False,
        },
        'django.request': {
            'handlers': ['web_file', 'ops'],
            'level': 'WARNING',
            'propagate': False,
        },
        # Логи самой библиотеки aiogram — в bot.log.
        'aiogram': {
            'handlers': ['bot_file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# В режиме отладки дублируем всё в консоль — удобно при локальной разработке.
# В контейнерах (LOG_TO_STDOUT=1) — тоже: тогда `docker logs <service>` показывает
# логи приложения, а файловые обработчики остаются для совместимости/ротации.
if DEBUG or env.bool('LOG_TO_STDOUT', default=False):
    for _logger in ('vc.web', 'vc.bot', 'vc.db', 'django', 'aiogram'):
        handlers = LOGGING['loggers'][_logger]['handlers']
        if 'console' not in handlers:
            handlers.append('console')

# Тесты (2026-11-20): быстрый хэшер паролей — боевой PBKDF2 тратит ~0,2 с на каждый пароль.
import sys as _sys
if len(_sys.argv) > 1 and _sys.argv[1] == 'test':
    PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']
