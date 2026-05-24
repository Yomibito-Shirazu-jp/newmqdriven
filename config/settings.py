import os
from pathlib import Path
import dj_database_url
from dotenv import load_dotenv

# .env ファイルを読み込む
load_dotenv()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
# Must be provided via SECRET_KEY env var in any non-dev environment.
SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "django-insecure-dev-only-do-not-use-in-production",
)

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.getenv("DEBUG", "False").lower() in ("1", "true", "yes")

# Comma-separated list, e.g. "erp.b-p.co.jp,mqdriven-django-pdw36wmy5q-an.a.run.app"
ALLOWED_HOSTS = [h.strip() for h in os.getenv("ALLOWED_HOSTS", "*").split(",") if h.strip()]

# Comma-separated list of fully-qualified origins (must include scheme).
CSRF_TRUSTED_ORIGINS = [
    o.strip() for o in os.getenv(
        "CSRF_TRUSTED_ORIGINS",
        "https://*.run.app,https://*.a.run.app",
    ).split(",") if o.strip()
]

# Application definition

INSTALLED_APPS = [
    "unfold",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "dashboard",
    "masters",
    "sales",
    "approvals",
    "accounting",
    "purchasing",
    "inventory",
    "manufacturing",
    "hr",
    "ai",
    "accounts",
    "system_config",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Database
DATABASES = {
    "default": dj_database_url.config(
        default=os.getenv("DATABASE_URL", "sqlite:///db.sqlite3"),
        conn_max_age=600,
    )
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Internationalization
LANGUAGE_CODE = "ja"
TIME_ZONE = "Asia/Tokyo"
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

AUTH_USER_MODEL = "accounts.User"
LOGIN_URL = "/admin/login/"

UNFOLD = {
    "SITE_TITLE": "文唱堂印刷 ERP",
    "SITE_HEADER": "BUNSHODO ERP",
    "SITE_SYMBOL": "speed", 
    "COLORS": {
        "primary": {
            "50": "250 252 255",
            "100": "240 249 255",
            "200": "186 230 253",
            "300": "125 211 252",
            "400": "56 189 248",
            "500": "14 165 233",
            "600": "2 132 199",
            "700": "3 105 161",
            "800": "7 89 133",
            "900": "12 74 110",
            "950": "8 51 68",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": "分析・ダッシュボード",
                "items": [
                    {"title": "ダッシュボード", "icon": "grid_view", "link": "/admin/"},
                ],
            },
            {
                "title": "営業管理",
                "items": [
                    {"title": "リード", "icon": "person_add", "link": "/admin/sales/lead/"},
                    {"title": "顧客", "icon": "group", "link": "/admin/masters/customer/"},
                    {"title": "プロジェクト", "icon": "work", "link": "/admin/sales/project/"},
                    {"title": "見積管理", "icon": "description", "link": "/admin/sales/estimate/"},
                    {"title": "作業(ジョブ)", "icon": "assignment", "link": "/admin/sales/job/"},
                ],
            },
            {
                "title": "承認ワークフロー",
                "items": [
                    {"title": "申請一覧", "icon": "fact_check", "link": "/admin/approvals/application/"},
                    {"title": "申請種別", "icon": "settings_suggest", "link": "/admin/approvals/applicationcode/"},
                    {"title": "承認ルート", "icon": "alt_route", "link": "/admin/approvals/approvalroute/"},
                ],
            },
            {
                "title": "会計・購買",
                "items": [
                    {"title": "売上請求", "icon": "receipt_long", "link": "/admin/accounting/invoice/"},
                    {"title": "仕入発注", "icon": "shopping_cart", "link": "/admin/accounting/purchaseorder/"},
                    {"title": "支払先", "icon": "payments", "link": "/admin/accounting/paymentrecipient/"},
                    {"title": "固定費", "icon": "account_balance", "link": "/admin/accounting/fixedcost/"},
                ],
            },
            {
                "title": "マスタ管理",
                "items": [
                    {"title": "商品マスタ", "icon": "inventory_2", "link": "/admin/masters/product/"},
                    {"title": "勘定科目", "icon": "account_tree", "link": "/admin/masters/accountitem/"},
                    {"title": "顧客ランク", "icon": "star", "link": "/admin/masters/customerrank/"},
                ],
            },
            {
                "title": "業務管理",
                "items": [
                    {"title": "在庫管理", "icon": "inventory", "link": "/admin/inventory/inventoryitem/"},
                    {"title": "製造管理", "icon": "precision_manufacturing", "link": "/admin/manufacturing/manufacturingorder/"},
                    {"title": "発注管理", "icon": "shopping_cart", "link": "/admin/purchasing/purchaseorder/"},
                ],
            },
            {
                "title": "人事・勤怠",
                "items": [
                    {"title": "従業員マスタ", "icon": "badge", "link": "/admin/hr/employee/"},
                    {"title": "勤怠記録", "icon": "schedule", "link": "/admin/hr/attendance/"},
                ],
            },
            {
                "title": "システム管理",
                "items": [
                    {"title": "ユーザー", "icon": "person", "link": "/admin/accounts/user/"},
                    {"title": "部署", "icon": "domain", "link": "/admin/accounts/department/"},
                    {"title": "ロール", "icon": "security", "link": "/admin/accounts/role/"},
                    {"title": "会社情報", "icon": "business", "link": "/admin/accounts/company/"},
                ],
            },
            {
                "title": "設定",
                "items": [
                    {"title": "システム全体設定", "icon": "settings", "link": "/admin/system_config/systemsettings/1/change/"},
                ],
            },
        ],
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- 外部サービス連携設定 (管理画面のDBから動的にオーバーライド可能にする) ---

def get_dynamic_setting(field_name, default_value):
    try:
        from system_config.models import SystemSettings
        config = SystemSettings.load()
        val = getattr(config, field_name, None)
        if val is not None and val != "" and val != default_value:
            return val
    except:
        pass
    return default_value

def get_dynamic_bool_setting(field_name, default_value):
    try:
        from system_config.models import SystemSettings
        config = SystemSettings.load()
        val = getattr(config, field_name, None)
        if val is not None:
            return val
    except:
        pass
    return default_value

# Email (SMTP) 設定
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = get_dynamic_setting("email_host", os.getenv("EMAIL_HOST", "smtp.gmail.com"))
EMAIL_PORT = int(get_dynamic_setting("email_port", os.getenv("EMAIL_PORT", 587)))
EMAIL_USE_TLS = get_dynamic_bool_setting("email_use_tls", os.getenv("EMAIL_USE_TLS", "True") == "True")
EMAIL_HOST_USER = get_dynamic_setting("email_host_user", os.getenv("EMAIL_HOST_USER", ""))
EMAIL_HOST_PASSWORD = get_dynamic_setting("email_host_password", os.getenv("EMAIL_HOST_PASSWORD", ""))
DEFAULT_FROM_EMAIL = get_dynamic_setting("default_from_email", os.getenv("DEFAULT_FROM_EMAIL", "文唱堂印刷 ERP <noreply@example.com>"))

# Google Gemini API 設定
GEMINI_API_KEY = get_dynamic_setting("gemini_api_key", os.getenv("GEMINI_API_KEY", ""))

# Supabase 外部連携設定 (Storage / APIアクセス用)
SUPABASE_URL = get_dynamic_setting("supabase_url", os.getenv("SUPABASE_URL", ""))
SUPABASE_KEY = get_dynamic_setting("supabase_key", os.getenv("SUPABASE_KEY", ""))
SUPABASE_STORAGE_BUCKET = get_dynamic_setting("supabase_storage_bucket", os.getenv("SUPABASE_STORAGE_BUCKET", "erp-media"))

# Authentication Settings
LOGIN_URL = "login"
LOGOUT_REDIRECT_URL = "login"

# Google OAuth2 settings (DB optional override → env fallback)
GOOGLE_OAUTH_CLIENT_ID = get_dynamic_setting(
    "google_oauth_client_id", os.getenv("GOOGLE_OAUTH_CLIENT_ID", "")
)
GOOGLE_OAUTH_CLIENT_SECRET = get_dynamic_setting(
    "google_oauth_client_secret", os.getenv("GOOGLE_OAUTH_CLIENT_SECRET", "")
)

