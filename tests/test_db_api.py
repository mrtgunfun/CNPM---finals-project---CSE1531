import json
import random
import urllib.error
import urllib.request

BASE_URL = "http://127.0.0.1:8000/api"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def call_api(method, path, payload=None, token=None):
    url = f"{BASE_URL}{path}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)

    try:
        with opener.open(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8")
        try:
            err_data = json.loads(raw)
        except Exception:
            err_data = raw
        return e.code, err_data


def print_step(title, ok, detail=""):
    mark = "[PASS]" if ok else "[FAIL]"
    print(f"{mark} {title}")
    if detail:
        print(f"       -> {detail}")


def main():
    print("=" * 65)
    print("KIEM THU KET NOI MYSQL (nht_pc) <-> DJANGO REST BACKEND")
    print("=" * 65)

    # 1. Health Check
    code, data = call_api("GET", "/health/")
    ok = code == 200 and data.get("status") == "ok" and data.get("tables") == 16
    print_step(
        "1. Ket noi MySQL & dem 16 bang (/api/health/)",
        ok,
        f"HTTP {code} | DB: {data.get('database')} | So bang: {data.get('tables')}",
    )
    if not ok:
        print("Dung kiem thu do chua ket noi duoc server/database.")
        return

    # 2. Doc du lieu danh muc, san pham, voucher tu MySQL
    _, categories = call_api("GET", "/categories/")
    _, products = call_api("GET", "/products/")
    _, vouchers = call_api("GET", "/vouchers/")
    cat_count = len(categories) if isinstance(categories, list) else 0
    prod_count = len(products) if isinstance(products, list) else 0
    voucher_count = len(vouchers) if isinstance(vouchers, list) else 0
    print_step(
        "2. Doc du lieu mau tu MySQL (categories, products, vouchers)",
        isinstance(products, list),
        f"{cat_count} danh muc | {prod_count} san pham | {voucher_count} voucher",
    )
    if prod_count > 0:
        sample = products[0]
        print(f"       -> SP mau: [{sample.get('product_code')}] {sample.get('name')} - {sample.get('price')}d (Ton: {sample.get('stock_quantity')})")

    # 3. Dang ky, Dang nhap & Xac thuc JWT
    rand_suffix = random.randint(1000, 9999)
    test_email = f"test_kh_{rand_suffix}@gmail.com"
    test_phone = f"098812{rand_suffix}"
    reg_payload = {
        "full_name": f"Khach Test {rand_suffix}",
        "phone": test_phone,
        "email": test_email,
        "password": "123456",
        "address": "Thanh Xuan, Ha Noi",
    }
    code, reg_data = call_api("POST", "/auth/customer/register/", reg_payload)
    token = reg_data.get("tokens", {}).get("access") if isinstance(reg_data, dict) else None
    user_code = reg_data.get("user", {}).get("user_code") if isinstance(reg_data, dict) else None
    print_step(
        "3a. Ghi tai khoan moi vao bang users (/api/auth/customer/register/)",
        code == 201 and bool(token),
        f"HTTP {code} | Ma KH: {user_code} | Email: {test_email}",
    )

    code_me, me_data = call_api("GET", "/auth/me/", token=token)
    print_step(
        "3b. Doc lai thong tin tai khoan qua JWT (/api/auth/me/)",
        code_me == 200 and me_data.get("email") == test_email,
        f"HTTP {code_me} | Ho ten: {me_data.get('full_name')} | Role: {me_data.get('role')}",
    )

    # 4. Kiem tra Build PC & Luu cau hinh vao MySQL
    in_stock_products = [p for p in (products or []) if int(p.get("stock_quantity") or 0) > 0]
    if len(in_stock_products) >= 1:
        build_items = [{"product_id": p["product_id"], "quantity": 1} for p in in_stock_products[:2]]
        code_compat, compat_data = call_api("POST", "/builds/check-compatibility/", {"items": build_items})
        print_step(
            "4a. Kiem tra tuong thich Build PC (/api/builds/check-compatibility/)",
            code_compat == 200,
            f"Tuong thich: {compat_data.get('compatible')} | Cong suat uoc tinh: {compat_data.get('estimated_wattage')}W",
        )

        code_build, build_data = call_api(
            "POST",
            "/builds/",
            {"build_name": f"Cau hinh Test {rand_suffix}", "items": build_items},
            token=token,
        )
        print_step(
            "4b. Luu cau hinh PC vao bang build_pcs (/api/builds/)",
            code_build == 201,
            f"HTTP {code_build} | Build ID: {build_data.get('build_id')} | Tong tien: {build_data.get('total_price')}d",
        )
    else:
        print_step("4. Build PC", False, "Bo qua do bang products chua co san pham ton kho > 0.")

    # 5. Gio hang, Dat hang (tru kho) & Huy don (hoan kho)
    if in_stock_products:
        target_prod = in_stock_products[0]
        pid = target_prod["product_id"]
        stock_before = int(target_prod["stock_quantity"])

        code_cart, cart_data = call_api(
            "POST",
            "/cart/items/",
            {"product_id": pid, "quantity": 1, "variant": "Chinh hang"},
            token=token,
        )
        print_step(
            "5a. Them san pham vao bang cart_items (/api/cart/items/)",
            code_cart == 201,
            f"HTTP {code_cart} | Tong SP trong gio: {cart_data.get('total_items')}",
        )

        code_ord, ord_data = call_api(
            "POST",
            "/orders/",
            {
                "recipient_name": f"Khach Test {rand_suffix}",
                "recipient_phone": test_phone,
                "shipping_district": "Thanh Xuan",
                "shipping_address": "123 Nguyen Trai, Ha Noi",
                "payment_method": "COD",
            },
            token=token,
        )
        order_code = ord_data.get("order_code") if isinstance(ord_data, dict) else None
        _, prod_after_order = call_api("GET", f"/products/{pid}/")
        stock_after_order = int(prod_after_order.get("stock_quantity", -1))
        print_step(
            "5b. Tao don hang & tu dong tru ton kho (/api/orders/)",
            code_ord == 201 and stock_after_order == stock_before - 1,
            f"Ma don: {order_code} | Ton kho: {stock_before} -> {stock_after_order}",
        )

        if order_code:
            code_cancel, _ = call_api("PATCH", f"/orders/{order_code}/", {"status": "Cancelled"}, token=token)
            _, prod_after_cancel = call_api("GET", f"/products/{pid}/")
            stock_after_cancel = int(prod_after_cancel.get("stock_quantity", -1))
            print_step(
                "5c. Huy don test & tu dong hoan ton kho (/api/orders/<code>/)",
                code_cancel == 200 and stock_after_cancel == stock_before,
                f"HTTP {code_cancel} | Ton kho phuc hoi: {stock_after_order} -> {stock_after_cancel}",
            )
    else:
        print_step("5. Gio hang & Don hang", False, "Bo qua do bang products chua co san pham ton kho > 0.")

    # 6. Tao phieu ho tro & Tra cuu cong khai
    code_tk, tk_data = call_api(
        "POST",
        "/tickets/",
        {
            "ticket_type": "Consulting",
            "contact_name": f"Khach Test {rand_suffix}",
            "contact_phone": test_phone,
            "contact_email": test_email,
            "detail": "Kiem tra luu phieu ho tro tu Backend xuong MySQL.",
        },
        token=token,
    )
    ticket_code = tk_data.get("ticket_code") if isinstance(tk_data, dict) else None
    print_step(
        "6a. Ghi phieu ho tro vao support_tickets (/api/tickets/)",
        code_tk == 201 and bool(ticket_code),
        f"HTTP {code_tk} | Ma phieu: {ticket_code}",
    )

    if ticket_code:
        code_lk, lk_data = call_api("GET", f"/tickets/lookup/?ticket_code={ticket_code}&phone={test_phone}")
        print_step(
            "6b. Tra cuu phieu ho tro (/api/tickets/lookup/)",
            code_lk == 200 and lk_data.get("ticket_code") == ticket_code,
            f"HTTP {code_lk} | Trang thai: {lk_data.get('status')}",
        )

    print("=" * 65)
    print("HOAN TAT KIEM THU!")


if __name__ == "__main__":
    main()