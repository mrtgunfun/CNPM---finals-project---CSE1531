"""Đăng ký / đăng nhập / hồ sơ cá nhân (FR-G08, FR-G09, FR-C01, FR-C05, FR-S01, FR-A01)."""
from django.contrib.auth.hashers import check_password, make_password
from django.db import transaction
from django.db.models import Q

from .api import (ApiError, clean_phone, endpoint, get_perms, issue_token, require, respond, valid_email,
                  valid_name, valid_phone)
from .models import User
from .serializers import user_public


def _payload(user):
    perms = get_perms(user) if user.role == "Staff" else None
    return {"token": issue_token(user), "user": user_public(user, perms)}


def _next_customer_code():
    last = 0
    for code in User.objects.filter(user_code__startswith="KH").values_list("user_code", flat=True):
        digits = "".join(ch for ch in code[2:] if ch.isdigit())
        if digits:
            last = max(last, int(digits))
    return f"KH{last + 1:02d}"


def _check_unique(email=None, phone=None, exclude=None):
    if email:
        qs = User.objects.filter(email__iexact=email)
        if exclude:
            qs = qs.exclude(pk=exclude.pk)
        if qs.exists():
            raise ApiError("Email này đã được đăng ký tài khoản. Vui lòng đăng nhập!", 409, "email_taken", {"email": "Email đã tồn tại"})
    if phone:
        qs = User.objects.filter(phone=phone)
        if exclude:
            qs = qs.exclude(pk=exclude.pk)
        if qs.exists():
            raise ApiError("Số điện thoại này đã được liên kết với một tài khoản khác.", 409, "phone_taken", {"phone": "Số điện thoại đã tồn tại"})


@endpoint(("POST",))
def register(request):
    d = request.data
    name = str(d.get("name") or d.get("fullName") or "").strip()
    email = str(d.get("email") or "").strip()
    phone = clean_phone(d.get("phone"))
    address = str(d.get("address") or "").strip() or "Hà Nội"
    password = str(d.get("password") or "")
    confirm = d.get("confirmPassword", password)
    require(valid_name(name), "name", "Vui lòng nhập họ và tên hợp lệ (ít nhất 2 ký tự).")
    require(valid_email(email), "email", "Địa chỉ Email không đúng định dạng (VD: tenban@gmail.com).")
    require(valid_phone(phone), "phone", "Số điện thoại phải bắt đầu bằng số 0 và gồm 10–11 chữ số.")
    require(len(password) >= 6, "password", "Mật khẩu phải có ít nhất 6 ký tự.")
    require(password == confirm, "confirmPassword", "Mật khẩu nhập lại không khớp.")
    _check_unique(email, phone)
    with transaction.atomic():
        user = User.objects.create(
            user_code=_next_customer_code(), full_name=name, email=email, phone=phone, address=address[:255],
            password_hash=make_password(password), role="Customer", is_active=True,
        )
    return respond(_payload(user), 201)


ROLE_MAP = {"customer": "Customer", "staff": "Staff", "admin": "Admin"}


@endpoint(("POST",))
def login(request):
    d = request.data
    account = str(d.get("account") or d.get("email") or "").strip()
    password = str(d.get("password") or "")
    portal = ROLE_MAP.get(str(d.get("role") or "customer").lower())
    if not portal:
        raise ApiError("Vai trò đăng nhập không hợp lệ.", 400, "validation_error")
    require(bool(account), "account", "Vui lòng nhập Email hoặc Số điện thoại.")
    require(len(password) >= 6, "password", "Mật khẩu phải có ít nhất 6 ký tự.")

    if portal == "Customer":
        cond = Q(email__iexact=account) | Q(phone=clean_phone(account))
    elif portal == "Staff":
        cond = Q(email__iexact=account) | Q(user_code__iexact=account)
    else:
        cond = Q(email__iexact=account)
    user = User.objects.filter(cond, role=portal).first()
    if not user or not check_password(password, user.password_hash):
        raise ApiError("Tài khoản hoặc mật khẩu không chính xác!", 401, "invalid_credentials")
    if not user.is_active:
        raise ApiError("Tài khoản của bạn hiện đang tạm khóa. Vui lòng liên hệ CSKH NTH PC.", 403, "account_locked")
    return respond(_payload(user))


@endpoint(("GET", "PUT", "PATCH"), auth=True)
def me(request):
    user = request.account
    if request.method == "GET":
        return respond({"user": user_public(user, get_perms(user) if user.role == "Staff" else None)})

    d = request.data
    name = str(d.get("name", user.full_name)).strip()
    email = str(d.get("email", user.email)).strip()
    phone = clean_phone(d.get("phone", user.phone)) if user.role == "Customer" else user.phone
    address = str(d.get("address", user.address or "")).strip()
    require(valid_name(name), "name", "Vui lòng nhập họ và tên hợp lệ (ít nhất 2 ký tự).")
    require(valid_email(email), "email", "Địa chỉ Email không đúng định dạng.")
    if user.role == "Customer":
        require(valid_phone(phone), "phone", "Số điện thoại phải bắt đầu bằng số 0 và gồm 10–11 chữ số.")
    _check_unique(email, phone if user.role == "Customer" else None, exclude=user)
    user.full_name, user.email, user.phone, user.address = name, email, phone, address[:255]
    user.save(update_fields=["full_name", "email", "phone", "address"])
    return respond({"user": user_public(user, get_perms(user) if user.role == "Staff" else None)})


@endpoint(("POST",), auth=True)
def change_password(request):
    d = request.data
    old, new = str(d.get("oldPassword") or ""), str(d.get("newPassword") or "")
    if not check_password(old, request.account.password_hash):
        raise ApiError("Mật khẩu hiện tại không đúng.", 400, "invalid_credentials", {"oldPassword": "Sai mật khẩu"})
    require(len(new) >= 6, "newPassword", "Mật khẩu mới phải có ít nhất 6 ký tự.")
    request.account.password_hash = make_password(new)
    request.account.save(update_fields=["password_hash"])
    return respond(_payload(request.account))  # token mới; token cũ tự mất hiệu lực


@endpoint(("POST",))
def logout(request):
    # Token không lưu ở server; frontend chỉ cần xóa token trong sessionStorage.
    return respond({"ok": True})
