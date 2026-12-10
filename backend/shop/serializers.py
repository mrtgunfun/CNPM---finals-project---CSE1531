"""Chuyển model thành JSON, giữ tên trường giống dữ liệu mà frontend đang dùng
(id = slug, oldPrice, img, gallery, specs [[tên, giá trị]], status tiếng Việt...)."""
from .api import iso, money, vn_date

ORDER_STATUS_VN = {"Pending": "Chờ xác nhận", "Shipping": "Đang giao", "Completed": "Hoàn thành", "Cancelled": "Đã hủy"}
ORDER_STATUS_EN = {vn: en for en, vn in ORDER_STATUS_VN.items()}
PAYMENT_LABEL = {"COD": "COD", "VietQR": "VietQR"}
TICKET_STATUS_VN = {"Received": "Mới tiếp nhận", "Processing": "Đang xử lý", "Resolved": "Đã hoàn tất"}
TICKET_STATUS_EN = {vn: en for en, vn in TICKET_STATUS_VN.items()}
TICKET_TYPE_VN = {
    "Warranty": "Bảo hành tận nơi",
    "Consulting": "Tư vấn cấu hình",
    "Return": "Đổi trả 30 ngày",
    "Order_Lookup": "Tra cứu đơn hàng",
    "Other": "Khác",
}
DEFAULT_VARIANT = "Chính hãng · Bảo hành 36 tháng"


def product_group(p):
    if p.component_type == "PC":
        return "pc"
    if p.component_type in ("Monitor", "Gear"):
        return "gear"
    return "linh-kien"


def product_brief(p):
    old = money(p.old_price)
    price = money(p.price)
    return {
        "id": p.slug,
        "productId": p.product_id,
        "code": p.product_code,
        "name": p.name,
        "cat": product_group(p),
        "componentType": p.component_type,
        "categoryCode": p.category.category_code if p.category else None,
        "category": p.category.name if p.category else None,
        "price": price,
        "oldPrice": old,
        "discountPercent": round((old - price) * 100 / old) if old and old > price else 0,
        "badge": p.badge,
        "stock": p.stock_quantity,
        "inStock": p.stock_quantity > 0,
        "warrantyMonths": p.warranty_months,
        "rating": float(p.rating_avg) if p.rating_avg is not None else None,
        "reviews": p.review_count,
        "shortSpecs": p.short_specs,
        "img": p.image_url,
        "isActive": p.is_active,
    }


def product_compat(p):
    return {
        "socket": p.socket,
        "ramType": p.ram_type,
        "busSpeed": p.bus_speed,
        "maxBus": p.max_bus,
        "tdp": p.tdp,
        "psuWattage": p.psu_wattage,
        "formFactor": p.form_factor,
        "supportedFormFactors": p.supported_form_factors,
    }


def product_detail(p):
    data = product_brief(p)
    gallery = [i.image_url for i in p.images.all().order_by("sort_order", "image_id")]
    data.update(
        {
            "desc": p.description,
            "gallery": gallery or ([p.image_url] if p.image_url else []),
            "specs": [[s.spec_name, s.spec_value] for s in p.specs.all().order_by("sort_order", "spec_id")],
            "compat": product_compat(p),
        }
    )
    return data


def user_public(u, perms=None):
    data = {
        "id": u.user_code,
        "userId": u.user_id,
        "name": u.full_name,
        "email": u.email,
        "phone": u.phone,
        "address": u.address,
        "role": u.role,
        "department": u.department,
        "active": u.is_active,
    }
    if perms is not None:
        data["permissions"] = perms
    return data


def order_lines(order):
    lines = []
    for it in order.items.all():
        p = it.product
        lines.append(
            {
                "orderItemId": it.order_item_id,
                "id": p.slug if p else None,
                "name": p.name if p else "(Sản phẩm đã ngừng bán)",
                "qty": it.quantity,
                "price": money(it.price_at_purchase),
                "img": p.image_url if p else None,
                "variant": it.variant,
                "lineTotal": money(it.price_at_purchase * it.quantity),
            }
        )
    return lines


def order_json(order, include_lines=True):
    lines = order_lines(order) if include_lines else []
    data = {
        "id": order.order_code,
        "date": vn_date(order.created_at),
        "createdAt": iso(order.created_at),
        "customer": order.recipient_name,
        "phone": order.recipient_phone,
        "email": order.recipient_email,
        "district": order.shipping_district,
        "address": order.shipping_address,
        "items": ", ".join(f"{l['name']} (x{l['qty']})" for l in lines),
        "itemDetails": lines,
        "subtotal": money(order.total_amount),
        "discount": money(order.discount_amount),
        "total": money(order.final_amount),
        "payment": PAYMENT_LABEL.get(order.payment_method, order.payment_method),
        "status": ORDER_STATUS_VN.get(order.status, order.status),
        "statusCode": order.status,
        "userId": order.user.user_code if order.user else None,
        "voucher": order.voucher.code if order.voucher else None,
    }
    return data


def ticket_json(t):
    return {
        "id": t.ticket_code,
        "type": TICKET_TYPE_VN.get(t.ticket_type, t.ticket_type),
        "typeCode": t.ticket_type,
        "customer": f"{t.contact_name} · {t.contact_phone}",
        "name": t.contact_name,
        "phone": t.contact_phone,
        "email": t.contact_email,
        "detail": t.detail,
        "resolution": t.resolution_notes,
        "status": TICKET_STATUS_VN.get(t.status, t.status),
        "statusCode": t.status,
        "serial": t.serial.serial_number if t.serial else None,
        "staff": t.staff.full_name if t.staff else None,
        "createdAt": iso(t.created_at),
        "resolvedAt": iso(t.resolved_at),
    }


def serial_json(s):
    return {
        "serial": s.serial_number,
        "status": s.status,
        "importDate": iso(s.import_date),
        "soldDate": iso(s.sold_date),
        "warrantyEnd": s.warranty_end_date.isoformat() if s.warranty_end_date else None,
    }


def voucher_json(v):
    return {
        "id": v.voucher_id,
        "code": v.code,
        "discountType": v.discount_type,
        "discountValue": money(v.discount_value),
        "maxDiscountAmount": money(v.max_discount_amount),
        "minOrderValue": money(v.min_order_value),
        "quantity": v.quantity,
        "expiryDate": iso(v.expiry_date),
        "active": v.is_active,
    }
