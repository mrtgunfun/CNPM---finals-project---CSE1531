"""Cấu hình Django cho backend NHT PC.

Cơ sở dữ liệu `nht_pc` được tạo sẵn bằng Script_NHT_PC.sql, vì vậy các model
trong app `shop` đặt managed = False và Django KHÔNG cần chạy migrate.
Xác thực dùng token ký (django.core.signing) nên không cần bảng session.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_env_file():
    env_path = BASE_DIR / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_env_file()


def env(name, default=""):
    return os.environ.get(name, default)


SECRET_KEY = env("DJANGO_SECRET_KEY", "dev-only-nht-pc-secret-key-change-me")
DEBUG = env("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = [h.strip() for h in env("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",") if h.strip()]

INSTALLED_APPS = ["shop"]

MIDDLEWARE = [
    "shop.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "nht_backend.urls"
WSGI_APPLICATION = "nht_backend.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": env("DB_NAME", "nht_pc"),
        "USER": env("DB_USER", "root"),
        "PASSWORD": env("DB_PASSWORD", ""),
        "HOST": env("DB_HOST", "127.0.0.1"),
        "PORT": env("DB_PORT", "3306"),
        "OPTIONS": {"charset": "utf8mb4"},
        "CONN_MAX_AGE": 60,
    }
}

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

LANGUAGE_CODE = "vi"
TIME_ZONE = "Asia/Ho_Chi_Minh"
USE_I18N = False
USE_TZ = False  # các cột TIMESTAMP/DATETIME trong script SQL lưu giờ địa phương

APPEND_SLASH = False

TOKEN_TTL = int(env("TOKEN_TTL", "43200"))
CORS_ALLOWED_ORIGINS = [o.strip() for o in env("CORS_ALLOWED_ORIGINS", "*").split(",") if o.strip()]

SERVE_FRONTEND = env("SERVE_FRONTEND", "1") == "1"
FRONTEND_DIR = (BASE_DIR / env("FRONTEND_DIR", "../frontend")).resolve()

# Thuật toán băm mật khẩu: giữ mặc định của Django (PBKDF2) đúng như báo cáo NFR-S01.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {"shop": {"handlers": ["console"], "level": "INFO"}},
}
