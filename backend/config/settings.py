import os
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured
BASE_DIR = Path(__file__).resolve().parent.parent
# Production = deployed on Vercel, explicitly marked, or a real DB is wired.
# In production we FAIL CLOSED: no fallback secret, no SQLite, no localhost
# hosts, no DEBUG. A misconfigured deploy must refuse to boot, not serve
# forgeable sessions / a throwaway database.
IS_PRODUCTION = bool(os.environ.get('VERCEL')) or os.environ.get('ENVIRONMENT','').strip().lower() in ('production','prod') or bool(os.environ.get('MYSQL_HOST'))
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', '')
if IS_PRODUCTION:
    if len(SECRET_KEY) < 32 or SECRET_KEY == 'dev-only-change-in-production-please-set-env':
        raise ImproperlyConfigured('DJANGO_SECRET_KEY must be set to a strong random value (>=32 chars) in production')
    if not os.environ.get('MYSQL_HOST') or not os.environ.get('MYSQL_USER') or not os.environ.get('MYSQL_PASSWORD'):
        raise ImproperlyConfigured('MYSQL_HOST, MYSQL_USER and MYSQL_PASSWORD must be set in production (no SQLite fallback)')
    if os.environ.get('DJANGO_DEBUG','0') == '1':
        raise ImproperlyConfigured('DJANGO_DEBUG must be off in production')
elif not SECRET_KEY:
    SECRET_KEY = 'dev-only-change-in-production-please-set-env'  # local dev/test only
DEBUG = os.environ.get('DJANGO_DEBUG', '0') == '1' and not IS_PRODUCTION
ALLOWED_HOSTS = [h.strip() for h in os.environ.get('DJANGO_ALLOWED_HOSTS', '').split(',') if h.strip()]
if not ALLOWED_HOSTS:
    # Derive from Vercel's own deployment URLs before giving up.
    ALLOWED_HOSTS = [h for h in (os.environ.get('VERCEL_PROJECT_PRODUCTION_URL',''), os.environ.get('VERCEL_URL','')) if h]
if IS_PRODUCTION:
    if not ALLOWED_HOSTS or all(h in ('localhost','127.0.0.1') for h in ALLOWED_HOSTS):
        raise ImproperlyConfigured('DJANGO_ALLOWED_HOSTS must name the real production host(s)')
else:
    ALLOWED_HOSTS = ALLOWED_HOSTS or ['localhost','127.0.0.1']
INSTALLED_APPS = ['django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','corsheaders','rest_framework','store']
MIDDLEWARE = ['store.middleware.RequestIdMiddleware','corsheaders.middleware.CorsMiddleware','django.middleware.gzip.GZipMiddleware','django.middleware.security.SecurityMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware']
ROOT_URLCONF = 'config.urls'
TEMPLATES = [{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']}}]
WSGI_APPLICATION = 'config.wsgi.application'
# MySQL (TiDB-compatible) via env in production; SQLite only local dev/test fallback.
if os.environ.get('MYSQL_HOST'):
    import pymysql; pymysql.install_as_MySQLdb()
    DATABASES = {'default': {'ENGINE':'django.db.backends.mysql','NAME':os.environ.get('MYSQL_DATABASE','womens_clothing'),'USER':os.environ.get('MYSQL_USER',''),'PASSWORD':os.environ.get('MYSQL_PASSWORD',''),'HOST':os.environ['MYSQL_HOST'],'PORT':os.environ.get('MYSQL_PORT','4000'),'CONN_MAX_AGE':int(os.environ.get('DB_CONN_MAX_AGE','0')),'OPTIONS':{'charset':'utf8mb4','ssl':({'ca':os.environ['MYSQL_SSL_CA']} if os.environ.get('MYSQL_SSL_CA') else {'verify_mode':True})} if os.environ.get('MYSQL_SSL','1')=='1' else {'charset':'utf8mb4'}}}
else:
    DATABASES = {'default': {'ENGINE':'django.db.backends.sqlite3','NAME':os.environ.get('SQLITE_PATH',BASE_DIR/'db.sqlite3'),'OPTIONS':{'timeout':20}}}
AUTH_PASSWORD_VALIDATORS = [{'NAME':'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},{'NAME':'django.contrib.auth.password_validation.MinimumLengthValidator','OPTIONS':{'min_length':8}},{'NAME':'django.contrib.auth.password_validation.CommonPasswordValidator'},{'NAME':'django.contrib.auth.password_validation.NumericPasswordValidator'}]
LANGUAGE_CODE='en-us'; TIME_ZONE='Asia/Kabul'; USE_I18N=True; USE_TZ=True
STATIC_URL='static/'; STATIC_ROOT=BASE_DIR/'staticfiles'
MEDIA_URL='media/'; MEDIA_ROOT=BASE_DIR/'media'
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
CORS_ALLOWED_ORIGINS=[o.strip() for o in os.environ.get('CORS_ALLOWED_ORIGINS','').split(',') if o.strip()]
if not CORS_ALLOWED_ORIGINS:
    _site=os.environ.get('SITE_URL','').rstrip('/')
    CORS_ALLOWED_ORIGINS=[_site] if _site.startswith('https://') else ['http://localhost:5173','http://127.0.0.1:5173']
# Idempotency-Key must be allow-listed or browsers block the checkout
# preflight and every order with the header fails cross-origin.
from corsheaders.defaults import default_headers as _cors_default_headers
CORS_ALLOW_HEADERS=[*_cors_default_headers,'idempotency-key']
# Frontend fetches with credentials:'include' (refresh cookie); without
# this header browsers block every cross-origin API response.
CORS_ALLOW_CREDENTIALS=True
REST_FRAMEWORK={'DEFAULT_AUTHENTICATION_CLASSES':['rest_framework_simplejwt.authentication.JWTAuthentication'],'DEFAULT_THROTTLE_CLASSES':['rest_framework.throttling.AnonRateThrottle','rest_framework.throttling.UserRateThrottle'],'DEFAULT_THROTTLE_RATES':{'anon':os.environ.get('THROTTLE_ANON','600/min'),'user':os.environ.get('THROTTLE_USER','600/min'),'order':'20/min','auth':'10/min','analytics':os.environ.get('THROTTLE_ANALYTICS','300/min'),'like':os.environ.get('THROTTLE_LIKE','60/min'),'compute':os.environ.get('THROTTLE_COMPUTE','60/min'),'admin_write':os.environ.get('THROTTLE_ADMIN_WRITE','120/min')},'NUM_PROXIES':1,'EXCEPTION_HANDLER':'store.exceptions.api_exception_handler'}  # anon/user generous: shoppers share CGNAT IPs; order/auth stay strict. NUM_PROXIES=1: exactly one trusted proxy hop (Vercel) so X-Forwarded-For cannot be spoofed to dodge throttles.
if not DEBUG:
    REST_FRAMEWORK['DEFAULT_RENDERER_CLASSES']=['rest_framework.renderers.JSONRenderer']  # no browsable API in production
from datetime import timedelta
SIMPLE_JWT={'ACCESS_TOKEN_LIFETIME':timedelta(minutes=30),'REFRESH_TOKEN_LIFETIME':timedelta(days=7),'ROTATE_REFRESH_TOKENS':True}
# Refresh tokens rotate on every use; each refresh jti is a UserSession row,
# revoked on rotation/logout/revoke (server-side blacklist). Login also sets
# the refresh token as an httpOnly cookie (wc_refresh) for cookie refresh.
# Card payment: env-ready only, never faked. Set STRIPE_SECRET_KEY to enable later.
STRIPE_SECRET_KEY=os.environ.get('STRIPE_SECRET_KEY','')
# Sample catalogue must never be orderable by accident. Owner may enable
# demo ordering explicitly with ALLOW_SAMPLE_ORDERS=1.
ALLOW_SAMPLE_ORDERS=os.environ.get('ALLOW_SAMPLE_ORDERS','0')=='1'
ADMIN_ORDER_EMAIL=os.environ.get('ADMIN_ORDER_EMAIL','').strip()
ORDER_RESERVATION_HOURS=int(os.environ.get('ORDER_RESERVATION_HOURS','48'))
ORDER_PHONE_LIMIT_24H=int(os.environ.get('ORDER_PHONE_LIMIT_24H','5'))

SECURE_CONTENT_TYPE_NOSNIFF=True
SECURE_CROSS_ORIGIN_OPENER_POLICY='same-origin'
SESSION_COOKIE_SAMESITE='Lax'; CSRF_COOKIE_SAMESITE='Lax'
# Refresh cookie: storefront and API are different sites in production
# (separate *.vercel.app hosts = different sites), so a Lax cookie is
# never sent on the cross-site refresh POST and sessions silently die
# after 30 min. None+Secure is required there; CSRF is held off by the
# JSON content-type preflight + CORS allowlist on that endpoint.
REFRESH_COOKIE_SAMESITE='None' if IS_PRODUCTION else 'Lax'
SECURE_REFERRER_POLICY='same-origin'
X_FRAME_OPTIONS='DENY'
SESSION_COOKIE_HTTPONLY=True
CSRF_COOKIE_HTTPONLY=False
if IS_PRODUCTION:
    SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO','https')
if not DEBUG:
    # HTTPS redirect defaults ON in production; only an explicit
    # DJANGO_SSL_REDIRECT=0 (e.g. behind a TLS-terminating proxy that
    # already redirects) turns it off.
    SECURE_SSL_REDIRECT=os.environ.get('DJANGO_SSL_REDIRECT','1' if IS_PRODUCTION else '0')=='1'
    SESSION_COOKIE_SECURE=True; CSRF_COOKIE_SECURE=True
    SECURE_HSTS_SECONDS=31536000; SECURE_HSTS_INCLUDE_SUBDOMAINS=True
DATA_UPLOAD_MAX_MEMORY_SIZE=8*1024*1024
FILE_UPLOAD_MAX_MEMORY_SIZE=8*1024*1024

EMAIL_BACKEND='django.core.mail.backends.smtp.EmailBackend' if os.environ.get('EMAIL_HOST') else 'django.core.mail.backends.locmem.EmailBackend'
EMAIL_HOST=os.environ.get('EMAIL_HOST',''); EMAIL_PORT=int(os.environ.get('EMAIL_PORT','587')); EMAIL_HOST_USER=os.environ.get('EMAIL_HOST_USER',''); EMAIL_HOST_PASSWORD=os.environ.get('EMAIL_HOST_PASSWORD',''); EMAIL_USE_TLS=os.environ.get('EMAIL_USE_TLS','1')=='1'; DEFAULT_FROM_EMAIL=os.environ.get('DEFAULT_FROM_EMAIL','no-reply@example.com')
EMAIL_TIMEOUT=int(os.environ.get('EMAIL_TIMEOUT','10'))
SITE_URL=os.environ.get('SITE_URL','http://localhost:5173')

VAPID_PUBLIC_KEY=os.environ.get('VAPID_PUBLIC_KEY','')
VAPID_PRIVATE_KEY=os.environ.get('VAPID_PRIVATE_KEY','')
