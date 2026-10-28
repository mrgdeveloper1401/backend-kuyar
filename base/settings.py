import os
import sys
from datetime import timedelta
from pathlib import Path

from decouple import config, Csv
from kombu import Queue

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config(
    "SECRET_KEY",
    default="django-insecure-%tscy8m5gc+1p_ur4&&f93m-_4y%qs$#d0%_6-r",
)

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config("DEBUG", cast=bool, default=True)

ALLOWED_HOSTS = config("ALLOWED_HOSTS", cast=Csv(), default="*")

# Application definition
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.postgres",
    # third party app
    "apps.auth_app",
    "apps.core_app",
    "apps.notification_app",
    "apps.building_app",
    "apps.services_app",
    # "apps.parking_app",
    "apps.marketplace_app",
    "apps.feed_app",
    "apps.chat_app",
    "apps.payment_app",
    # third party package
    "rest_framework_simplejwt",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "base.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# Database
# https://docs.djangoproject.com/en/6.1/ref/settings/#databases
# MIN_SIZE = config("MIN_SIZE", cast=int, default=4)
# MAX_SIZE = config("MAX_SIZE", cast=int, default=10)  # for 5 worker --> 5 * 10 = 50
# MAX_IDLE = config("MAX_IDLE", cast=int, default=300)
# MAX_LIFETIME = config("MAX_LIFETIME", cast=int, default=3600)
# TIME_OUT = config("TIME_OUT", cast=int, default=10)

# DATABASES = {
#     "default": {
#         "ENGINE": "django.db.backends.postgresql",
#         "NAME": config("DB_NAME", default="nextdoor"),
#         "USER": config("DB_USER", default="postgres"),
#         "PASSWORD": config("DB_PASSWORD", default="postgres"),
#         "HOST": config("DB_HOST", default="localhost"),
#         "PORT": config("DB_PORT", default=6432, cast=int),
#         "OPTIONS": {
#             "pool": {
#                 "min_size": MIN_SIZE,  # حداقل 4 کانکشن همیشه باز و آماده (به ازای هر ورکر)
#                 "max_size": MAX_SIZE,  # اجازه رشد تا 10 کانکشن در پیک ترافیک (به ازای هر ورکر)
#                 "max_idle": MAX_IDLE,  # بستن کانکشن‌های اضافی پس از 5 دقیقه (300 ثانیه) بیکاری
#                 "max_lifetime": MAX_LIFETIME,  # نوسازی هر کانکشن پس از 1 ساعت (جلوگیری از کانکشن‌های زامبی)
#                 "timeout": TIME_OUT,  # حداکثر 10 ثانیه انتظار برای گرفتن کانکشن (جلوگیری از قفل شدن ورکر)
#             }
#         },
#     }
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": config("DB_NAME", default="nextdoor"),
        "USER": config("DB_USER", default="postgres"),
        "PASSWORD": config("DB_PASSWORD", default="postgres"),
        "HOST": config("DB_HOST", default="localhost"),
        "PORT": config("DB_PORT", default=6432, cast=int),
        "CONN_MAX_AGE": config("CONN_MAX_AGE", default=60, cast=int),
        "CONN_HEALTH_CHECKS": config("CONN_HEALTH_CHECKS", cast=bool, default=True),
        "OPTIONS": {
            "connect_timeout": config("POSTDB_CONNECT_TIMEOUT", cast=int, default=5)
        },
    },
}


# Password validation
# https://docs.djangoproject.com/en/6.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# Internationalization
# https://docs.djangoproject.com/en/6.1/topics/i18n/

LANGUAGE_CODE = config("LANGUAGE_CODE", default="en-us")

TIME_ZONE = config("TIME_ZONE", default="Asia/Tehran")

USE_I18N = config("USE_I18N", cast=bool, default=True)

USE_TZ = config("USE_TZ", cast=bool, default=True)

# default storages
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

USE_DJANGO_STORAGES = config("USE_DJANGO_STORAGES", cast=bool, default=True)
if USE_DJANGO_STORAGES:
    STORAGES["default"]["BACKEND"] = "storages.backends.s3.S3Storage"
    AWS_S3_REGION_NAME = "eu-west-1"
    AWS_DEFAULT_ACL = "public-read"
    AWS_QUERYSTRING_AUTH = config("AWS_QUERYSTRING_AUTH", default=False, cast=bool)
    AWS_ACCESS_KEY_ID = config("S3_ACCESS_KEY", cast=str, default="")
    AWS_SECRET_ACCESS_KEY = config("S3_SECRET_KEY", cast=str, default="")
    AWS_STORAGE_BUCKET_NAME = config("S3_BUCKET_NAME", cast=str, default="")
    AWS_S3_ENDPOINT_URL = config("S3_BUCKET_URL", cast=str, default="")
    AWS_S3_FILE_OVERWRITE = config("S3_FILE_OVERWRITE", cast=bool, default=False)
    AWS_S3_MAX_MEMORY_SIZE = config(
        "S3_MAX_MEMORY_SIZE", cast=int, default=2097152
    )  # byte --> 2MB
else:
    MEDIA_ROOT = BASE_DIR / "media"  # upload file into dir
    MEDIA_URL = "/media/"  # address in url


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.1/howto/static-files/
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# Email
# https://docs.djangoproject.com/en/6.1/topics/email/#topic-email-configuration
MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.console.EmailBackend",
    },
}

# custom user model
AUTH_USER_MODEL = "auth_app.User"

# reset framework
# TODO, first must be {}
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "NUM_PROXIES": 1 if not DEBUG else None,
    "EXCEPTION_HANDLER": "api.utils.drf_exceptions.custom_exception_handler",
}

# jwt
ACCESS_TOKEN_LIFETIME = config("ACCESS_TOKEN_LIFETIME", cast=int, default=60)
REFRESH_TOKEN_LIFETIME = config("REFRESH_TOKEN_LIFETIME", cast=int, default=365)
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=ACCESS_TOKEN_LIFETIME),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=REFRESH_TOKEN_LIFETIME),
}

# celery config
# Redis به عنوان بروکر
CELERY_BROKER_URL = config("REDIS_URL", default="redis://localhost:6381/2")
CELERY_RESULT_BACKEND = config("RESULT_REDIS_URL", default="redis://localhost:6381/3")
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_ENABLE_UTC = True
CELERY_TASK_ACKS_LATE = False  # تسک وقتی از صف حذف می‌شود که واقعاً اجرا شده باشد.
if CELERY_TASK_ACKS_LATE:
    # اگر worker هنگام اجرای تسک از بین برود، تسک دوباره به صف برگردد.
    CELERY_TASK_REJECT_ON_WORKER_LOST = True

# قبل از kill شدن، یک exception می‌دهد
CELERY_TASK_SOFT_TIME_LIMIT = config(
    "CELERY_TASK_SOFT_TIME_LIMIT", cast=int, default=30
)
# بعد از این زمان، تسک به زور قطع می‌شود
CELERY_TASK_TIME_LIMIT = config("CELERY_TASK_TIME_LIMIT", cast=int, default=45)
# اگر نتیجه تسک لازم نیست، ذخیره نشود
# بهتر است به‌صورت پیش‌فرض نتیجه را ذخیره نکنی و فقط برای تسک‌های خاص override کنی:
CELERY_TASK_IGNORE_RESULT = config("CELERY_TASK_IGNORE_RESULT", cast=bool, default=True)
CELERY_WORKER_PREFETCH_MULTIPLIER = config(
    "CELERY_WORKER_PREFETCH_MULTIPLIER", cast=int, default=1
)
CELERY_WORKER_CONCURRENCY = config("CELERY_WORKER_CONCURRENCY", cast=int, default=4)

# تعداد دفعاتی است که Celery هنگام قطع بودن یا در دسترس نبودن Broker (اینجا Redis) برای اتصال مجدد تلاش می‌کند.
CELERY_BROKER_CONNECTION_MAX_RETRIES = config(
    "CELERY_BROKER_MAX_RETRIES", cast=int, default=5
)
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = (
    True  # اگر Redis بالا نباشه، موقع استارت خطاهای زودهنگام کمتر می‌گیری
)

# نظمیات سلری بیت
USE_CELERY_BEAT = config("USE_CELERY_BEAT", cast=bool, default=True)
if USE_CELERY_BEAT:
    INSTALLED_APPS.append("django_celery_beat")
    CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"

# وضعیت تسک های سلری برای مانیتورینگ
CELERY_TASK_TRACK_STARTED = True  # باعث می‌شود وقتی worker واقعاً شروع به اجرای تسک کرد، وضعیت آن به STARTED تغییر کند.
CELERY_WORKER_SEND_TASK_EVENTS = (
    False  # باعث می‌شود worker رویدادهای مربوط به اجرای تسک را منتشر کند.
)
CELERY_TASK_SEND_SENT_EVENT = True  # وقتی برنامه Django یک تسک را به broker ارسال می‌کند، event مربوط به ارسال شدن آن را نیز منتشر می‌کند:

# صف های سلری
CELERY_TASK_QUEUES = (Queue("otp"), Queue("notification"))

# تنظمیات کشینگ درون جنگو
# cache session engine
SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = config("SESSION_CACHE_ALIAS", cast=str, default="default")
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": config(
            "CACHE_REDIS_LOCATION", cast=str, default="redis://localhost:6381/1"
        ),
        "OPTIONS": {
            "SERIALIZER": config(
                "REDIS_DEFAULT_SERIALIZER",
                cast=str,
                default="django_redis.serializers.msgpack.MSGPackSerializer",
            ),
            "SOCKET_CONNECT_TIMEOUT": config(
                "SOCKET_DEFAULT_CONNECT_TIMEOUT", default=10, cast=int
            ),
            "SOCKET_TIMEOUT": config("SOCKET_DEFAULT_TIMEOUT", default=15, cast=int),
            "TIMEOUT": config(
                "CACHE_DEFAULT_TIMEOUT", cast=int, default=1209600
            ),  # fot two week
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
            "CONNECTION_POOL_KWARGS": {
                "max_connections": config(
                    "REDIS_MAX_CONNECTION", cast=int, default=20
                ),  # Total: 5 workers × 20 = 100 connections maximum
                "retry_on_timeout": config(
                    "REDIS_DEFAULT_POOL_RETRY_TIMEOUT", default=True, cast=bool
                ),
                "health_check_interval": config(
                    "REDIS_DEFAULT_HEALTH_CHECK_INTERVAL", default=True, cast=bool
                ),
                "socket_keepalive": config(
                    "REDIS_DEFAULT_SOCKET_KEEPALIVE", default=True, cast=bool
                ),
            },
        },
    },
    "axes": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": config(
            "AXES_CACHE_REDIS_LOCATION", cast=str, default="redis://localhost:6381/2"
        ),
    },
}

# testing
TESTING = "test" in sys.argv or "PYTEST_VERSION" in os.environ

# debug toolbar
USE_DEBUG_TOOLBAR = config("USE_DEBUG_TOOLBAR", cast=bool, default=True)
if DEBUG and USE_DEBUG_TOOLBAR and not TESTING:
    INSTALLED_APPS.append("debug_toolbar")
    MIDDLEWARE.insert(0, "debug_toolbar.middleware.DebugToolbarMiddleware")
    INTERNAL_IPS = [
        # ...
        "127.0.0.1",
        # ...
    ]
    DEBUG_TOOLBAR_CONFIG = {
        # Toolbar options
        "SHOW_COLLAPSED": True,
        # Panel options
        "SQL_WARNING_THRESHOLD": 100,  # milliseconds,
        "RESULTS_CACHE_SIZE": 100,
    }

# use asgi server daphne
USE_DAPHNE = config("USE_DAPHNE", cast=bool, default=True)
if USE_DAPHNE:
    INSTALLED_APPS.insert(0, "daphne")

ASGI_APPLICATION = "base.asgi.application"

USE_CHANNELS = config("USE_CHANNELS", cast=bool, default=True)
if USE_CHANNELS:
    INSTALLED_APPS.append("channels")
    CHANNEL_LAYERS_REDIS_HOST = config(
        "CHANNEL_LAYERS_REDIS_HOST", cast=str, default="localhost"
    )
    CHANNEL_LAYERS_REDIS_PORT = config(
        "CHANNEL_LAYERS_REDIS_PORT", cast=int, default=6381
    )
    CHANNEL_LAYERS_REDIS_TIMEOUT = config(
        "CHANNEL_LAYERS_REDIS_TIMEOUT", cast=int, default=10
    )

    CHANNEL_LAYERS = {
        "default": {
            "BACKEND": "channels_redis.core.RedisChannelLayer",
            "CONFIG": {
                "hosts": [
                    {
                        "address": f"redis://{CHANNEL_LAYERS_REDIS_HOST}:{CHANNEL_LAYERS_REDIS_PORT}/2",
                        "socket_timeout": CHANNEL_LAYERS_REDIS_TIMEOUT,
                    }
                ],
            },
        },
    }

# dj extensions
USE_DJANGO_EXTENSIONS = config("USE_DJANGO_EXTENSIONS", cast=bool, default=True)
if USE_DJANGO_EXTENSIONS:
    INSTALLED_APPS.append("django_extensions")

# login console
if DEBUG:
    LOGGING = {
        "version": 1,
        "disable_existing_loggers": False,
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
            },
        },
        "loggers": {
            "django.db.backends": {
                "handlers": ["console"],
                "level": "DEBUG",
            },
        },
    }

USE_DRF_SPECTACULAR = config("USE_DRF_SPECTACULAR", cast=bool, default=True)
if USE_DRF_SPECTACULAR:
    lst = ["drf_spectacular", "drf_spectacular_sidecar"]
    INSTALLED_APPS.extend(lst)
    REST_FRAMEWORK["DEFAULT_SCHEMA_CLASS"] = "drf_spectacular.openapi.AutoSchema"
    SPECTACULAR_SETTINGS = {
        "TITLE": "kuyar",
        "DESCRIPTION": "kuyar",
        "VERSION": "1.0.0",
        "SERVE_INCLUDE_SCHEMA": False,
        "SWAGGER_UI_DIST": "SIDECAR",  # shorthand to use the sidecar instead
        "SWAGGER_UI_FAVICON_HREF": "SIDECAR",
        "REDOC_DIST": "SIDECAR",
    }

USE_REST_FRAMEWORK = config("USE_REST_FRAMEWORK", cast=bool, default=True)
if USE_REST_FRAMEWORK:
    INSTALLED_APPS.append("rest_framework")

    USE_CRISPY_FORMS = config("USE_CRISPY_FORMS", cast=bool, default=True)
    if USE_CRISPY_FORMS:
        INSTALLED_APPS.append("crispy_forms")

        USE_CRISPY_BOOTSTRAP = config("USE_CRISPY_BOOTSTRAP", cast=bool, default=True)
        if USE_CRISPY_BOOTSTRAP:
            INSTALLED_APPS.append("crispy_bootstrap5")
            CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
            CRISPY_TEMPLATE_PACK = "bootstrap5"

USE_DJ_FILTER = config("USE_DJ_FILTER", cast=bool, default=True)
if USE_DJ_FILTER:
    INSTALLED_APPS.append("django_filters")
    REST_FRAMEWORK["DEFAULT_FILTER_BACKENDS"] = (
        "django_filters.rest_framework.DjangoFilterBackend",
    )

USE_CORS = config("USE_CORS", cast=bool, default=True)
USE_DEV_LOCAL = config("USE_DEV_LOCAL", cast=bool, default=True)
if USE_CORS:
    INSTALLED_APPS.append("corsheaders")
    MIDDLEWARE.insert(0, "corsheaders.middleware.CorsMiddleware")
    CORS_ALLOWED_ORIGINS = config("CORS_ALLOWED_ORIGINS", cast=Csv(), default=None)

    if USE_DEV_LOCAL:
        CORS_ALLOWED_ORIGINS.append("http://localhost:3000")


USE_SECURE_HEADER = config("USE_SECURE_HEADER", cast=bool, default=True)
if USE_SECURE_HEADER:
    # Https/ssl settings
    SECURE_SSL_REDIRECT = False  # redirect http request into https request
    USE_X_FORWARDED_HOST = True  # use header x-forwarded-host
    USE_X_FORWARDED_PORT = True  # use header x-forwarded-port

    # HSTS settings
    SECURE_HSTS_SECONDS = 31536000  # 1 year, hsts validity period
    SECURE_HSTS_PRELOAD = True  #
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True  # active hsts into subdomain

    # cookie
    SESSION_COOKIE_SECURE = True  # session cookie only https
    SESSION_COOKIE_DOMAIN = config(
        "SESSION_COOKIE_DOMAIN", cast=str
    )  # for example --> .example.com, domain cookie
    SESSION_COOKIE_HTTPONLY = True  # prevent access with by javascript

    # csrf
    CSRF_COOKIE_SECURE = True  # send cookie csrf only https
    CSRF_COOKIE_HTTPONLY = True  # csrf prevent access javascript
    CSRF_COOKIE_SAMESITE = "Strict"  # Prevent cookie requests on cross-site requests
    CSRF_COOKIE_DOMAIN = config(
        "CSRF_COOKIE_DOMAIN", cast=str
    )  # for example --> .example.com, domain csrf cookie
    CSRF_COOKIE_AGE = 3600  # csrf cookie validity period

    # Content Security Settings
    SECURE_CONTENT_TYPE_NOSNIFF = True  # prevent mime sniffing
    SECURE_BROWSER_XSS_FILTER = True  # active filter xss in browser
    SECURE_REFERRER_POLICY = (
        "strict-origin-when-cross-origin"  # control information  on source request
    )
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

    # Frame & Clickjacking Protection
    X_FRAME_OPTIONS = "DENY"  # prevent show iframe


# مسیر ذخیره فایل‌های لاگ (مطمئن شوید پوشه logs وجود دارد و دسترسی نوشتن دارد)
LOGGING_DIR = os.path.join(BASE_DIR, "logs")
if not os.path.exists(LOGGING_DIR):
    os.makedirs(LOGGING_DIR, exist_ok=True)

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,  # لاگ‌های پیش‌فرض جنگو غیرفعال نشوند
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {process:d} {thread:d} {message}",
            "style": "{",
        },
        "simple": {
            "format": "{levelname} {asctime} {message}",
            "style": "{",
        },
    },
    "filters": {
        "require_debug_false": {
            "()": "django.utils.log.RequireDebugFalse",  # فقط زمانی که DEBUG = False است کار کند
        },
    },
    "handlers": {
        # ذخیره خطاها در فایل
        "error_file": {
            "level": "ERROR",
            "class": "logging.handlers.RotatingFileHandler",  # چرخش فایل برای جلوگیری از حجیم شدن بیش از حد
            "filename": os.path.join(LOGGING_DIR, "django_error.log"),
            "maxBytes": 1024 * 1024 * 5,  # 5 مگابایت
            "backupCount": 5,  # نگهداری ۵ فایل پشتیبان قبلی
            "formatter": "verbose",
        },
        # (اختیاری) ارسال ایمیل در صورت بروز خطای 500 یا بالاتر
        # 'mail_admins': {
        #     'level': 'ERROR',
        #     'class': 'django.utils.log.AdminEmailHandler',
        #     'filters': ['require_debug_false'],
        #     'include_html': True, # ارسال جزئیات کامل درخواست (Traceback) به صورت HTML
        # },
    },
    "loggers": {
        # لاگر اصلی جنگو
        "django": {
            "handlers": ["error_file"],
            "level": "ERROR",
            "propagate": True,
        },
        # لاگر درخواست‌های HTTP (اختیاری: اگر می‌خواهید خطاهای 4xx یا 5xx را هم داشته باشید)
        "django.request": {
            "handlers": ["error_file"],
            "level": "ERROR",
            "propagate": False,
        },
    },
}
if DEBUG:
    LOGGING["handlers"]["console"] = {
        "level": "INFO",
        "class": "logging.StreamHandler",
    }
    LOGGING["loggers"]["django"]["handlers"].append("console")
    LOGGING["loggers"]["django"]["level"] = "INFO"
