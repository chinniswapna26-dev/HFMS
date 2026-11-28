"""
Django settings for HFMS project.
"""

import os
from pathlib import Path
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')


# PostgreSQL driver configuration for Windows

if os.name == 'nt':

    pg_bin = Path(r'C:\Program Files\PostgreSQL\16\bin')

    if pg_bin.is_dir():

        os.environ['PATH'] = (
            str(pg_bin)
            + os.pathsep
            + os.environ.get('PATH', '')
        )

        os.environ['PSYCOPG_IMPL'] = 'python'


# ==========================================
# SECURITY SETTINGS
# ==========================================

SECRET_KEY = os.getenv('DJANGO_SECRET_KEY')

if not SECRET_KEY:
    raise RuntimeError('DJANGO_SECRET_KEY is missing from .env')


DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'


PRODUCTION = os.getenv(
    'PRODUCTION', 'False'
).lower() == 'true'


if PRODUCTION:
    DEBUG = False


ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv(
        'ALLOWED_HOSTS',
        '127.0.0.1,localhost'
    ).split(',')
    if host.strip()
]


# HTTPS security

SECURE_SSL_REDIRECT = PRODUCTION

SESSION_COOKIE_SECURE = PRODUCTION

CSRF_COOKIE_SECURE = PRODUCTION

SESSION_COOKIE_HTTPONLY = True

SESSION_COOKIE_SAMESITE = 'Lax'

CSRF_COOKIE_SAMESITE = 'Lax'

SECURE_CONTENT_TYPE_NOSNIFF = True

X_FRAME_OPTIONS = 'DENY'

SECURE_REFERRER_POLICY = 'same-origin'


# HTTP Strict Transport Security

SECURE_HSTS_SECONDS = (
    int(os.getenv('HSTS_SECONDS', '0'))
    if PRODUCTION else 0
)

SECURE_HSTS_INCLUDE_SUBDOMAINS = False

SECURE_HSTS_PRELOAD = False


# Trusted reverse proxy configuration

if PRODUCTION and os.getenv(
    'TRUST_PROXY_HTTPS', 'False'
).lower() == 'true':

    SECURE_PROXY_SSL_HEADER = (
        'HTTP_X_FORWARDED_PROTO',
        'https'
    )


# Application definition

INSTALLED_APPS = [

    'rest_framework',
    'corsheaders',

    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'core',
    'hostel',
    'mess',
    'security',
    'repairs',
]


# Middleware

MIDDLEWARE = [

    'corsheaders.middleware.CorsMiddleware',

    'django.middleware.security.SecurityMiddleware',

    'whitenoise.middleware.WhiteNoiseMiddleware',

    'django.contrib.sessions.middleware.SessionMiddleware',

    'django.middleware.common.CommonMiddleware',

    'django.middleware.csrf.CsrfViewMiddleware',

    'django.contrib.auth.middleware.AuthenticationMiddleware',

    'core.activity.ActivityMiddleware',

    'core.middleware.DepartmentAccessMiddleware',

    'django.contrib.messages.middleware.MessageMiddleware',

    'django.middleware.clickjacking.XFrameOptionsMiddleware',

]


# Login settings

LOGIN_URL = '/login/'

LOGIN_REDIRECT_URL = '/'

LOGOUT_REDIRECT_URL = '/login/'


ROOT_URLCONF = 'config.urls'


TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',

        'DIRS': [],

        'APP_DIRS': True,

        'OPTIONS': {

            'context_processors': [

                'django.template.context_processors.request',

                'django.contrib.auth.context_processors.auth',

                'core.context_processors.notification_count',

                'django.contrib.messages.context_processors.messages',

            ],
        },
    },
]


WSGI_APPLICATION = 'config.wsgi.application'


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DB_ENGINE = os.getenv('DB_ENGINE', 'sqlite').lower()


if os.getenv('DATABASE_URL'):

    from urllib.parse import urlparse, unquote, parse_qsl

    db_url = urlparse(os.environ['DATABASE_URL'])

    if db_url.scheme not in ('postgresql', 'postgres'):
        raise RuntimeError('Invalid DATABASE_URL scheme')

    db_options = dict(parse_qsl(db_url.query))

    db_options['sslmode'] = 'require'

    DATABASES = {
        'default': {

            'ENGINE': 'django.db.backends.postgresql',

            'NAME': unquote(db_url.path.lstrip('/')),

            'USER': unquote(db_url.username or ''),

            'PASSWORD': unquote(db_url.password or ''),

            'HOST': db_url.hostname,

            'PORT': db_url.port or 5432,

            'OPTIONS': db_options,

            'CONN_MAX_AGE': 0,

        }
    }


elif PRODUCTION:

    raise RuntimeError('DATABASE_URL is required in production')


elif DB_ENGINE == 'postgresql':

    if not os.getenv('DB_PASSWORD'):
        raise RuntimeError('DB_PASSWORD is missing from .env')

    DATABASES = {
        'default': {

            'ENGINE': 'django.db.backends.postgresql',

            'NAME': os.getenv('DB_NAME', 'hfms_db'),

            'USER': os.getenv('DB_USER', 'hfms_user'),

            'PASSWORD': os.getenv('DB_PASSWORD'),

            'HOST': os.getenv('DB_HOST', 'localhost'),

            'PORT': os.getenv('DB_PORT', '5432'),

        }
    }


elif DB_ENGINE == 'sqlite':

    DATABASES = {
        'default': {

            'ENGINE': 'django.db.backends.sqlite3',

            'NAME': BASE_DIR / 'db.sqlite3',

        }
    }


else:

    raise RuntimeError('Invalid DB_ENGINE configuration')


# ==========================================
# PASSWORD SECURITY
# ==========================================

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


# Internationalization

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'Asia/Kolkata'

USE_I18N = True

USE_TZ = True


# Static files

STATIC_URL = '/static/'

STATIC_ROOT = BASE_DIR / 'staticfiles'


# ==========================================
# BREVO EMAIL CONFIGURATION
# ==========================================

BREVO_API_KEY = os.getenv('BREVO_API_KEY', '')

BREVO_SENDER_EMAIL = os.getenv('BREVO_SENDER_EMAIL', '')

BREVO_SENDER_NAME = os.getenv('BREVO_SENDER_NAME', 'HFMS')

DEFAULT_FROM_EMAIL = BREVO_SENDER_EMAIL


# Email backend - Brevo HTTPS API

MAILERS = {

    'default': {

        'BACKEND': 'core.email_backend.BrevoEmailBackend',

    },

}


# ==========================================
# DJANGO REST FRAMEWORK
# ==========================================

REST_FRAMEWORK = {

    'DEFAULT_AUTHENTICATION_CLASSES': [

        'rest_framework.authentication.SessionAuthentication',

    ],

    'DEFAULT_PERMISSION_CLASSES': [

        'rest_framework.permissions.IsAuthenticated',

    ],

    'DEFAULT_PAGINATION_CLASS':
        'rest_framework.pagination.PageNumberPagination',

    'PAGE_SIZE': 10,

}


# ==========================================
# CORS AND REACT CONFIGURATION
# ==========================================

LOCAL_REACT_ORIGINS = (
    'http://localhost:5173,'
    'http://127.0.0.1:5173'
)


CORS_ALLOWED_ORIGINS = [

    origin.strip()

    for origin in os.getenv(

        'CORS_ALLOWED_ORIGINS',

        '' if PRODUCTION else LOCAL_REACT_ORIGINS

    ).split(',')

    if origin.strip()

]


CORS_ALLOW_CREDENTIALS = True

CORS_ALLOW_ALL_ORIGINS = False


CSRF_TRUSTED_ORIGINS = [

    origin.strip()

    for origin in os.getenv(

        'CSRF_TRUSTED_ORIGINS',

        '' if PRODUCTION else LOCAL_REACT_ORIGINS

    ).split(',')

    if origin.strip()

]


CORS_URLS_REGEX = r'^/api/.*$'

# React production static files

REACT_DIST = BASE_DIR / 'frontend' / 'dist'

STATICFILES_DIRS = []

if REACT_DIST.is_dir():
    STATICFILES_DIRS.append(
        ('react', REACT_DIST)
    )


# Default primary key type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

EMAIL_BACKEND = "core.email_backend.BrevoEmailBackend"
