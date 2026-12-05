-- =====================================================================
-- CƠ SỞ DỮ LIỆU WEBSITE BÁN HÀNG & PHỤ KIỆN MÁY TÍNH NHT PC (nht_pc)
-- Mật khẩu demo của mọi tài khoản mẫu: 123456 (lưu dạng hash PBKDF2 của Django).
-- =====================================================================

DROP DATABASE IF EXISTS nht_pc;
CREATE DATABASE nht_pc CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE nht_pc;

-- ---------------------------------------------------------------------
-- 1. users: gộp Khách hàng (KH01...), Nhân viên (NV001...), Quản trị (AD01)
--    Frontend đăng nhập bằng: Customer = email hoặc SĐT; Staff = email hoặc mã NV;
--    Admin = email. Vì vậy bỏ username, thêm user_code, phone, address, department.
-- ---------------------------------------------------------------------
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    user_code VARCHAR(20) NOT NULL UNIQUE,          -- KH01, NV001, AD01
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    phone VARCHAR(20) UNIQUE,                       -- khách hàng: bắt đầu bằng 0, 10-11 số, không trùng
    address VARCHAR(255),                           -- địa chỉ nhận hàng mặc định (customer-register)
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('Customer', 'Staff', 'Admin') NOT NULL DEFAULT 'Customer',
    department VARCHAR(100) NULL,                   -- chỉ Staff: Bán hàng & Đơn hàng / Kho linh kiện / Bảo hành & CSKH
    is_active BOOLEAN NOT NULL DEFAULT TRUE,        -- FALSE = tài khoản bị khóa
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. staff_permissions: tab "Phân quyền Nhân viên" (admin.html) - orders/stock/support/editPrice
CREATE TABLE staff_permissions (
    user_id INT PRIMARY KEY,
    can_process_orders BOOLEAN NOT NULL DEFAULT TRUE,   -- orders
    can_manage_stock BOOLEAN NOT NULL DEFAULT TRUE,     -- stock
    can_handle_support BOOLEAN NOT NULL DEFAULT TRUE,   -- support
    can_edit_price BOOLEAN NOT NULL DEFAULT TRUE,       -- editPrice (staff.html mặc định bật; Admin có thể tắt)
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- ---------------------------------------------------------------------
-- 3. categories: 2 cấp. Cấp 1: DM01 PC Build sẵn, DM02 Linh kiện PC, DM03 Màn hình & Gear
--    Cấp 2: nhóm con (pc-gaming, vga, cpu, keyboard...) như tab Quản lý Danh mục
-- ---------------------------------------------------------------------
CREATE TABLE categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    parent_id INT NULL,
    category_code VARCHAR(30) NOT NULL UNIQUE,      -- DM01..DM03 hoặc pc-gaming, vga...
    name VARCHAR(100) NOT NULL,
    description TEXT,
    FOREIGN KEY (parent_id) REFERENCES categories(category_id) ON DELETE CASCADE
);

-- ---------------------------------------------------------------------
-- 4. products
--    product_code: mã admin (NTH01, VGA4070...). slug: id dùng ở frontend (pc-gaming-nth01...).
--    stock_quantity: tồn kho hiển thị ở trang chủ/chi tiết. Staff và Admin có thể sửa trực tiếp
--    (staff.html: 'Cập nhật tồn kho'); stock = 0 thì trang chi tiết khóa nút mua.
--    Với hàng quản lý Serial/IMEI, Admin thêm/xóa mã thì stock theo số serial In_Stock.
--    Thông số kỹ thuật dạng bảng (CPU, RAM, Bảo hành...) nằm ở product_specs.
--    Các cột socket..form_factor phục vụ 05 quy tắc kiểm tra tương thích Build PC.
-- ---------------------------------------------------------------------
CREATE TABLE products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_code VARCHAR(50) NOT NULL UNIQUE,
    slug VARCHAR(100) NOT NULL UNIQUE,
    category_id INT,
    component_type ENUM('PC','CPU','Mainboard','RAM','VGA','SSD','PSU','Cooler','Case','Monitor','Gear','Other') NOT NULL DEFAULT 'Other',
    name VARCHAR(255) NOT NULL,
    price DECIMAL(12, 2) NOT NULL,
    old_price DECIMAL(12, 2) NULL,                  -- giá gạch ngang
    badge VARCHAR(30) NULL,                         -- Hot / Sale / New / VIP / Best Seller
    stock_quantity INT NOT NULL DEFAULT 0,
    warranty_months INT NOT NULL DEFAULT 36,
    rating_avg DECIMAL(2, 1) NULL,                  -- số sao hiển thị (★)
    review_count INT NOT NULL DEFAULT 0,
    short_specs VARCHAR(255) NULL,                  -- mô tả ngắn 1 dòng ở bảng Admin/Staff (vd: i5-12400F · 16GB DDR4 · RTX 3060)
    description TEXT,
    image_url VARCHAR(500),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    -- Thông số Build PC
    socket VARCHAR(30),                             -- CPU / Mainboard (LGA 1700, AM5...)
    ram_type VARCHAR(10),                           -- RAM / Mainboard (DDR4, DDR5)
    bus_speed INT,                                  -- Bus thực tế của RAM (MHz)
    max_bus INT,                                    -- Bus tối đa Mainboard/CPU hỗ trợ (MHz)
    tdp INT,                                        -- CPU/VGA (W)
    psu_wattage INT,                                -- PSU (W)
    form_factor VARCHAR(20),                        -- Mainboard: ATX / Micro-ATX / Mini-ITX
    supported_form_factors VARCHAR(100),            -- Case: danh sách form factor hỗ trợ
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE SET NULL,
    INDEX idx_products_category (category_id),
    INDEX idx_products_type (component_type)
);

-- 5. product_specs: bảng thông số trên trang chi tiết (product.html: specs [[tên, giá trị]...])
CREATE TABLE product_specs (
    spec_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    spec_name VARCHAR(100) NOT NULL,
    spec_value VARCHAR(255) NOT NULL,
    sort_order INT NOT NULL DEFAULT 0,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- 6. product_images: thư viện ảnh (product.html: gallery)
CREATE TABLE product_images (
    image_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    image_url VARCHAR(500) NOT NULL,
    sort_order INT NOT NULL DEFAULT 0,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- ---------------------------------------------------------------------
-- 7. vouchers (frontend: KHUYENMAIPC giảm 500.000đ, tối đa bằng tổng tiền hàng)
-- ---------------------------------------------------------------------
CREATE TABLE vouchers (
    voucher_id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(50) NOT NULL UNIQUE,
    discount_value DECIMAL(12, 2) NOT NULL,
    discount_type ENUM('Percent', 'Amount') NOT NULL,
    max_discount_amount DECIMAL(12, 2) NULL,
    min_order_value DECIMAL(12, 2) NOT NULL DEFAULT 0,
    quantity INT NOT NULL DEFAULT 1,
    expiry_date DATETIME NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

-- 8-9. Giỏ hàng (frontend đang lưu localStorage 'nthpc_cart'; bảng dùng khi chuyển sang Django)
CREATE TABLE carts (
    cart_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE cart_items (
    cart_item_id INT AUTO_INCREMENT PRIMARY KEY,
    cart_id INT NOT NULL,
    product_id INT NOT NULL,
    variant VARCHAR(255) NOT NULL DEFAULT 'Chính hãng · Bảo hành 36 tháng',
    quantity INT NOT NULL DEFAULT 1,
    UNIQUE KEY uq_cart_product (cart_id, product_id, variant),
    FOREIGN KEY (cart_id) REFERENCES carts(cart_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- ---------------------------------------------------------------------
-- 10. orders
--    order_code: mã hiển thị dạng #NTH202689. user_id NULL = khách vãng lai (checkout không bắt buộc đăng nhập).
--    payment_method: checkout.html có 2 lựa chọn COD / VietQR.
--    status khớp 4 trạng thái giao diện: Chờ xác nhận / Đang giao / Hoàn thành / Đã hủy.
-- ---------------------------------------------------------------------
CREATE TABLE orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    order_code VARCHAR(20) NOT NULL UNIQUE,
    user_id INT NULL,
    voucher_id INT NULL,
    recipient_name VARCHAR(100) NOT NULL,
    recipient_phone VARCHAR(20) NOT NULL,
    recipient_email VARCHAR(100) NULL,
    shipping_district VARCHAR(100) NOT NULL,
    shipping_address VARCHAR(255) NOT NULL,
    total_amount DECIMAL(12, 2) NOT NULL,           -- tổng tiền hàng gốc
    discount_amount DECIMAL(12, 2) NOT NULL DEFAULT 0,
    final_amount DECIMAL(12, 2) NOT NULL,           -- khách phải trả
    status ENUM('Pending', 'Shipping', 'Completed', 'Cancelled') NOT NULL DEFAULT 'Pending',
    payment_method ENUM('COD', 'VietQR') NOT NULL DEFAULT 'COD',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (voucher_id) REFERENCES vouchers(voucher_id) ON DELETE SET NULL,
    INDEX idx_orders_user (user_id),
    INDEX idx_orders_status (status)
);

-- 11. order_items
CREATE TABLE order_items (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NULL,
    variant VARCHAR(255) NOT NULL DEFAULT 'Chính hãng · Bảo hành 36 tháng',
    quantity INT NOT NULL,
    price_at_purchase DECIMAL(12, 2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE SET NULL
);

-- ---------------------------------------------------------------------
-- 12. serial_items: mã ID từng thiết bị (admin.html: unitIds, ví dụ NTH01-001).
--     order_item_id NULL khi còn trong kho. Hạn bảo hành hiển thị ở tab "Bảo hành điện tử".
-- ---------------------------------------------------------------------
CREATE TABLE serial_items (
    serial_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    order_item_id INT NULL,
    serial_number VARCHAR(100) NOT NULL UNIQUE,
    status ENUM('In_Stock', 'Sold', 'In_Warranty', 'Broken') NOT NULL DEFAULT 'In_Stock',
    import_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sold_date DATETIME NULL,
    warranty_end_date DATE NULL,                    -- = sold_date + products.warranty_months
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
    FOREIGN KEY (order_item_id) REFERENCES order_items(order_item_id) ON DELETE SET NULL,
    INDEX idx_serial_product_status (product_id, status)
);

-- 13-14. build_pcs / build_pc_items: cấu hình Build PC lưu của khách (kiểm tra 05 quy tắc ở backend)
CREATE TABLE build_pcs (
    build_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    build_name VARCHAR(150) NOT NULL DEFAULT 'Cấu hình PC mới',
    total_price DECIMAL(12, 2) NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL
);

CREATE TABLE build_pc_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    build_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    FOREIGN KEY (build_id) REFERENCES build_pcs(build_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- ---------------------------------------------------------------------
-- 15. support_tickets: thay cho warranty_tickets. Staff "Phiếu bảo hành & Yêu cầu tư vấn" (#BH-104, #TV-209,
--     #DT-088) và form liên hệ (contact.html) dùng chung một bảng; khách vãng lai gửi được nên
--     có contact_name/phone/email, user_id và serial_id có thể NULL.
-- ---------------------------------------------------------------------
CREATE TABLE support_tickets (
    ticket_id INT AUTO_INCREMENT PRIMARY KEY,
    ticket_code VARCHAR(20) NOT NULL UNIQUE,
    ticket_type ENUM('Warranty', 'Consulting', 'Return', 'Order_Lookup', 'Other') NOT NULL,
    -- Warranty = Bảo hành tận nơi/kỹ thuật; Consulting = Tư vấn cấu hình; Return = Đổi trả 30 ngày
    user_id INT NULL,
    contact_name VARCHAR(100) NOT NULL,
    contact_phone VARCHAR(20) NOT NULL,
    contact_email VARCHAR(100) NULL,
    serial_id INT NULL,
    staff_id INT NULL,
    detail TEXT NOT NULL,
    resolution_notes TEXT NULL,
    status ENUM('Received', 'Processing', 'Resolved') NOT NULL DEFAULT 'Received',
    -- Received = Mới tiếp nhận; Processing = Đang xử lý; Resolved = Đã hoàn tất
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at DATETIME NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (serial_id) REFERENCES serial_items(serial_id) ON DELETE SET NULL,
    FOREIGN KEY (staff_id) REFERENCES users(user_id) ON DELETE SET NULL,
    INDEX idx_tickets_status (status)
);

-- 16. reviews (frontend đã hiển thị số sao và số đánh giá; products.rating_avg/review_count là giá trị tổng hợp)
CREATE TABLE reviews (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    user_id INT NOT NULL,
    rating TINYINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);