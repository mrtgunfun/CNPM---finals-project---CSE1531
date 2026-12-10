# Backend NHT PC (Django + MySQL)

Backend cho website **NHT PC**, viết đúng theo báo cáo BTL (Django, mô hình MVT, MySQL, 04 tác nhân Guest / Customer / Staff / Admin)
và khớp từng bảng trong `Script_NHT_PC.sql`. API trả JSON, tên trường giữ giống dữ liệu frontend đang dùng
(`id` = slug, `oldPrice`, `img`, `gallery`, `specs`, trạng thái đơn tiếng Việt...) nên dễ thay thế `localStorage`.

## 1. Cài đặt (Windows / macOS / Linux)

```bash
# 1) Tạo database (UTF-8 bắt buộc để không lỗi tiếng Việt)
mysql -u root -p --default-character-set=utf8mb4 < Script_NHT_PC.sql
# (tùy chọn) bổ sung dữ liệu TDP/Socket/Case để Build PC kiểm tra đủ 5 quy tắc
mysql -u root -p --default-character-set=utf8mb4 nht_pc < backend/sql/02_buildpc_data_patch.sql

# 2) Tạo và kích hoạt môi trường ảo
cd backend
python -m venv venv

# Windows PowerShell:
# .\venv\Scripts\Activate.ps1
# Nếu PowerShell chặn script, chạy một lần:
# Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
# rồi kích hoạt lại.

# Windows Command Prompt:
# venv\Scripts\activate.bat

# macOS / Linux:
# source venv/bin/activate

# Sau khi prompt có tiền tố (venv), cài thư viện:
python -m pip install -r requirements.txt

# 3) Cấu hình kết nối
# Windows PowerShell:
Copy-Item .env.example .env
# Windows Command Prompt:
# copy .env.example .env
# macOS / Linux:
# cp .env.example .env
# Sau đó sửa DB_USER / DB_PASSWORD trong .env cho đúng MySQL của bạn.
# .env.example dùng password 123456; nếu MySQL của bạn dùng mật khẩu khác,
# phải thay DB_PASSWORD bằng mật khẩu thực tế.

# 4) Chạy
python manage.py runserver
```

Nếu chạy bị lỗi `Access denied for user 'root'@'localhost' (using password: YES)`:

1. Kiểm tra lại `DB_USER` và `DB_PASSWORD` trong `.env`.
2. Thử đăng nhập MySQL bằng chính thông tin đó:
   `mysql -u root -p`
3. Nếu mật khẩu MySQL đã thay đổi, cập nhật `DB_PASSWORD` trong `.env`.
4. Nếu muốn dùng tài khoản MySQL khác, cập nhật cả `DB_USER` và `DB_PASSWORD`
   và bảo đảm tài khoản đó có quyền truy cập database `nht_pc`.

Sau khi sửa `.env`, khởi động lại `python manage.py runserver`.

Mở http://127.0.0.1:8000/ — Django phục vụ luôn thư mục `../frontend` (đặt `SERVE_FRONTEND=0` để tắt).
Không cần `migrate`: model đặt `managed = False` bám theo bảng có sẵn, xác thực dùng token ký nên không cần bảng session.

Kiểm thử nhanh (ghi dữ liệu thử vào DB, nên chạy trên DB demo; nạp lại script SQL để reset):

```bash
python tests/smoke_test.py
```

Tài khoản demo (mật khẩu `123456`): `admin@nthpc.vn` (Admin), `nhanvien@nthpc.vn` / `NV001` (Staff), `nguyenvanan@gmail.com` (Customer).

## 2. Xác thực & phân quyền

- `POST /api/auth/login` `{account, password, role}` với `role` = `customer` (email/SĐT) | `staff` (email/mã NV) | `admin` (email) → `{token, user}`.
- Gửi token ở mọi request cần đăng nhập: `Authorization: Bearer <token>` (hết hạn sau `TOKEN_TTL`, mặc định 12 giờ).
  Tài khoản bị khóa hoặc vừa đổi mật khẩu thì token cũ vô hiệu ngay (NFR-S05). Mật khẩu băm PBKDF2 của Django (NFR-S01).
- Vì dùng Bearer token chứ không dùng cookie nên không cần CSRF token; truy vấn qua ORM (chống SQL Injection).
- Nhân viên chỉ làm được nhóm thao tác Admin đã cấp (`orders`, `stock`, `support`, `editPrice`) — lưu ở `staff_permissions`.

## 3. Danh sách API

Lỗi trả dạng `{"error": "...", "code": "...", "fields": {"phone": "..."}}` kèm mã HTTP phù hợp (400/401/403/404/409/422).

| Nhóm | Endpoint | Ghi chú / yêu cầu báo cáo |
|---|---|---|
| Auth | `POST /auth/register`, `/auth/login`, `/auth/logout`, `/auth/change-password`; `GET/PUT /auth/me` | FR-G08, G09, C01, C05, S01, A01 |
| Danh mục | `GET /categories` | cây 2 cấp + số sản phẩm |
| Sản phẩm | `GET /products` (`q, group=pc\|linh-kien\|gear, category, type, brand, min_price, max_price, in_stock, usage, cpu, vga, sort=popular\|price_asc\|price_desc\|newest\|rating, page, page_size`) | FR-G01, G02 |
| | `GET /products/<slug>`, `/products/<slug>/related` | FR-G03 |
| Đánh giá | `GET/POST /products/<slug>/reviews` | chỉ khách đã nhận hàng mới được đánh giá |
| Giỏ & voucher | `POST /cart/quote`, `POST /vouchers/validate` | FR-G04, G05; tính theo **giá trong DB** |
| | `GET/PUT/DELETE /cart`, `POST /cart/items`, `PATCH/DELETE /cart/items/<id>` | giỏ lưu server (Customer) |
| Đặt hàng | `POST /orders` (khách vãng lai hoặc đã đăng nhập) | FR-G06, BR-01, BR-02; COD / VietQR |
| Khách hàng | `GET /me/orders`, `/me/orders/<code>`, `POST /me/orders/<code>/cancel` | FR-C02, C03, C06 (`#` viết `%23`, hoặc bỏ `#`) |
| | `GET /me/warranty`, `GET /warranty/lookup?serial=` | FR-C04, BR-04 |
| Build PC | `GET /build-pc/components`, `POST /build-pc/check`, `GET/POST /build-pc`, `GET/DELETE /build-pc/<id>` | FR-G07, BR-R1..R5 |
| Liên hệ | `POST /support-tickets` | FR-G10 |
| Nhân viên/Admin | `GET /manage/overview` | FR-S02 |
| | `GET /manage/orders`, `GET /manage/orders/<code>`, `PATCH /manage/orders/<code>/status` | FR-S03, A05 (quyền `orders`) |
| | `GET /manage/inventory`, `PATCH /manage/products/<slug>/stock`, `PATCH .../price` | FR-S05 (quyền `stock`, `editPrice`) |
| | `GET/POST /manage/products/<slug>/serials`, `DELETE /manage/serials/<serial>` | FR-S04, BR-03 |
| | `GET /manage/tickets`, `PATCH /manage/tickets/<code>` | FR-S06 (quyền `support`) |
| Admin | `GET /admin/dashboard`, `GET /admin/reports?months=6&include=all` | FR-A02, A09 |
| | `GET/POST /admin/products`, `GET/PUT/DELETE /admin/products/<slug>` | FR-A03 (DELETE là xóa mềm) |
| | `GET/POST /admin/categories`, `PUT/DELETE /admin/categories/<code>` | FR-A04 |
| | `GET /admin/customers`, `PATCH /admin/customers/<KHxx>/active` | FR-A06 |
| | `GET/POST /admin/staff`, `PATCH/DELETE /admin/staff/<NVxxx>`, `GET/PUT /admin/staff/permissions` | FR-A07 (PUT chung áp cho mọi nhân viên, khớp admin.html) |
| | `GET/POST /admin/vouchers`, `PUT/DELETE /admin/vouchers/<id>` | FR-A08 |

### Ví dụ đặt hàng

```json
POST /api/orders
{ "items": [{"id": "pc-gaming-nth01", "qty": 1}],
  "voucher": "KHUYENMAIPC", "payment": "COD",
  "recipient": {"name": "Nguyễn Văn An", "phone": "0912345678", "email": "an@gmail.com",
                "district": "Hoàng Mai", "address": "Số 12 Nghiêm Xuân Yêm"} }
```

## 4. Quy tắc nghiệp vụ đã cài đặt

- **BR-01** Đơn mới luôn `Chờ xác nhận`. Chuyển trạng thái hợp lệ: Chờ xác nhận → Đang giao | Đã hủy; Đang giao → Hoàn thành | Đã hủy. Hoàn thành / Đã hủy là trạng thái cuối.
- **Tồn kho**: `products.stock_quantity` là số lượng *còn bán được*. Đặt hàng trừ ngay (trong transaction, khóa dòng `SELECT ... FOR UPDATE` nên không bán quá tồn); hủy đơn cộng lại; hoàn voucher.
- **BR-02** Voucher: kiểm tra còn hiệu lực, hạn dùng, lượt dùng, giá trị đơn tối thiểu; hỗ trợ giảm tiền cố định hoặc %, có trần.
- **BR-03/04** Khi đơn chuyển sang *Đang giao*, hệ thống tự gán Serial/IMEI (FIFO) cho các mặt hàng có quản lý serial, ghi `sold_date` và `warranty_end_date = ngày xuất + warranty_months`. Thiếu serial trong kho → lỗi 409 để nhân viên nhập kho. Hoàn thành → serial chuyển `In_Warranty`; hủy đơn → serial trả về `In_Stock`.
  Nhập thêm serial tự cộng tồn kho; xóa serial còn trong kho tự trừ tồn.
- **BR-06** Email, SĐT khách là duy nhất; tài khoản khóa không đăng nhập được.
- **05 quy tắc Build PC** (`shop/compat.py`): BR-R1 Socket, BR-R2 chuẩn RAM, BR-R3 Bus RAM (cảnh báo), BR-R4 TDP ≤ 80% công suất nguồn, BR-R5 Form Factor Mainboard ↔ Case. Lỗi → `POST /build-pc` trả 422 (chặn); cảnh báo vẫn cho phép. Nếu linh kiện thiếu dữ liệu, kết quả là cảnh báo "thiếu dữ liệu" thay vì báo sai.

## 5. Nối frontend

1. Chép `frontend_patch/assets/js/api.js` vào `frontend/assets/js/api.js` và nạp trước `main.js`.
2. `api.js` vẫn ghi các khóa sessionStorage cũ (`nthpc_customer_auth`, `nthpc_customer_user`, `nthpc_admin_auth`, `nthpc_role`...) nên các trang chưa sửa vẫn chạy.
3. Thay dần `localStorage` bằng API, theo thứ tự ưu tiên:

| Trang | Thay thế |
|---|---|
| `customer-login.html` / `customer-register.html` | `NTHApi.login('customer', account, pass)` / `NTHApi.register({...})` thay cho `nthpc_customers` |
| `admin-login.html` | `NTHApi.login(currentRole, account, pass)` (`'admin'` hoặc `'staff'`) |
| `checkout.html` | `NTHApi.createOrder({...})` thay cho ghi `nthpc_orders`; mã đơn lấy từ phản hồi (`order.id`) |
| `cart.html` | `NTHApi.quote(items, code)` để lấy tạm tính / giảm giá chuẩn từ server |
| `customer-orders.html` | `NTHApi.myOrders()` (đã có `itemDetails`, `subtotal`, `discount`, `total`, `date`), `NTHApi.myWarranty()`, `NTHApi.updateProfile()` |
| `staff.html` | `/manage/orders`, `/manage/inventory`, `/manage/tickets` |
| `admin.html` | `/admin/*` |
| `pc-build.html`, `linh-kien.html`, `product.html`, `index.html` | `NTHApi.products({...})`, `NTHApi.product(slug)` thay cho mảng cứng trong JS |
| `contact.html` | `NTHApi.sendTicket({name, phone, email, type, message})` |

## 6. Cấu trúc thư mục

```
backend/
  manage.py, requirements.txt, .env.example
  config/             cấu hình Django đang được manage.py sử dụng
  accounts/           xác thực và tài khoản
  catalog/            danh mục và sản phẩm
  orders/             giỏ hàng và đặt hàng
  builder/            xây dựng cấu hình PC
  support/            hỗ trợ khách hàng
  sql/02_buildpc_data_patch.sql
  tests/smoke_test.py
  frontend_patch/assets/js/api.js
```

## 7. Hạn chế đã biết

- Phiên bản MVP chạy localhost; VietQR chỉ là lựa chọn ghi nhận trong đơn (chưa tích hợp cổng thanh toán thật).
- Token là stateless nên `logout` chỉ xóa token ở trình duyệt; muốn thu hồi tức thì cần đổi mật khẩu hoặc khóa tài khoản.
- Cột `category_code` của danh mục con được dùng làm khóa lọc (`pc-gaming`, `vga`...); `cat` của sản phẩm suy ra từ `component_type`.
