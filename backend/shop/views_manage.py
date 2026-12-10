"""Cổng Nhân viên (staff.html) và Quản trị (admin.html): đơn hàng, kho Serial/IMEI, bảo hành,
sản phẩm, danh mục, khách hàng, phân quyền, khuyến mãi, báo cáo."""
import re
from datetime import datetime
from decimal import Decimal

from django.contrib.auth.hashers import make_password
from django.db import transaction
from django.db.models import Count, F, Q, Sum
from django.db.models.functions import TruncMonth

from . import services
from .api import (PERM_FIELDS, ApiError, add_months, clean_phone, endpoint, get_perms, iso, money, paginate, require,
                  respond, to_int, valid_email, valid_name)
from .models import (Category, Order, OrderItem, Product, ProductImage, ProductSpec, SerialItem, StaffPermission,
                     SupportTicket, User, Voucher)
from .serializers import (ORDER_STATUS_EN, TICKET_STATUS_EN, order_json, product_brief, product_detail, serial_json,
                          ticket_json, user_public, voucher_json)
from .views_catalog import filter_products, get_product_or_404

STAFF_ADMIN = ("Staff", "Admin")
ADMIN = ("Admin",)


# =====================================================================
# NHÂN VIÊN + ADMIN
# =====================================================================
@endpoint(("GET",), roles=STAFF_ADMIN)
def staff_overview(request):
    return respond({
        "pendingOrders": Order.objects.filter(status="Pending").count(),
        "shippingOrders": Order.objects.filter(status="Shipping").count(),
        "lowStock": Product.objects.filter(is_active=True, stock_quantity__lt=10).count(),
        "openTickets": SupportTicket.objects.exclude(status="Resolved").count(),
        "permissions": get_perms(request.account),
        "recentOrders": [order_json(o, False) for o in Order.objects.select_related("user", "voucher").order_by("-created_at")[:3]],
    })


# ---------- Đơn hàng (FR-S03, FR-A05) ----------
@endpoint(("GET",), roles=STAFF_ADMIN, perm="orders")
def manage_orders(request):
    qs = Order.objects.select_related("user", "voucher").prefetch_related("items__product").order_by("-created_at", "-order_id")
    status = request.GET.get("status")
    if status and status != "all":
        qs = qs.filter(status=ORDER_STATUS_EN.get(status, status))
    q = (request.GET.get("q") or "").strip()
    if q:
        qs = qs.filter(Q(order_code__icontains=q) | Q(recipient_name__icontains=q) | Q(recipient_phone__icontains=q.replace(" ", "")))
    rows, meta = paginate(request, qs, default_size=50, max_size=200)
    return respond({"items": [order_json(o) for o in rows], **meta})


@endpoint(("GET",), roles=STAFF_ADMIN, perm="orders")
def manage_order_detail(request, code):
    o = Order.objects.select_related("user", "voucher").prefetch_related("items__product").filter(order_code=services.find_order(code)).first()
    if not o:
        raise ApiError("Không tìm thấy đơn hàng.", 404, "not_found")
    data = order_json(o)
    serials = SerialItem.objects.filter(order_item__order=o).select_related("product")
    data["serials"] = [{**serial_json(s), "product": s.product.slug} for s in serials]
    return respond(data)


@endpoint(("PATCH", "PUT", "POST"), roles=STAFF_ADMIN, perm="orders")
def manage_order_status(request, code):
    raw = str(request.data.get("status") or "").strip()
    new_status = ORDER_STATUS_EN.get(raw, raw)
    if new_status not in ("Pending", "Shipping", "Completed", "Cancelled"):
        raise ApiError("Trạng thái đơn hàng không hợp lệ.", 400, "validation_error", {"status": "Không hợp lệ"})
    order = services.change_order_status(services.find_order(code), new_status)
    order = Order.objects.select_related("user", "voucher").prefetch_related("items__product").get(pk=order.pk)
    return respond(order_json(order))


# ---------- Kho: tồn kho, giá, Serial/IMEI (FR-S04, S05) ----------
@endpoint(("GET",), roles=STAFF_ADMIN, perm="stock")
def manage_inventory(request):
    base = Product.objects.filter(is_active=True)
    qs = filter_products(request.GET, base)
    rows, meta = paginate(request, qs, default_size=50, max_size=200)
    tracked = set(SerialItem.objects.filter(product__in=rows).values_list("product_id", flat=True))
    items = []
    for p in rows:
        d = product_brief(p)
        d["specs"] = p.short_specs
        d["lowStock"] = p.stock_quantity < 10
        d["serialTracked"] = p.product_id in tracked
        items.append(d)
    return respond({"items": items, **meta})


@endpoint(("PATCH", "PUT"), roles=STAFF_ADMIN, perm="stock")
def manage_stock(request, slug):
    p = get_product_or_404(slug)
    stock = to_int(request.data.get("stock"), "stock", 0)
    p.stock_quantity = stock
    p.save(update_fields=["stock_quantity"])
    return respond(product_brief(p))


@endpoint(("PATCH", "PUT"), roles=STAFF_ADMIN, perm="editPrice")
def manage_price(request, slug):
    p = get_product_or_404(slug)
    price = to_int(request.data.get("price"), "price", 1)
    p.price = Decimal(price)
    p.save(update_fields=["price"])
    return respond(product_brief(p))


def build_serials(prefix, start, end):
    require(1 <= start <= end, "from", 'Dải số không hợp lệ ("Từ số" >= 1 và "Đến số" >= "Từ số").')
    require(end - start + 1 <= 500, "to", "Mỗi lần nhập dải ID tối đa 500 mã.")
    return [f"{prefix}{n:03d}" for n in range(start, end + 1)]


SERIAL_RE = re.compile(r"^[A-Za-z0-9_\-]{2,100}$")


def import_serials(product, numbers):
    """Nhập kho: thêm serial In_Stock và cộng tồn kho. Serial không được trùng (BR-03)."""
    numbers = list(dict.fromkeys(n.strip().upper() for n in numbers))
    for n in numbers:
        require(bool(SERIAL_RE.match(n)), "serial", f'Mã "{n}" chỉ được chứa chữ, số, "-" hoặc "_" (2–100 ký tự).')
    existing = {s.serial_number: s for s in SerialItem.objects.filter(serial_number__in=numbers)}
    foreign = [n for n, s in existing.items() if s.product_id != product.product_id]
    if foreign:
        raise ApiError(f"Mã Serial/IMEI đã thuộc sản phẩm khác: {', '.join(foreign[:5])}.", 409, "serial_conflict")
    fresh = [n for n in numbers if n not in existing]
    with transaction.atomic():
        now = datetime.now()
        SerialItem.objects.bulk_create([SerialItem(product=product, serial_number=n, status="In_Stock", import_date=now) for n in fresh])
        Product.objects.filter(pk=product.pk).update(stock_quantity=F("stock_quantity") + len(fresh))
    return fresh, [n for n in numbers if n in existing]


@endpoint(("GET", "POST"), roles=STAFF_ADMIN, perm="stock")
def product_serials(request, slug):
    p = get_product_or_404(slug, active_only=False)
    if request.method == "GET":
        qs = SerialItem.objects.filter(product=p).order_by("serial_id")
        q = (request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(serial_number__icontains=q)
        status = request.GET.get("status")
        if status:
            qs = qs.filter(status=status)
        rows, meta = paginate(request, qs, default_size=100, max_size=500)
        return respond({"product": p.slug, "inStock": SerialItem.objects.filter(product=p, status="In_Stock").count(),
                        "items": [serial_json(s) for s in rows], **meta})
    d = request.data
    if d.get("serial"):
        numbers = [str(d["serial"])]
    else:
        prefix = str(d.get("prefix") or f"{p.product_code}-").strip().upper()
        numbers = build_serials(prefix, to_int(d.get("from"), "from", 1), to_int(d.get("to"), "to", 1))
    added, skipped = import_serials(p, numbers)
    p.refresh_from_db()
    return respond({"added": len(added), "skipped": skipped, "stock": p.stock_quantity}, 201)


@endpoint(("DELETE",), roles=STAFF_ADMIN, perm="stock")
def serial_delete(request, serial):
    s = SerialItem.objects.filter(serial_number__iexact=serial).select_related("product").first()
    if not s:
        raise ApiError("Không tìm thấy mã Serial/IMEI.", 404, "not_found")
    if s.status != "In_Stock" or s.order_item_id:
        raise ApiError("Chỉ xóa được mã còn trong kho (chưa xuất bán).", 409, "serial_in_use")
    with transaction.atomic():
        Product.objects.filter(pk=s.product_id, stock_quantity__gt=0).update(stock_quantity=F("stock_quantity") - 1)
        s.delete()
    return respond()


# ---------- Bảo hành & CSKH (FR-S06) ----------
@endpoint(("GET",), roles=STAFF_ADMIN, perm="support")
def manage_tickets(request):
    qs = SupportTicket.objects.select_related("serial", "staff").order_by("-created_at")
    status = request.GET.get("status")
    if status and status != "all":
        qs = qs.filter(status=TICKET_STATUS_EN.get(status, status))
    rows, meta = paginate(request, qs, default_size=50, max_size=200)
    return respond({"items": [ticket_json(t) for t in rows], **meta})


@endpoint(("PATCH", "PUT"), roles=STAFF_ADMIN, perm="support")
def manage_ticket_update(request, code):
    code = code if code.startswith("#") else "#" + code
    t = SupportTicket.objects.filter(ticket_code=code).first()
    if not t:
        raise ApiError("Không tìm thấy phiếu.", 404, "not_found")
    d = request.data
    if "status" in d:
        status = TICKET_STATUS_EN.get(d["status"], d["status"])
        require(status in ("Received", "Processing", "Resolved"), "status", "Trạng thái phiếu không hợp lệ.")
        t.status = status
        t.resolved_at = datetime.now() if status == "Resolved" else None
    if "resolutionNotes" in d:
        t.resolution_notes = str(d["resolutionNotes"] or "")[:2000]
    t.staff = request.account
    t.save()
    return respond(ticket_json(t))


# =====================================================================
# QUẢN TRỊ VIÊN
# =====================================================================
def _month_start(d, back=0):
    y, m = d.year, d.month - back
    while m <= 0:
        y, m = y - 1, m + 12
    return d.replace(year=y, month=m, day=1, hour=0, minute=0, second=0, microsecond=0)


def _revenue_by_month(months, statuses=("Completed",)):
    now = datetime.now()
    start = _month_start(now, months - 1)
    rows = (Order.objects.filter(status__in=statuses, created_at__gte=start)
            .annotate(m=TruncMonth("created_at")).values("m").annotate(revenue=Sum("final_amount"), orders=Count("order_id")))
    data = {(r["m"].year, r["m"].month): r for r in rows}
    out = []
    for i in range(months - 1, -1, -1):
        ms = _month_start(now, i)
        r = data.get((ms.year, ms.month))
        out.append({"month": f"T{ms.month}", "year": ms.year, "revenue": money(r["revenue"]) if r else 0, "orders": r["orders"] if r else 0})
    return out


@endpoint(("GET",), roles=ADMIN)
def admin_dashboard(request):
    series = _revenue_by_month(6)
    this_month = _month_start(datetime.now())
    month_orders = Order.objects.filter(created_at__gte=this_month)
    return respond({
        "revenueMonth": series[-1]["revenue"],
        "ordersMonth": month_orders.count(),
        "pendingOrders": Order.objects.filter(status="Pending").count(),
        "activeProducts": Product.objects.filter(is_active=True).count(),
        "customers": User.objects.filter(role="Customer").count(),
        "revenueSeries": series,
        "recentOrders": [order_json(o, False) for o in Order.objects.select_related("user", "voucher").order_by("-created_at")[:4]],
    })


@endpoint(("GET",), roles=ADMIN)
def admin_reports(request):
    """FR-A09: doanh thu, số đơn, sản phẩm bán chạy theo thời gian."""
    months = min(24, max(1, to_int(request.GET.get("months"), "months", 1, 6)))
    include = ("Pending", "Shipping", "Completed") if request.GET.get("include") == "all" else ("Completed",)
    top = (OrderItem.objects.filter(order__status__in=include, product__isnull=False)
           .values("product__slug", "product__name").annotate(sold=Sum("quantity"), revenue=Sum(F("quantity") * F("price_at_purchase")))
           .order_by("-sold")[:10])
    by_status = {ORDER_STATUS_EN_REV(r["status"]): r["n"] for r in Order.objects.values("status").annotate(n=Count("order_id"))}
    return respond({
        "series": _revenue_by_month(months, include),
        "topProducts": [{"id": r["product__slug"], "name": r["product__name"], "sold": r["sold"], "revenue": money(r["revenue"])} for r in top],
        "ordersByStatus": by_status,
    })


def ORDER_STATUS_EN_REV(code):
    from .serializers import ORDER_STATUS_VN
    return ORDER_STATUS_VN.get(code, code)


# ---------- Sản phẩm (FR-A03) ----------
COMPONENT_TYPES = ("PC", "CPU", "Mainboard", "RAM", "VGA", "SSD", "PSU", "Cooler", "Case", "Monitor", "Gear", "Other")
CODE_RE = re.compile(r"^[A-Z0-9_\-]{2,50}$")


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _apply_product_fields(p, d, creating):
    def pick(key, default=None):
        return d[key] if key in d else default

    if creating or "name" in d:
        name = str(pick("name", "")).strip()
        require(len(name) >= 3, "name", "Tên sản phẩm phải có ít nhất 3 ký tự.")
        p.name = name[:255]
    if "price" in d or creating:
        price = to_int(d.get("price"), "price", 1)
        p.price = Decimal(price)
    if "oldPrice" in d:
        p.old_price = Decimal(to_int(d["oldPrice"], "oldPrice", 0)) if d["oldPrice"] else None
    if "stock" in d or creating:
        p.stock_quantity = to_int(d.get("stock"), "stock", 0, 0)
    if "warrantyMonths" in d:
        p.warranty_months = to_int(d["warrantyMonths"], "warrantyMonths", 0)
    if "componentType" in d or creating:
        ct = d.get("componentType") or "Other"
        require(ct in COMPONENT_TYPES, "componentType", "Loại linh kiện không hợp lệ.")
        p.component_type = ct
    if "categoryCode" in d or creating:
        code = d.get("categoryCode")
        if code:
            cat = Category.objects.filter(category_code=code).first()
            require(cat is not None, "categoryCode", "Danh mục không tồn tại.")
            p.category = cat
    simple = {"badge": "badge", "shortSpecs": "short_specs", "desc": "description", "img": "image_url", "socket": "socket",
              "ramType": "ram_type", "formFactor": "form_factor", "supportedFormFactors": "supported_form_factors"}
    for key, col in simple.items():
        if key in d:
            setattr(p, col, (str(d[key]).strip() or None) if d[key] is not None else None)
    for key, col in {"busSpeed": "bus_speed", "maxBus": "max_bus", "tdp": "tdp", "psuWattage": "psu_wattage"}.items():
        if key in d:
            setattr(p, col, to_int(d[key], key, 0) if d[key] not in (None, "") else None)
    if "isActive" in d:
        p.is_active = bool(d["isActive"])


def _replace_children(p, d):
    if isinstance(d.get("specs"), list):
        ProductSpec.objects.filter(product=p).delete()
        for i, row in enumerate(d["specs"], 1):
            if isinstance(row, (list, tuple)) and len(row) == 2:
                ProductSpec.objects.create(product=p, spec_name=str(row[0])[:100], spec_value=str(row[1])[:255], sort_order=i)
    if isinstance(d.get("gallery"), list):
        ProductImage.objects.filter(product=p).delete()
        for i, url in enumerate(d["gallery"], 1):
            if url:
                ProductImage.objects.create(product=p, image_url=str(url)[:500], sort_order=i)


@endpoint(("GET", "POST"), roles=ADMIN)
def admin_products(request):
    if request.method == "GET":
        base = Product.objects.all() if request.GET.get("include_inactive") == "1" else Product.objects.filter(is_active=True)
        rows, meta = paginate(request, filter_products(request.GET, base), default_size=50, max_size=200)
        counts = dict(SerialItem.objects.filter(product__in=rows).values_list("product_id").annotate(n=Count("serial_id")))
        return respond({"items": [{**product_brief(p), "specs": p.short_specs, "serialCount": counts.get(p.product_id, 0)} for p in rows], **meta})

    d = request.data
    code = str(d.get("code") or "").strip().upper()
    require(bool(CODE_RE.match(code)), "code", "Mã sản phẩm phải từ 2–50 ký tự chữ/số/gạch ngang (VD: NTH05, VGA-4070).")
    slug = (str(d.get("id") or d.get("slug") or "").strip().lower()) or slugify(code)
    require(bool(re.fullmatch(r"[a-z0-9\-]{2,100}", slug)), "id", "Slug chỉ gồm chữ thường, số và gạch ngang.")
    if Product.objects.filter(Q(product_code=code) | Q(slug=slug)).exists():
        raise ApiError("Mã sản phẩm hoặc slug đã tồn tại.", 409, "conflict", {"code": "Đã tồn tại"})
    require(bool(str(d.get("shortSpecs") or "").strip()) , "shortSpecs", "Vui lòng nhập cấu hình / thông số chính.")

    p = Product(product_code=code, slug=slug, created_at=datetime.now(), image_url="image/pcgaming.jpg")
    with transaction.atomic():
        _apply_product_fields(p, d, creating=True)
        p.save()
        _replace_children(p, d)
        serial_spec = d.get("serials")
        if isinstance(serial_spec, dict):  # nhập dải ID khi tạo mới (admin.html)
            prefix = str(serial_spec.get("prefix") or f"{code}-").strip().upper()
            nums = build_serials(prefix, to_int(serial_spec.get("from"), "from", 1, 1), to_int(serial_spec.get("to"), "to", 1))
            Product.objects.filter(pk=p.pk).update(stock_quantity=0)
            p.stock_quantity = 0
            import_serials(p, nums)
        elif d.get("serialId"):
            Product.objects.filter(pk=p.pk).update(stock_quantity=0)
            p.stock_quantity = 0
            import_serials(p, [str(d["serialId"])])
    p.refresh_from_db()
    return respond(product_detail(p), 201)


@endpoint(("GET", "PUT", "PATCH", "DELETE"), roles=ADMIN)
def admin_product(request, slug):
    p = get_product_or_404(slug, active_only=False)
    if request.method == "GET":
        return respond(product_detail(p))
    if request.method == "DELETE":
        # Xóa mềm để không làm mất lịch sử đơn hàng / bảo hành
        p.is_active = False
        p.save(update_fields=["is_active"])
        return respond()
    with transaction.atomic():
        _apply_product_fields(p, request.data, creating=False)
        p.save()
        _replace_children(p, request.data)
    return respond(product_detail(p))


# ---------- Danh mục (FR-A04) ----------
def _cat_json(c):
    return {"id": c.category_id, "code": c.category_code, "name": c.name, "description": c.description,
            "parent": c.parent.category_code if c.parent else None}


@endpoint(("GET", "POST"), roles=ADMIN)
def admin_categories(request):
    if request.method == "GET":
        cats = Category.objects.select_related("parent").order_by("category_id")
        counts = dict(Product.objects.filter(is_active=True).values_list("category_id").annotate(n=Count("product_id")))
        return respond({"items": [{**_cat_json(c), "productCount": counts.get(c.category_id, 0)} for c in cats]})
    d = request.data
    name = str(d.get("name") or "").strip()
    require(len(name) >= 2, "name", "Tên danh mục phải có ít nhất 2 ký tự.")
    if Category.objects.filter(name__iexact=name).exists():
        raise ApiError("Tên danh mục này đã tồn tại.", 409, "conflict", {"name": "Đã tồn tại"})
    parent = None
    if d.get("parent"):
        parent = Category.objects.filter(category_code=d["parent"]).first()
        require(parent is not None, "parent", "Danh mục cha không tồn tại.")
    code = str(d.get("code") or "").strip()
    if not code:
        code = f"DM{Category.objects.filter(parent__isnull=True).count() + 1:02d}" if not parent else slugify(name)
    if Category.objects.filter(category_code=code).exists():
        raise ApiError("Mã danh mục đã tồn tại.", 409, "conflict", {"code": "Đã tồn tại"})
    c = Category.objects.create(category_code=code[:30], name=name[:100], parent=parent,
                                description=str(d.get("description") or d.get("desc") or "Danh mục sản phẩm mới"))
    return respond(_cat_json(c), 201)


@endpoint(("PUT", "PATCH", "DELETE"), roles=ADMIN)
def admin_category(request, code):
    c = Category.objects.filter(category_code=code).first()
    if not c:
        raise ApiError("Không tìm thấy danh mục.", 404, "not_found")
    if request.method == "DELETE":
        if Product.objects.filter(Q(category=c) | Q(category__parent=c)).exists():
            raise ApiError("Danh mục còn sản phẩm, hãy chuyển sản phẩm sang danh mục khác trước khi xóa.", 409, "category_in_use")
        c.delete()  # danh mục con tự xóa theo ON DELETE CASCADE
        return respond()
    d = request.data
    if "name" in d:
        name = str(d["name"]).strip()
        require(len(name) >= 2, "name", "Tên danh mục phải có ít nhất 2 ký tự.")
        c.name = name[:100]
    if "description" in d:
        c.description = str(d["description"] or "")
    c.save()
    return respond(_cat_json(c))


# ---------- Khách hàng (FR-A06) ----------
@endpoint(("GET",), roles=ADMIN)
def admin_customers(request):
    qs = User.objects.filter(role="Customer").annotate(order_count=Count("orders")).order_by("user_id")
    q = (request.GET.get("q") or "").strip()
    if q:
        qs = qs.filter(Q(full_name__icontains=q) | Q(email__icontains=q) | Q(phone__icontains=q) | Q(user_code__icontains=q))
    rows, meta = paginate(request, qs, default_size=50, max_size=200)
    return respond({"items": [{**user_public(u), "orders": u.order_count} for u in rows], **meta})


@endpoint(("PATCH", "PUT"), roles=ADMIN)
def admin_user_active(request, user_code):
    u = User.objects.filter(user_code=user_code).exclude(role="Admin").first()
    if not u:
        raise ApiError("Không tìm thấy tài khoản.", 404, "not_found")
    u.is_active = bool(request.data.get("active", not u.is_active))
    u.save(update_fields=["is_active"])
    return respond(user_public(u))


# ---------- Nhân viên & phân quyền (FR-A07) ----------
def _staff_json(u):
    return user_public(u, get_perms(u))


def _perm_update(user, data):
    row = StaffPermission.objects.filter(pk=user.pk).first() or StaffPermission.objects.create(user=user)
    for key, col in PERM_FIELDS.items():
        if key in data:
            setattr(row, col, bool(data[key]))
    row.save()


@endpoint(("GET", "POST"), roles=ADMIN)
def admin_staff(request):
    if request.method == "GET":
        return respond({"items": [_staff_json(u) for u in User.objects.filter(role="Staff").order_by("user_id")]})
    d = request.data
    code = str(d.get("code") or "").strip().upper()
    name, email = str(d.get("name") or "").strip(), str(d.get("email") or "").strip()
    dept, password = str(d.get("department") or "Bán hàng & Đơn hàng").strip(), str(d.get("password") or "")
    require(bool(re.fullmatch(r"NV\d{3,}", code)), "code", 'Mã nhân viên phải theo định dạng "NV" + ít nhất 3 chữ số (VD: NV002).')
    require(valid_name(name), "name", "Vui lòng nhập họ và tên hợp lệ (ít nhất 2 ký tự).")
    require(valid_email(email), "email", "Email nhân viên không đúng định dạng (VD: nvb@nthpc.vn).")
    require(len(password) >= 6, "password", "Mật khẩu phải có ít nhất 6 ký tự.")
    if User.objects.filter(user_code=code).exists():
        raise ApiError(f'Mã nhân viên "{code}" đã tồn tại.', 409, "conflict", {"code": "Đã tồn tại"})
    if User.objects.filter(email__iexact=email).exists():
        raise ApiError(f'Email "{email}" đã được sử dụng.', 409, "conflict", {"email": "Đã tồn tại"})
    with transaction.atomic():
        u = User.objects.create(user_code=code, full_name=name, email=email, department=dept, role="Staff",
                                password_hash=make_password(password), is_active=True)
        StaffPermission.objects.create(user=u)
    return respond(_staff_json(u), 201)


@endpoint(("PATCH", "PUT", "DELETE"), roles=ADMIN)
def admin_staff_item(request, user_code):
    u = User.objects.filter(user_code=user_code, role="Staff").first()
    if not u:
        raise ApiError("Không tìm thấy nhân viên.", 404, "not_found")
    if request.method == "DELETE":
        if u.user_code == "NV001":
            raise ApiError("Không thể xóa tài khoản nhân viên mặc định NV001.", 403, "forbidden")
        u.delete()
        return respond()
    d = request.data
    if "active" in d:
        u.is_active = bool(d["active"])
    if "department" in d:
        u.department = str(d["department"])[:100]
    if d.get("password"):
        require(len(str(d["password"])) >= 6, "password", "Mật khẩu phải có ít nhất 6 ký tự.")
        u.password_hash = make_password(str(d["password"]))
    u.save()
    if isinstance(d.get("permissions"), dict):
        _perm_update(u, d["permissions"])
    return respond(_staff_json(u))


@endpoint(("GET", "PUT"), roles=ADMIN)
def admin_staff_permissions(request):
    """Áp dụng chung một bộ quyền cho TOÀN BỘ nhân viên (khớp tab 'Phân quyền Nhân viên' trong admin.html)."""
    staff = list(User.objects.filter(role="Staff"))
    if request.method == "PUT":
        with transaction.atomic():
            for u in staff:
                _perm_update(u, request.data)
    perms = get_perms(staff[0]) if staff else {k: True for k in PERM_FIELDS}
    return respond({"permissions": perms, "staffCount": len(staff)})


# ---------- Khuyến mãi (FR-A08) ----------
def _voucher_apply(v, d, creating):
    if creating or "code" in d:
        code = str(d.get("code") or "").strip().upper()
        require(bool(re.fullmatch(r"[A-Z0-9_\-]{3,50}", code)), "code", "Mã giảm giá gồm 3–50 ký tự chữ/số/gạch.")
        v.code = code
    if creating or "discountType" in d:
        t = d.get("discountType") or "Amount"
        require(t in ("Percent", "Amount"), "discountType", "Loại giảm giá phải là Percent hoặc Amount.")
        v.discount_type = t
    if creating or "discountValue" in d:
        val = to_int(d.get("discountValue"), "discountValue", 1)
        require(v.discount_type != "Percent" or val <= 100, "discountValue", "Giảm theo % không được vượt quá 100.")
        v.discount_value = Decimal(val)
    if "maxDiscountAmount" in d:
        v.max_discount_amount = Decimal(to_int(d["maxDiscountAmount"], "maxDiscountAmount", 0)) if d["maxDiscountAmount"] else None
    if "minOrderValue" in d:
        v.min_order_value = Decimal(to_int(d["minOrderValue"], "minOrderValue", 0, 0))
    if "quantity" in d:
        v.quantity = to_int(d["quantity"], "quantity", 0)
    if "expiryDate" in d:
        try:
            v.expiry_date = datetime.fromisoformat(str(d["expiryDate"]).replace("Z", "")) if d["expiryDate"] else None
        except ValueError:
            raise ApiError("Ngày hết hạn không hợp lệ (định dạng YYYY-MM-DD hoặc YYYY-MM-DDTHH:MM:SS).", 400, "validation_error")
    if "active" in d:
        v.is_active = bool(d["active"])


@endpoint(("GET", "POST"), roles=ADMIN)
def admin_vouchers(request):
    if request.method == "GET":
        return respond({"items": [voucher_json(v) for v in Voucher.objects.order_by("-voucher_id")]})
    v = Voucher(quantity=1, min_order_value=0, is_active=True)
    _voucher_apply(v, request.data, True)
    if Voucher.objects.filter(code__iexact=v.code).exists():
        raise ApiError("Mã giảm giá đã tồn tại.", 409, "conflict", {"code": "Đã tồn tại"})
    v.save()
    return respond(voucher_json(v), 201)


@endpoint(("PUT", "PATCH", "DELETE"), roles=ADMIN)
def admin_voucher(request, voucher_id):
    v = Voucher.objects.filter(pk=voucher_id).first()
    if not v:
        raise ApiError("Không tìm thấy mã giảm giá.", 404, "not_found")
    if request.method == "DELETE":
        if Order.objects.filter(voucher=v).exists():  # đã dùng: chỉ vô hiệu hóa để giữ lịch sử
            v.is_active = False
            v.save(update_fields=["is_active"])
        else:
            v.delete()
        return respond()
    _voucher_apply(v, request.data, False)
    v.save()
    return respond(voucher_json(v))
