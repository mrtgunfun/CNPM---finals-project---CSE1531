"""Kiểm thử nhanh toàn bộ luồng API trên database nht_pc đã nạp sẵn Script_NHT_PC.sql.

Chạy:  python tests/smoke_test.py      (cần MySQL đang chạy; ghi dữ liệu thử vào DB nên dùng DB demo)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "nht_backend.settings")
import django  # noqa: E402

django.setup()
from django.test import Client  # noqa: E402

c = Client(HTTP_HOST="127.0.0.1")
fails = []


def call(method, path, body=None, token=None, expect=None):
    headers = {"HTTP_AUTHORIZATION": f"Bearer {token}"} if token else {}
    kw = {"data": json.dumps(body), "content_type": "application/json"} if body is not None else {}
    r = getattr(c, method)("/api" + path, **kw, **headers)
    try:
        data = r.json()
    except ValueError:
        data = {}
    ok = expect is None or r.status_code == expect
    print(("PASS" if ok else "FAIL"), method.upper(), path, r.status_code, "" if ok else json.dumps(data, ensure_ascii=False)[:200])
    if not ok:
        fails.append((method, path, r.status_code, data))
    return data


def login(account, role="customer", pw="123456"):
    return call("post", "/auth/login", {"account": account, "password": pw, "role": role}, expect=200)["token"]


# --- Xác thực ---
admin = login("admin@nthpc.vn", "admin")
staff = login("NV001", "staff")
kh1 = login("nguyenvanan@gmail.com")
login("0912345678")  # đăng nhập bằng SĐT
call("post", "/auth/login", {"account": "spam.test@gmail.com", "password": "123456"}, expect=403)  # tài khoản khóa
call("post", "/auth/login", {"account": "nguyenvanan@gmail.com", "password": "sai-mat-khau"}, expect=401)
call("post", "/auth/login", {"account": "nguyenvanan@gmail.com", "password": "123456", "role": "admin"}, expect=401)
call("get", "/auth/me", token=kh1, expect=200)
call("get", "/manage/orders", token=kh1, expect=403)
call("get", "/admin/dashboard", token=staff, expect=403)
call("get", "/auth/me", expect=401)
reg = call("post", "/auth/register", {"name": "Test User", "email": "smoke.test@gmail.com", "phone": "0911222333",
                                     "password": "abcdef", "confirmPassword": "abcdef"})
call("post", "/auth/register", {"name": "Test", "email": "smoke.test@gmail.com", "phone": "0911222334", "password": "abcdef"}, expect=409)
call("post", "/auth/register", {"name": "T", "email": "bad", "phone": "123", "password": "1"}, expect=400)

# --- Danh mục / sản phẩm ---
call("get", "/categories", expect=200)
r = call("get", "/products?group=pc&page_size=6", expect=200)
assert r["total"] == 18, r["total"]
r = call("get", "/products?q=rtx 4070&sort=price_desc", expect=200)
print("   tìm 'rtx 4070':", [p["id"] for p in r["items"]])
call("get", "/products?group=linh-kien&brand=asus,gigabyte&min_price=1000000", expect=200)
call("get", "/products?usage=gaming&cpu=i5&vga=rtx3060", expect=200)
d = call("get", "/products/vga-rtx4070ti", expect=200)
assert d["gallery"] and d["specs"], d
call("get", "/products/khong-ton-tai", expect=404)
call("get", "/products/pc-gaming-nth01/related", expect=200)

# --- Báo giá + đặt hàng (khách vãng lai) ---
q = call("post", "/cart/quote", {"items": [{"id": "pc-gaming-nth01", "qty": 1}, {"id": "kb-akko-3098b", "qty": 2}], "voucher": "KHUYENMAIPC"}, expect=200)
assert q["subtotal"] == 18770000 and q["discount"] == 500000 and q["total"] == 18270000, q
call("post", "/vouchers/validate", {"code": "SAI", "subtotal": 1000}, expect=400)
call("post", "/orders", {"items": [{"id": "kb-akko-3098b", "qty": 1}], "recipient": {"name": "A", "phone": "1"}}, expect=400)
stock_before = call("get", "/products/kb-akko-3098b")["stock"]
order = call("post", "/orders", {"items": [{"id": "kb-akko-3098b", "qty": 2, "price": 1}], "voucher": "KHUYENMAIPC",
                                 "payment": "VIETQR",
                                 "recipient": {"name": "Khách Vãng Lai", "phone": "0933444555", "district": "Hoàng Mai", "address": "12 Nghiêm Xuân Yêm"}}, expect=201)
assert order["total"] == 2 * 1890000 - 500000, order  # giá lấy từ DB, bỏ qua price=1 của client
assert order["status"] == "Chờ xác nhận" and order["payment"] == "VietQR"
assert call("get", "/products/kb-akko-3098b")["stock"] == stock_before - 2
call("post", "/orders", {"items": [{"id": "pc-gaming-corei9", "qty": 99}],
                         "recipient": {"name": "Khách", "phone": "0933444555", "district": "HM", "address": "12 Nghiêm Xuân Yêm"}}, expect=409)

# --- Đơn của khách ---
mine = call("get", "/me/orders", token=kh1, expect=200)
print("   KH01 có", mine["summary"])
call("get", "/me/orders/%23NTH202689", token=kh1, expect=200)
call("get", "/me/orders/NTH202688", token=kh1, expect=404)  # đơn của người khác
w = call("get", "/me/warranty", token=kh1, expect=200)
call("get", "/warranty/lookup?serial=NTH01-001", expect=200)

# --- Khách đặt hàng khi đã đăng nhập, rồi hủy ---
code = call("post", "/orders", {"items": [{"id": "headset-71-surround", "qty": 1}],
                                "recipient": {"district": "Đống Đa"}}, token=kh1, expect=201)["id"]
st = call("get", "/products/headset-71-surround")["stock"]
call("post", f"/me/orders/{code.replace('#', '%23')}/cancel", token=kh1, expect=200)
assert call("get", "/products/headset-71-surround")["stock"] == st + 1

# --- Nhân viên: xử lý đơn + xuất kho Serial ---
call("get", "/manage/overview", token=staff, expect=200)
call("get", "/manage/orders?status=Chờ xác nhận", token=staff, expect=200)
s = call("patch", "/manage/orders/%23NTH202689/status", {"status": "Đang giao"}, token=staff, expect=200)
d = call("get", "/manage/orders/%23NTH202689", token=staff, expect=200)
print("   serial đã gán:", [x["serial"] for x in d["serials"]], d["serials"][0]["warrantyEnd"] if d["serials"] else "")
assert len(d["serials"]) == 1
call("patch", "/manage/orders/%23NTH202689/status", {"status": "Chờ xác nhận"}, token=staff, expect=409)
call("patch", "/manage/orders/%23NTH202689/status", {"status": "Hoàn thành"}, token=staff, expect=200)
call("patch", "/manage/orders/%23NTH202689/status", {"status": "Đã hủy"}, token=staff, expect=409)
call("get", "/manage/inventory?q=ssd", token=staff, expect=200)
call("patch", "/manage/products/kb-akko-3098b/stock", {"stock": 40}, token=staff, expect=200)
call("patch", "/manage/products/kb-akko-3098b/price", {"price": 1850000}, token=staff, expect=200)
call("patch", "/manage/products/kb-akko-3098b/price", {"price": 1890000}, token=staff, expect=200)
call("post", "/manage/products/vga-rtx4070ti/serials", {"prefix": "VGA4070-", "from": 9, "to": 11}, token=staff, expect=201)
call("post", "/manage/products/vga-rtx4070ti/serials", {"serial": "NTH01-001"}, token=staff, expect=409)  # trùng serial sản phẩm khác
call("delete", "/manage/serials/VGA4070-011", token=staff, expect=200)
t = call("post", "/support-tickets", {"name": "Hoàng Văn B", "phone": "0978221445", "type": "Hỗ trợ bảo hành / Kỹ thuật", "message": "Máy bị nóng khi chơi game lâu"}, expect=201)
call("patch", "/manage/tickets/" + t["id"].replace("#", "%23"), {"status": "Đã hoàn tất", "resolutionNotes": "Thay keo tản nhiệt"}, token=staff, expect=200)
call("get", "/manage/tickets", token=staff, expect=200)

# --- Admin: quyền nhân viên, CRUD ---
call("put", "/admin/staff/permissions", {"editPrice": False}, token=admin, expect=200)
call("patch", "/manage/products/kb-akko-3098b/price", {"price": 1}, token=staff, expect=403)
call("put", "/admin/staff/permissions", {"editPrice": True}, token=admin, expect=200)
call("get", "/admin/dashboard", token=admin, expect=200)
call("get", "/admin/reports?months=6&include=all", token=admin, expect=200)
call("post", "/admin/staff", {"code": "NV902", "name": "Nhân Viên Thử", "email": "nv902@nthpc.vn", "password": "abcdef"}, token=admin, expect=201)
call("delete", "/admin/staff/NV902", token=admin, expect=200)
np = call("post", "/admin/products", {"code": "SMK01", "name": "Sản phẩm thử nghiệm", "price": 1000000, "categoryCode": "keyboard",
                                      "componentType": "Gear", "shortSpecs": "Thông số thử", "serials": {"from": 1, "to": 5},
                                      "specs": [["Bảo hành", "12 tháng"]], "gallery": ["image/akko.jpg"]}, token=admin, expect=201)
assert np["stock"] == 5, np
call("put", "/admin/products/smk01", {"price": 1100000}, token=admin, expect=200)
call("delete", "/admin/products/smk01", token=admin, expect=200)
call("get", "/products/smk01", expect=404)
call("get", "/admin/customers", token=admin, expect=200)
call("patch", "/admin/customers/KH04/active", {"active": False}, token=admin, expect=200)
call("post", "/admin/categories", {"name": "Danh mục thử SMK"}, token=admin, expect=201)
call("get", "/admin/categories", token=admin, expect=200)
v = call("post", "/admin/vouchers", {"code": "SMOKE10", "discountType": "Percent", "discountValue": 10, "maxDiscountAmount": 300000, "quantity": 5}, token=admin, expect=201)
r = call("post", "/vouchers/validate", {"code": "smoke10", "subtotal": 5000000}, expect=200)
assert r["discount"] == 300000, r
call("delete", f"/admin/vouchers/{v['id']}", token=admin, expect=200)

# --- Build PC: 05 quy tắc ---
r = call("post", "/build-pc/check", {"parts": {"cpu": "cpu-i5-14600k", "board": "main-b760m", "ram": "ram-corsair-ddr4",
                                               "vga": "vga-rtx4070ti", "psu": "psu-msi-750w", "case": "case-mid-tower-atx"}}, expect=200)
print("   hợp lệ:", r["valid"], [x["message"] for x in r["results"]])
r = call("post", "/build-pc/check", {"items": [{"id": "cpu-r7-7800x3d"}, {"id": "main-b760m"}]}, expect=200)
assert any(x["rule"] == "BR-R1" and x["level"] == "error" for x in r["results"]), r
r = call("post", "/build-pc/check", {"items": [{"id": "main-b650m"}, {"id": "ram-corsair-ddr4"}]}, expect=200)
assert any(x["rule"] == "BR-R2" and x["level"] == "error" for x in r["results"]), r
r = call("post", "/build-pc/check", {"items": [{"id": "main-b650m"}, {"id": "ram-kingston-fury-16gb"}]}, expect=200)
assert any(x["rule"] == "BR-R3" and x["level"] == "warning" for x in r["results"]), r
r = call("post", "/build-pc/check", {"items": [{"id": "cpu-i5-14600k"}, {"id": "vga-rtx4070ti"}, {"id": "psu-generic-550w"}]}, expect=200)
assert not any(x["rule"] == "BR-R4" for x in r["results"]), r  # 125+285=410W <= 440W: hợp lệ (đúng ví dụ báo cáo)
r = call("post", "/build-pc/check", {"items": [{"id": "cpu-i5-14600k"}, {"id": "vga-rtx4070ti", "qty": 2}, {"id": "psu-generic-550w"}]}, expect=200)
assert any(x["rule"] == "BR-R4" and x["level"] == "error" for x in r["results"]), r  # 695W > 440W
r = call("post", "/build-pc/check", {"items": [{"id": "main-b760m"}, {"id": "case-mini-itx"}]}, expect=200)
assert any(x["rule"] == "BR-R5" and x["level"] == "error" for x in r["results"]), r
call("post", "/build-pc", {"name": "Thử", "items": [{"id": "cpu-r7-7800x3d"}, {"id": "main-b760m"}]}, expect=422)
b = call("post", "/build-pc", {"name": "Bộ PC OK", "items": [{"id": "cpu-i5-14600k"}, {"id": "main-b760m"}, {"id": "ram-corsair-ddr4"}]}, token=kh1, expect=201)
call("get", "/build-pc", token=kh1, expect=200)
call("get", f"/build-pc/{b['buildId']}", token=kh1, expect=200)

print("\nTỔNG KẾT:", "TẤT CẢ ĐẠT" if not fails else f"{len(fails)} LỖI")
sys.exit(1 if fails else 0)
