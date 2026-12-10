"""Giỏ hàng, voucher, đặt hàng COD, đơn của tôi, bảo hành điện tử, Build PC, liên hệ.
(FR-G04..G07, G10, FR-C02..C06)"""
from datetime import date, datetime
from decimal import Decimal

from django.db import transaction
from django.db.models import Q

from . import compat, services
from .api import (ApiError, add_months, clean_phone, endpoint, iso, money, paginate, require, respond, to_int,
                  valid_email, valid_name, valid_phone)
from .models import BuildPC, BuildPCItem, Cart, CartItem, Order, OrderItem, Product, SerialItem, SupportTicket
from .serializers import ORDER_STATUS_EN, ORDER_STATUS_VN, order_json, product_brief, serial_json

CUSTOMER = ("Customer",)


# ---------- Voucher & báo giá ----------
@endpoint(("POST",))
def quote(request):
    """Tính tiền giỏ hàng theo giá trong DB. Body: {items:[{id,qty}], voucher?}"""
    return respond(services.quote(request.data.get("items"), request.data.get("voucher") or None))


@endpoint(("POST",))
def voucher_validate(request):
    code = str(request.data.get("code") or "").strip()
    require(bool(code), "code", "Vui lòng nhập mã giảm giá.")
    subtotal = Decimal(to_int(request.data.get("subtotal"), "subtotal", 0, 0))
    v = services.find_voucher(code)
    if v is None:
        raise ApiError("Mã giảm giá không hợp lệ (thử: KHUYENMAIPC).", 400, "voucher_invalid")
    discount = services.voucher_discount(v, subtotal)
    return respond({"code": v.code, "valid": True, "discount": int(discount), "type": v.discount_type, "value": money(v.discount_value)})


# ---------- Giỏ hàng lưu trên server (khách đã đăng nhập) ----------
def _cart_of(user):
    cart = Cart.objects.filter(user=user).first()
    return cart or Cart.objects.create(user=user)


def _cart_json(cart):
    rows = CartItem.objects.filter(cart=cart).select_related("product").order_by("cart_item_id")
    lines = [{"itemId": r.cart_item_id, "id": r.product.slug, "name": r.product.name, "img": r.product.image_url,
              "variant": r.variant, "qty": r.quantity, "price": money(r.product.price),
              "lineTotal": money(r.product.price * r.quantity), "stock": r.product.stock_quantity}
             for r in rows if r.product.is_active]
    subtotal = sum(l["lineTotal"] for l in lines)
    return {"items": lines, "totalQty": sum(l["qty"] for l in lines), "subtotal": subtotal}


@endpoint(("GET", "PUT", "DELETE"), roles=CUSTOMER)
def cart(request):
    c = _cart_of(request.account)
    if request.method == "PUT":  # thay toàn bộ giỏ (đồng bộ từ localStorage sau khi đăng nhập)
        items = services.normalize_items(request.data.get("items")) if request.data.get("items") else []
        products = services.load_products(items) if items else {}
        with transaction.atomic():
            CartItem.objects.filter(cart=c).delete()
            for it in items:
                CartItem.objects.create(cart=c, product=products[it["ref"]], variant=it["variant"], quantity=it["qty"])
    elif request.method == "DELETE":
        CartItem.objects.filter(cart=c).delete()
    return respond(_cart_json(c))


@endpoint(("POST",), roles=CUSTOMER)
def cart_add(request):
    item = services.normalize_items([request.data])[0]
    p = services.load_products([item])[item["ref"]]
    c = _cart_of(request.account)
    row = CartItem.objects.filter(cart=c, product=p, variant=item["variant"]).first()
    new_qty = (row.quantity if row else 0) + item["qty"]
    if new_qty > p.stock_quantity:
        raise ApiError(f"Sản phẩm này hiện chỉ còn tối đa {p.stock_quantity} sản phẩm trong kho!", 409, "out_of_stock")
    if row:
        row.quantity = new_qty
        row.save(update_fields=["quantity"])
    else:
        CartItem.objects.create(cart=c, product=p, variant=item["variant"], quantity=new_qty)
    return respond(_cart_json(c), 201)


@endpoint(("PATCH", "DELETE"), roles=CUSTOMER)
def cart_item(request, item_id):
    c = _cart_of(request.account)
    row = CartItem.objects.filter(cart=c, pk=item_id).select_related("product").first()
    if not row:
        raise ApiError("Không tìm thấy sản phẩm trong giỏ.", 404, "not_found")
    if request.method == "DELETE":
        row.delete()
    else:
        qty = max(1, to_int(request.data.get("qty"), "qty", 1))
        if qty > row.product.stock_quantity:
            raise ApiError(f"Sản phẩm này hiện chỉ còn tối đa {row.product.stock_quantity} sản phẩm trong kho!", 409, "out_of_stock")
        row.quantity = qty
        row.save(update_fields=["quantity"])
    return respond(_cart_json(c))


# ---------- Đặt hàng ----------
@endpoint(("POST",), optional_auth=True)
def orders(request):
    """POST /api/orders — khách vãng lai hoặc khách đã đăng nhập. Hỗ trợ COD / VietQR."""
    if request.account and request.account.role != "Customer":
        raise ApiError("Tài khoản nội bộ không thể đặt hàng.", 403, "forbidden")
    d = request.data
    r = d.get("recipient") if isinstance(d.get("recipient"), dict) else d
    acc = request.account
    name = str(r.get("name") or (acc.full_name if acc else "")).strip()
    phone = clean_phone(r.get("phone") or (acc.phone if acc else ""))
    email = str(r.get("email") or (acc.email if acc else "")).strip()
    district = str(r.get("district") or "").strip()
    address = str(r.get("address") or (acc.address if acc else "")).strip()
    require(valid_name(name), "name", "Vui lòng nhập họ và tên hợp lệ (ít nhất 2 ký tự).")
    require(valid_phone(phone), "phone", "Số điện thoại không đúng định dạng (10–11 số, bắt đầu bằng 0).")
    require(not email or valid_email(email), "email", "Email không đúng định dạng (VD: ten@gmail.com).")
    require(len(district) >= 2, "district", "Vui lòng nhập Quận / Huyện.")
    require(len(address) >= 5, "address", "Vui lòng nhập địa chỉ chi tiết (ít nhất 5 ký tự).")
    payment = "VietQR" if str(d.get("payment") or "COD").upper() == "VIETQR" else "COD"

    order = services.create_order(
        acc, {"name": name, "phone": phone, "email": email, "district": district, "address": address},
        d.get("items"), payment, d.get("voucher") or None,
    )
    if acc:  # đặt thành công => dọn giỏ hàng trên server
        CartItem.objects.filter(cart__user=acc).delete()
    order = Order.objects.select_related("user", "voucher").get(pk=order.pk)
    return respond(order_json(order), 201)


def _my_orders(user):
    return Order.objects.filter(user=user).select_related("user", "voucher").prefetch_related("items__product").order_by("-created_at", "-order_id")


@endpoint(("GET",), roles=CUSTOMER)
def my_orders(request):
    qs = _my_orders(request.account)
    status = request.GET.get("status")
    if status and status != "all":
        qs = qs.filter(status=ORDER_STATUS_EN.get(status, status))
    q = (request.GET.get("q") or "").strip()
    if q:
        qs = qs.filter(Q(order_code__icontains=q) | Q(items__product__name__icontains=q)).distinct()
    rows, meta = paginate(request, qs, default_size=20, max_size=100)
    all_orders = list(Order.objects.filter(user=request.account).values_list("status", "final_amount"))
    valid = [a for s, a in all_orders if s != "Cancelled"]
    total_spent = sum(valid)
    summary = {
        "totalOrders": len(all_orders),
        "totalSpent": money(total_spent),
        "activeOrders": sum(1 for s, _ in all_orders if s in ("Pending", "Shipping")),
        "tier": "VIP Gold" if total_spent >= 20_000_000 else "NTH Member",
    }
    return respond({"items": [order_json(o) for o in rows], "summary": summary, **meta})


@endpoint(("GET",), roles=CUSTOMER)
def my_order_detail(request, code):
    order = _my_orders(request.account).filter(order_code=services.find_order(code)).first()
    if not order:
        raise ApiError("Không tìm thấy đơn hàng.", 404, "not_found")
    return respond(order_json(order))


@endpoint(("POST",), roles=CUSTOMER)
def my_order_cancel(request, code):
    """FR-C06: chỉ hủy được khi đơn còn ở trạng thái Chờ xác nhận."""
    order = Order.objects.filter(user=request.account, order_code=services.find_order(code)).first()
    if not order:
        raise ApiError("Không tìm thấy đơn hàng.", 404, "not_found")
    if order.status != "Pending":
        raise ApiError("Chỉ có thể hủy đơn khi đơn còn ở trạng thái Chờ xác nhận.", 409, "invalid_transition")
    services.change_order_status(order.order_code, "Cancelled")
    return respond(order_json(_my_orders(request.account).get(pk=order.pk)))


# ---------- Bảo hành điện tử (FR-C04, BR-04) ----------
def _warranty_row(item, serial=None):
    p = item.product
    months = p.warranty_months if p else 36
    if serial and serial.sold_date:
        start, end = serial.sold_date.date(), serial.warranty_end_date or add_months(serial.sold_date.date(), months)
    else:
        start = item.order.created_at.date()
        end = add_months(start, months)
    today = date.today()
    return {
        "orderId": item.order.order_code,
        "productId": p.slug if p else None,
        "product": p.name if p else "(Sản phẩm đã ngừng bán)",
        "qty": item.quantity,
        "serial": serial.serial_number if serial else None,
        "serialStatus": serial.status if serial else None,
        "activatedDate": start.strftime("%d/%m/%Y"),
        "warrantyMonths": months,
        "warrantyEnd": end.isoformat(),
        "remainingDays": max(0, (end - today).days),
        "active": end >= today and (serial is None or serial.status != "Broken"),
        "orderStatus": ORDER_STATUS_VN.get(item.order.status),
    }


@endpoint(("GET",), roles=CUSTOMER)
def my_warranty(request):
    items = (OrderItem.objects.filter(order__user=request.account).exclude(order__status="Cancelled")
             .select_related("order", "product").prefetch_related("serials").order_by("-order__created_at"))
    rows = []
    for it in items:
        serials = list(it.serials.all())
        rows.extend(_warranty_row(it, s) for s in serials) if serials else rows.append(_warranty_row(it))
    return respond({"items": rows})


@endpoint(("GET",))
def warranty_lookup(request):
    """Tra cứu công khai theo Serial/IMEI (chỉ trả thông tin bảo hành, không lộ dữ liệu khách)."""
    sn = str(request.GET.get("serial") or "").strip()
    require(len(sn) >= 3, "serial", "Vui lòng nhập mã Serial/IMEI.")
    s = SerialItem.objects.select_related("product").filter(serial_number__iexact=sn).first()
    if not s:
        raise ApiError("Không tìm thấy mã Serial/IMEI này.", 404, "not_found")
    sold = s.sold_date.date() if s.sold_date else None
    return respond({
        "serial": s.serial_number, "product": s.product.name, "status": s.status,
        "soldDate": sold.strftime("%d/%m/%Y") if sold else None,
        "warrantyEnd": s.warranty_end_date.isoformat() if s.warranty_end_date else None,
        "active": bool(s.warranty_end_date and s.warranty_end_date >= date.today()),
        "message": "Sản phẩm chưa xuất kho nên chưa kích hoạt bảo hành." if not sold else None,
    })


# ---------- Build PC (FR-G07) ----------
BUILD_TYPES = ["CPU", "Mainboard", "RAM", "VGA", "SSD", "PSU", "Cooler", "Case"]


def _parts_from_request(data):
    """Chấp nhận {items:[{id,qty}]} hoặc {parts:{cpu:'slug', ...}}."""
    raw = data.get("items")
    if raw is None and isinstance(data.get("parts"), dict):
        raw = [{"id": v, "qty": 1} for v in data["parts"].values() if v]
    if not raw:
        raise ApiError("Chưa chọn linh kiện nào.", 400, "empty_build")
    items = services.normalize_items(raw)
    products = services.load_products(items)
    parts = [(products[i["ref"]], i["qty"]) for i in items]
    bad = [p.name for p, _ in parts if p.component_type not in BUILD_TYPES]
    if bad:
        raise ApiError(f"Không phải linh kiện Build PC: {', '.join(bad)}.", 400, "validation_error")
    return parts


@endpoint(("GET",))
def build_components(request):
    t = request.GET.get("type")
    types = [t] if t in BUILD_TYPES else BUILD_TYPES
    qs = Product.objects.filter(is_active=True, component_type__in=types).select_related("category").order_by("component_type", "price")
    from .serializers import product_compat
    return respond({"items": [{**product_brief(p), "compat": product_compat(p)} for p in qs]})


@endpoint(("POST",))
def build_check(request):
    parts = _parts_from_request(request.data)
    result = compat.summarize(parts)
    total = sum(p.price * q for p, q in parts)
    result.update({"totalPrice": money(total), "items": [{**product_brief(p), "qty": q} for p, q in parts]})
    return respond(result)


def _build_json(b):
    rows = list(b.items.select_related("product__category").all())
    parts = [(r.product, r.quantity) for r in rows]
    return {
        "buildId": b.build_id, "name": b.build_name, "totalPrice": money(b.total_price), "createdAt": iso(b.created_at),
        "items": [{**product_brief(p), "qty": q, "lineTotal": money(p.price * q)} for p, q in parts],
        "compatibility": compat.summarize(parts),
    }


@endpoint(("GET", "POST"), optional_auth=True)
def builds(request):
    if request.method == "GET":
        if not request.account:
            raise ApiError("Vui lòng đăng nhập để xem cấu hình đã lưu.", 401, "unauthorized")
        rows = BuildPC.objects.filter(user=request.account).order_by("-created_at")[:50]
        return respond({"items": [_build_json(b) for b in rows]})

    parts = _parts_from_request(request.data)
    summary = compat.summarize(parts)
    if not summary["valid"]:  # có Lỗi => chặn lưu/thêm vào giỏ cho đến khi thay linh kiện phù hợp
        raise ApiError("Cấu hình có linh kiện không tương thích.", 422, "incompatible", {"errors": summary["errors"]})
    name = (str(request.data.get("name") or "").strip() or "Cấu hình PC mới")[:150]
    with transaction.atomic():
        b = BuildPC.objects.create(user=request.account, build_name=name, total_price=sum(p.price * q for p, q in parts), created_at=datetime.now())
        for p, q in parts:
            BuildPCItem.objects.create(build=b, product=p, quantity=q)
    return respond(_build_json(b), 201)


@endpoint(("GET", "DELETE"), optional_auth=True)
def build_detail(request, build_id):
    b = BuildPC.objects.filter(pk=build_id).first()
    if not b or (b.user_id and (not request.account or b.user_id != request.account.pk)):
        raise ApiError("Không tìm thấy cấu hình.", 404, "not_found")
    if request.method == "DELETE":
        if not b.user_id:
            raise ApiError("Không thể xóa cấu hình ẩn danh.", 403, "forbidden")
        b.delete()
        return respond()
    return respond(_build_json(b))


# ---------- Liên hệ / yêu cầu hỗ trợ (FR-G10) ----------
TYPE_KEYWORDS = [("tư vấn", "Consulting"), ("bảo hành", "Warranty"), ("kỹ thuật", "Warranty"), ("đổi trả", "Return"),
                 ("tra cứu", "Order_Lookup"), ("góp ý", "Other")]
TYPE_PREFIX = {"Warranty": "BH", "Consulting": "TV", "Return": "DT", "Order_Lookup": "TC", "Other": "KH"}


def resolve_ticket_type(raw):
    raw = str(raw or "").strip()
    if raw in TYPE_PREFIX:
        return raw
    low = raw.lower()
    return next((code for kw, code in TYPE_KEYWORDS if kw in low), "Other")


def new_ticket_code(ticket_type):
    prefix = TYPE_PREFIX[ticket_type]
    last = 99
    for code in SupportTicket.objects.filter(ticket_code__startswith=f"#{prefix}-").values_list("ticket_code", flat=True):
        digits = code.split("-")[-1]
        if digits.isdigit():
            last = max(last, int(digits))
    return f"#{prefix}-{last + 1:03d}"


@endpoint(("POST",), optional_auth=True)
def support_ticket(request):
    d = request.data
    acc = request.account
    name = str(d.get("name") or (acc.full_name if acc else "")).strip()
    phone = clean_phone(d.get("phone") or (acc.phone if acc else ""))
    email = str(d.get("email") or "").strip()
    detail = str(d.get("message") or d.get("detail") or "").strip()
    require(valid_name(name), "name", "Vui lòng nhập họ và tên hợp lệ (ít nhất 2 ký tự).")
    require(valid_phone(phone), "phone", "Số điện thoại không đúng định dạng (10–11 số, bắt đầu bằng 0).")
    require(not email or valid_email(email), "email", "Email không đúng định dạng (VD: ten@gmail.com).")
    require(len(detail) >= 10, "message", "Vui lòng nhập nội dung chi tiết ít nhất 10 ký tự.")
    ticket_type = resolve_ticket_type(d.get("type"))
    serial = None
    if d.get("serial"):
        serial = SerialItem.objects.filter(serial_number__iexact=str(d["serial"]).strip()).first()
    t = SupportTicket.objects.create(
        ticket_code=new_ticket_code(ticket_type), ticket_type=ticket_type,
        user=acc if acc and acc.role == "Customer" else None,
        contact_name=name, contact_phone=phone, contact_email=email or None, serial=serial,
        detail=detail, status="Received", created_at=datetime.now(),
    )
    return respond({"id": t.ticket_code, "status": "Mới tiếp nhận",
                    "message": "Cảm ơn bạn! Yêu cầu hỗ trợ đã được gửi thành công."}, 201)
