"""Hạ tầng API: định dạng lỗi, token đăng nhập, phân quyền (RBAC), kiểm tra dữ liệu."""
import functools
import json
import logging
import re
from datetime import datetime
from decimal import Decimal

from django.conf import settings
from django.core import signing
from django.db import IntegrityError
from django.http import JsonResponse

from .models import StaffPermission, User

log = logging.getLogger("shop")
TOKEN_SALT = "nthpc.auth.v1"

PERM_FIELDS = {
    "orders": "can_process_orders",
    "stock": "can_manage_stock",
    "support": "can_handle_support",
    "editPrice": "can_edit_price",
}


class ApiError(Exception):
    def __init__(self, message, status=400, code="bad_request", fields=None):
        super().__init__(message)
        self.message, self.status, self.code, self.fields = message, status, code, fields


def respond(data=None, status=200):
    return JsonResponse(
        {"ok": True} if data is None else data,
        status=status,
        safe=False,
        json_dumps_params={"ensure_ascii": False},
    )


def fail(err):
    body = {"error": err.message, "code": err.code}
    if err.fields:
        body["fields"] = err.fields
    return JsonResponse(body, status=err.status, json_dumps_params={"ensure_ascii": False})


# ---------- Token ----------
def issue_token(user):
    return signing.dumps({"uid": user.user_id, "fp": user.password_hash[-12:]}, salt=TOKEN_SALT)


def _user_from_token(token):
    try:
        payload = signing.loads(token, salt=TOKEN_SALT, max_age=settings.TOKEN_TTL)
    except signing.BadSignature:
        return None
    user = User.objects.filter(pk=payload.get("uid")).first()
    # Đổi mật khẩu => token cũ mất hiệu lực; tài khoản bị khóa => không dùng được (NFR-S05)
    if not user or not user.is_active or user.password_hash[-12:] != payload.get("fp"):
        return None
    return user


def authenticate(request):
    header = request.headers.get("Authorization", "")
    if header.lower().startswith("bearer "):
        return _user_from_token(header[7:].strip())
    return None


def get_perms(user):
    """Quyền của nhân viên; Admin luôn có đủ quyền. Thiếu dòng => tạo dòng mặc định."""
    if user.role == "Admin":
        return {k: True for k in PERM_FIELDS}
    row = StaffPermission.objects.filter(pk=user.pk).first()
    if row is None:
        row = StaffPermission.objects.create(user=user)
    return {k: bool(getattr(row, col)) for k, col in PERM_FIELDS.items()}


# ---------- Decorator ----------
def endpoint(methods=("GET",), auth=False, optional_auth=False, roles=None, perm=None):
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(request, *args, **kwargs):
            try:
                if request.method not in methods:
                    raise ApiError("Phương thức không được hỗ trợ.", 405, "method_not_allowed")
                request.data = _parse_body(request)
                request.account = None
                if auth or optional_auth or roles or perm:
                    request.account = authenticate(request)
                    if request.account is None and (auth or roles or perm):
                        raise ApiError("Vui lòng đăng nhập.", 401, "unauthorized")
                if roles and request.account.role not in roles:
                    raise ApiError("Bạn không có quyền thực hiện thao tác này.", 403, "forbidden")
                if perm and not get_perms(request.account).get(perm):
                    raise ApiError("Quản trị viên chưa cấp quyền này cho tài khoản của bạn.", 403, "permission_denied")
                return fn(request, *args, **kwargs)
            except ApiError as err:
                return fail(err)
            except IntegrityError as exc:
                log.warning("IntegrityError: %s", exc)
                return fail(ApiError("Dữ liệu bị trùng hoặc vi phạm ràng buộc.", 409, "conflict"))
            except Exception:  # noqa: BLE001
                log.exception("Lỗi không mong đợi")
                return fail(ApiError("Lỗi máy chủ nội bộ.", 500, "server_error"))

        return wrapper

    return decorator


def _parse_body(request):
    if request.method in ("GET", "DELETE", "OPTIONS") or not request.body:
        return {}
    is_json = "json" in (request.content_type or "")
    try:
        data = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        if is_json:
            raise ApiError("Nội dung gửi lên không phải JSON hợp lệ.", 400, "invalid_json")
        return {}  # POST không có thân JSON (vd. /cancel) => coi như rỗng
    if not isinstance(data, dict):
        raise ApiError("Nội dung JSON phải là một đối tượng.", 400, "invalid_json")
    return data


# ---------- Kiểm tra dữ liệu (NFR-S04) ----------
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$")


def clean_phone(value):
    s = re.sub(r"[\s.\-]", "", str(value or ""))
    if s.startswith("+84"):
        s = "0" + s[3:]
    return s


def valid_phone(value):
    return bool(re.fullmatch(r"0\d{9,10}", clean_phone(value)))


def valid_email(value):
    return bool(EMAIL_RE.match(str(value or "").strip()))


def valid_name(value):
    s = str(value or "").strip()
    return len(s) >= 2 and bool(re.search(r"[A-Za-zÀ-ỹ]", s))


def require(cond, field, message):
    if not cond:
        raise ApiError(message, 400, "validation_error", {field: message})


def to_int(value, field, minimum=None, default=None):
    if value in (None, ""):
        if default is not None:
            return default
        raise ApiError(f"Thiếu giá trị số nguyên cho '{field}'.", 400, "validation_error", {field: "Bắt buộc"})
    try:
        n = int(value)
    except (TypeError, ValueError):
        raise ApiError(f"'{field}' phải là số nguyên.", 400, "validation_error", {field: "Phải là số nguyên"})
    if minimum is not None and n < minimum:
        raise ApiError(f"'{field}' phải >= {minimum}.", 400, "validation_error", {field: f"Phải >= {minimum}"})
    return n


# ---------- Định dạng dữ liệu ----------
def money(value):
    if value is None:
        return None
    d = Decimal(value)
    return int(d) if d == d.to_integral_value() else float(d)


def vn_date(dt):
    return dt.strftime("%d/%m/%Y") if dt else None


def iso(dt):
    return dt.isoformat(sep=" ", timespec="seconds") if isinstance(dt, datetime) else (dt.isoformat() if dt else None)


def add_months(d, months):
    """Cộng tháng vào date/datetime, kẹp ngày cuối tháng (31/01 + 1 tháng = 28/02)."""
    import calendar

    y, m = divmod(d.month - 1 + months, 12)
    year, month = d.year + y, m + 1
    day = min(d.day, calendar.monthrange(year, month)[1])
    return d.replace(year=year, month=month, day=day)


def paginate(request, qs, default_size=12, max_size=100):
    page = max(1, to_int(request.GET.get("page"), "page", 1, 1))
    size = min(max_size, max(1, to_int(request.GET.get("page_size"), "page_size", 1, default_size)))
    total = qs.count()
    start = (page - 1) * size
    return list(qs[start:start + size]), {
        "total": total,
        "page": page,
        "pageSize": size,
        "totalPages": max(1, -(-total // size)),
    }
