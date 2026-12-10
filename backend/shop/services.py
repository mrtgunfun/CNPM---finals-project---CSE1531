"""Nghiệp vụ lõi: voucher, đặt hàng COD, đổi trạng thái đơn, xuất kho theo Serial/IMEI."""
import random
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

from django.db import transaction
from django.db.models import F

from .api import ApiError, add_months
from .models import Order, OrderItem, Product, SerialItem, Voucher

TERMINAL = ("Completed", "Cancelled")
TRANSITIONS = {"Pending": ("Shipping", "Cancelled"), "Shipping": ("Completed", "Cancelled")}


# ---------- Voucher (BR-02) ----------
def voucher_discount(voucher, subtotal):
    """Trả về số tiền giảm hoặc ném ApiError nếu mã không hợp lệ."""
    now = datetime.now()
    if not voucher or not voucher.is_active:
        raise ApiError("Mã giảm giá không hợp lệ.", 400, "voucher_invalid")
    if voucher.expiry_date and voucher.expiry_date < now:
        raise ApiError("Mã giảm giá đã hết hạn.", 400, "voucher_expired")
    if voucher.quantity <= 0:
        raise ApiError("Mã giảm giá đã hết lượt sử dụng.", 400, "voucher_exhausted")
    if subtotal < voucher.min_order_value:
        raise ApiError(f"Đơn hàng cần tối thiểu {int(voucher.min_order_value):,}đ để dùng mã này.".replace(",", "."), 400, "voucher_min_order")
    if voucher.discount_type == "Percent":
        discount = (subtotal * voucher.discount_value / Decimal(100)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        if voucher.max_discount_amount:
            discount = min(discount, voucher.max_discount_amount)
    else:
        discount = voucher.discount_value
    return min(Decimal(discount), subtotal)


def find_voucher(code, lock=False):
    code = str(code or "").strip()
    if not code:
        return None
    qs = Voucher.objects.select_for_update() if lock else Voucher.objects
    return qs.filter(code__iexact=code).first()


# ---------- Giỏ hàng / báo giá ----------
def normalize_items(raw_items):
    """[{id|productId, qty, variant}] -> list đã gộp theo (slug, variant)."""
    if not isinstance(raw_items, list) or not raw_items:
        raise ApiError("Giỏ hàng đang trống.", 400, "empty_cart")
    merged = {}
    for raw in raw_items:
        if not isinstance(raw, dict):
            raise ApiError("Dữ liệu sản phẩm không hợp lệ.", 400, "validation_error")
        ref = raw.get("id") or raw.get("slug") or raw.get("productId")
        if not ref:
            raise ApiError("Thiếu mã sản phẩm trong giỏ hàng.", 400, "validation_error")
        try:
            qty = int(raw.get("qty", raw.get("quantity", 1)))
        except (TypeError, ValueError):
            raise ApiError("Số lượng không hợp lệ.", 400, "validation_error")
        if qty < 1:
            raise ApiError("Số lượng phải từ 1 trở lên.", 400, "validation_error")
        variant = str(raw.get("variant") or "Chính hãng · Bảo hành 36 tháng")[:255]
        key = (str(ref), variant)
        merged[key] = merged.get(key, 0) + qty
    return [{"ref": k[0], "variant": k[1], "qty": q} for k, q in merged.items()]


def load_products(items, lock=False):
    refs = {i["ref"] for i in items}
    qs = Product.objects.select_for_update() if lock else Product.objects
    qs = qs.filter(is_active=True)
    found = {}
    for p in qs.filter(slug__in=refs):
        found[p.slug] = p
    numeric = [r for r in refs if r.isdigit() and r not in found]
    for p in qs.filter(product_id__in=[int(r) for r in numeric]):
        found[str(p.product_id)] = p
    missing = [r for r in refs if r not in found]
    if missing:
        raise ApiError(f"Sản phẩm không tồn tại hoặc đã ngừng bán: {', '.join(sorted(missing))}.", 404, "product_not_found")
    return found


def quote(raw_items, voucher_code=None):
    """Tính tạm tính / giảm giá / tổng theo GIÁ TRONG DATABASE (không tin giá từ client)."""
    items = normalize_items(raw_items)
    products = load_products(items)
    lines, subtotal = [], Decimal(0)
    for it in items:
        p = products[it["ref"]]
        line = p.price * it["qty"]
        subtotal += line
        lines.append(
            {"id": p.slug, "name": p.name, "img": p.image_url, "variant": it["variant"], "qty": it["qty"],
             "price": int(p.price), "lineTotal": int(line), "stock": p.stock_quantity, "enough": p.stock_quantity >= it["qty"]}
        )
    discount, voucher_info = Decimal(0), None
    if voucher_code:
        v = find_voucher(voucher_code)
        discount = voucher_discount(v, subtotal)
        voucher_info = v.code
    return {
        "items": lines,
        "totalQty": sum(l["qty"] for l in lines),
        "subtotal": int(subtotal),
        "discount": int(discount),
        "shipping": 0,
        "total": int(subtotal - discount),
        "voucher": voucher_info,
    }


# ---------- Đặt hàng (BR-01) ----------
def _new_order_code():
    for _ in range(20):
        code = f"#NTH{random.randint(100000, 999999)}"
        if not Order.objects.filter(order_code=code).exists():
            return code
    raise ApiError("Không tạo được mã đơn hàng, vui lòng thử lại.", 500, "server_error")


@transaction.atomic
def create_order(account, recipient, raw_items, payment, voucher_code=None):
    items = normalize_items(raw_items)
    products = load_products(items, lock=True)

    needed = {}
    for it in items:
        p = products[it["ref"]]
        needed[p.product_id] = needed.get(p.product_id, 0) + it["qty"]
    for p in {x.product_id: x for x in products.values()}.values():
        if p.stock_quantity < needed[p.product_id]:
            raise ApiError(
                f"Sản phẩm \"{p.name}\" chỉ còn {p.stock_quantity} trong kho.", 409, "out_of_stock", {"product": p.slug}
            )

    subtotal = sum((products[it["ref"]].price * it["qty"] for it in items), Decimal(0))
    voucher, discount = None, Decimal(0)
    if voucher_code:
        voucher = find_voucher(voucher_code, lock=True)
        discount = voucher_discount(voucher, subtotal)

    order = Order.objects.create(
        order_code=_new_order_code(),
        user=account,
        voucher=voucher,
        recipient_name=recipient["name"],
        recipient_phone=recipient["phone"],
        recipient_email=recipient.get("email") or None,
        shipping_district=recipient["district"],
        shipping_address=recipient["address"],
        total_amount=subtotal,
        discount_amount=discount,
        final_amount=subtotal - discount,
        status="Pending",
        payment_method=payment,
        created_at=datetime.now(),
    )
    for it in items:
        p = products[it["ref"]]
        OrderItem.objects.create(order=order, product=p, variant=it["variant"], quantity=it["qty"], price_at_purchase=p.price)
    for pid, qty in needed.items():
        Product.objects.filter(pk=pid).update(stock_quantity=F("stock_quantity") - qty)
    if voucher:
        Voucher.objects.filter(pk=voucher.pk).update(quantity=F("quantity") - 1)
    return order


# ---------- Xuất kho theo Serial/IMEI (BR-03, BR-04) ----------
def assign_serials(order):
    """Gán Serial/IMEI cho từng sản phẩm của đơn khi chuyển sang Đang giao.

    Chỉ áp dụng cho mặt hàng đang được quản lý theo serial (có ít nhất 1 dòng serial_items).
    Thiếu serial trong kho => ném lỗi 409 để nhân viên nhập kho trước.
    """
    now = datetime.now()
    for item in order.items.select_related("product").all():
        p = item.product
        if p is None or not SerialItem.objects.filter(product=p).exists():
            continue
        if SerialItem.objects.filter(order_item=item).exists():
            continue
        picks = list(
            SerialItem.objects.select_for_update()
            .filter(product=p, status="In_Stock", order_item__isnull=True)
            .order_by("serial_id")[: item.quantity]
        )
        if len(picks) < item.quantity:
            raise ApiError(
                f"Kho chỉ còn {len(picks)}/{item.quantity} mã Serial/IMEI của \"{p.name}\". Hãy nhập kho thêm trước khi giao.",
                409, "serial_shortage", {"product": p.slug},
            )
        end = add_months(now.date(), p.warranty_months)
        for s in picks:
            s.order_item, s.status, s.sold_date, s.warranty_end_date = item, "Sold", now, end
            s.save(update_fields=["order_item", "status", "sold_date", "warranty_end_date"])


def release_serials(order):
    SerialItem.objects.filter(order_item__order=order).update(
        order_item=None, status="In_Stock", sold_date=None, warranty_end_date=None
    )


@transaction.atomic
def change_order_status(order_code, new_status):
    order = Order.objects.select_for_update().filter(order_code=order_code).first()
    if not order:
        raise ApiError("Không tìm thấy đơn hàng.", 404, "not_found")
    if new_status == order.status:
        return order
    if new_status not in TRANSITIONS.get(order.status, ()):
        raise ApiError(f"Không thể chuyển đơn từ \"{order.status}\" sang \"{new_status}\".", 409, "invalid_transition")

    if new_status == "Shipping":
        assign_serials(order)
    elif new_status == "Completed":
        SerialItem.objects.filter(order_item__order=order, status="Sold").update(status="In_Warranty")
    elif new_status == "Cancelled":
        for item in order.items.all():
            if item.product_id:
                Product.objects.filter(pk=item.product_id).update(stock_quantity=F("stock_quantity") + item.quantity)
        release_serials(order)
        if order.voucher_id:
            Voucher.objects.filter(pk=order.voucher_id).update(quantity=F("quantity") + 1)
    order.status = new_status
    order.save(update_fields=["status"])
    return order


def find_order(code):
    code = str(code or "").strip()
    if code and not code.startswith("#"):
        code = "#" + code
    return code
