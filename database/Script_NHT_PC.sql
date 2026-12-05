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

-- =====================================================================
-- DỮ LIỆU MẪU (lấy từ frontend)
-- =====================================================================

-- Danh mục
INSERT INTO categories (category_code, name, description) VALUES
('DM01', 'PC Build sẵn', 'PC Gaming, PC Văn phòng & Mini PC, PC Đồ họa & Workstation'),
('DM02', 'Linh kiện PC', 'CPU, VGA, Mainboard, RAM, SSD, Nguồn, Tản nhiệt'),
('DM03', 'Màn hình & Gear', 'Màn hình 144Hz-240Hz, Bàn phím cơ, Chuột, Tai nghe');

INSERT INTO categories (parent_id, category_code, name) VALUES
((SELECT c.category_id FROM (SELECT category_id FROM categories WHERE category_code='DM01') c), 'pc-gaming', 'PC Gaming'),
((SELECT c.category_id FROM (SELECT category_id FROM categories WHERE category_code='DM01') c), 'pc-office', 'PC Văn phòng & Mini PC'),
((SELECT c.category_id FROM (SELECT category_id FROM categories WHERE category_code='DM01') c), 'pc-workstation', 'PC Đồ họa & Workstation'),
((SELECT c.category_id FROM (SELECT category_id FROM categories WHERE category_code='DM02') c), 'vga', 'VGA - Card đồ họa'),
((SELECT c.category_id FROM (SELECT category_id FROM categories WHERE category_code='DM02') c), 'cpu', 'CPU - Vi xử lý'),
((SELECT c.category_id FROM (SELECT category_id FROM categories WHERE category_code='DM02') c), 'mainboard', 'Mainboard - Bo mạch chủ'),
((SELECT c.category_id FROM (SELECT category_id FROM categories WHERE category_code='DM02') c), 'ram', 'RAM - Bộ nhớ trong'),
((SELECT c.category_id FROM (SELECT category_id FROM categories WHERE category_code='DM02') c), 'ssd', 'Ổ cứng SSD NVMe'),
((SELECT c.category_id FROM (SELECT category_id FROM categories WHERE category_code='DM02') c), 'psu-cooler', 'Nguồn & Tản nhiệt'),
((SELECT c.category_id FROM (SELECT category_id FROM categories WHERE category_code='DM03') c), 'monitor', 'Màn hình máy tính'),
((SELECT c.category_id FROM (SELECT category_id FROM categories WHERE category_code='DM03') c), 'keyboard', 'Bàn phím cơ'),
((SELECT c.category_id FROM (SELECT category_id FROM categories WHERE category_code='DM03') c), 'mouse-headset', 'Chuột & Tai nghe Gaming');

-- Tài khoản mẫu (mật khẩu 123456)
INSERT INTO users (user_code, full_name, email, phone, address, password_hash, role, department, is_active) VALUES
('AD01',  'Quản trị viên', 'admin@nthpc.vn', NULL, NULL, 'pbkdf2_sha256$870000$X9fLqWrgZKxF$BHOcr31icSJehA8ajm2u0szo96H8Wg1NfbjIkjT1ibI=', 'Admin', NULL, TRUE),
('NV001', 'Nhân viên bán hàng', 'nhanvien@nthpc.vn', NULL, NULL, 'pbkdf2_sha256$870000$EA35U5qcu0wH$0KZHU/gG6eLvK2UfP0F3Ok9BnHbnkSBUFv9eHgi/O4w=', 'Staff', 'Bán hàng & Đơn hàng', TRUE),
('KH01',  'Nguyễn Văn An', 'nguyenvanan@gmail.com', '0912345678', 'Số 18 Ngõ 120 Trường Chinh, Đống Đa, Hà Nội', 'pbkdf2_sha256$870000$ZqG0fxdxnIIY$jzrY6Bzqyf48fEocHy5+rO6NQ70RqAhGW+eNeYgQPb8=', 'Customer', NULL, TRUE),
('KH02',  'Trần Minh Quân', 'minhquan.tran@gmail.com', '0987654321', 'Tòa A2 Chung cư Imperia Garden, Thanh Xuân, Hà Nội', 'pbkdf2_sha256$870000$3K2mrFtkv7xG$K7dRxBDbunr2mkia1In/HQKaQgivTbHu836FfTHEXM8=', 'Customer', NULL, TRUE),
('KH03',  'Lê Thu Hà', 'thuhale99@gmail.com', '0904112233', 'Số 45 Đường Nghiêm Xuân Yêm, Hoàng Mai, Hà Nội', 'pbkdf2_sha256$870000$endNQ75XxCWa$ekx5zWwF17Wa9DFWSgwif8QTd3vOvQkQzyNjkJQ1zgc=', 'Customer', NULL, TRUE),
('KH04',  'Tài khoản Spam Demo', 'spam.test@gmail.com', '0900000000', 'Hà Nội', 'pbkdf2_sha256$870000$QtfTzy9Idpru$CRX8PSye+bRcAKFPgVp5sW7oWVVsCPTB1/5USOghuK8=', 'Customer', NULL, FALSE);

INSERT INTO staff_permissions (user_id, can_process_orders, can_manage_stock, can_handle_support, can_edit_price)
SELECT user_id, TRUE, TRUE, TRUE, TRUE FROM users WHERE user_code = 'NV001';

-- Voucher
INSERT INTO vouchers (code, discount_value, discount_type, max_discount_amount, min_order_value, quantity, expiry_date) VALUES
('KHUYENMAIPC', 500000, 'Amount', NULL, 0, 1000, '2027-12-31 23:59:59');

-- Sản phẩm: 18 PC build sẵn + 10 linh kiện + 6 gear/màn hình (theo product.html) + 1 chuột Razer (theo main.js)
-- Các cột Build PC chưa có trong frontend (max_bus, form_factor, supported_form_factors) để NULL, Admin bổ sung khi nhập hàng.
INSERT INTO products (product_code, slug, category_id, component_type, name, price, old_price, badge, stock_quantity, warranty_months, rating_avg, review_count, description, image_url, socket, ram_type, bus_speed, tdp, psu_wattage) VALUES
('NTH01','pc-gaming-nth01',(SELECT category_id FROM categories WHERE category_code='pc-gaming'),'PC','PC Gaming NTH-01 (i5 12400F / 16GB / RTX 3060)',14990000,16500000,'Hot',15,36,5.0,24,'Cấu hình PC Gaming quốc dân chiến mượt các tựa game eSports và AAA ở độ phân giải Full HD High/Ultra Settings.','https://images.pexels.com/photos/33693626/pexels-photo-33693626.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH02','pc-office-nth02',(SELECT category_id FROM categories WHERE category_code='pc-office'),'PC','PC Office NTH-02 (i3 12100 / 8GB / 256GB SSD)',6490000,7200000,'Sale',25,36,4.0,45,'Bộ máy tính văn phòng bền bỉ, khởi động Windows trong 5 giây, xử lý mượt Word, Excel, kế toán và học tập trực tuyến.','https://images.pexels.com/photos/31854223/pexels-photo-31854223.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH03','pc-creator-nth03',(SELECT category_id FROM categories WHERE category_code='pc-workstation'),'PC','PC Creator NTH-03 (i7 13700K / 32GB / RTX 4070)',32990000,NULL,NULL,5,36,5.0,18,'Cấu hình chuyên dụng cho dựng phim 4K Premiere, After Effects, Blender và thiết kế 3D chuyên sâu.','https://images.pexels.com/photos/33644852/pexels-photo-33644852.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH04','pc-gaming-nth04',(SELECT category_id FROM categories WHERE category_code='pc-gaming'),'PC','PC Gaming NTH-04 (Ryzen 5 7600 / 16GB / RX 7600)',17490000,18990000,NULL,8,36,5.0,31,'Nền tảng AMD AM5 DDR5 đời mới, tối ưu FPS cao trong Valorant, CS2, PUBG và dễ dàng nâng cấp về sau.','https://images.pexels.com/photos/38388050/pexels-photo-38388050.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH05','pc-mini-nth05',(SELECT category_id FROM categories WHERE category_code='pc-office'),'PC','Mini PC NTH-05 (i5 13400 / 16GB / 512GB SSD)',11290000,NULL,'New',18,36,5.0,19,'Thiết kế siêu nhỏ gọn tiết kiệm diện tích bàn làm việc, tích hợp đầy đủ Wi-Fi 6 và Bluetooth.','https://images.pexels.com/photos/32755751/pexels-photo-32755751.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH06','pc-gaming-corei9',(SELECT category_id FROM categories WHERE category_code='pc-workstation'),'PC','PC Workstation NTH-06 (i9 14900K / 64GB / RTX 4090)',54990000,59990000,'VIP',3,36,5.0,14,'Siêu máy trạm đỉnh cao cho huấn luyện AI, render 3D nặng và gaming 4K Max Settings không giới hạn.','https://images.pexels.com/photos/34552793/pexels-photo-34552793.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH07','pc-gaming-nth07',(SELECT category_id FROM categories WHERE category_code='pc-gaming'),'PC','PC Gaming NTH-07 (i5 13400F / 16GB / RTX 4060)',18490000,19990000,'Hot',12,36,5.0,39,'Hiệu năng gaming thế hệ mới với công nghệ DLSS 3 Frame Generation giúp tăng gấp đôi khung hình.','https://images.pexels.com/photos/36619505/pexels-photo-36619505.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH08','pc-gaming-nth08',(SELECT category_id FROM categories WHERE category_code='pc-gaming'),'PC','PC Gaming NTH-08 (i5 14400F / 32GB / RTX 4060 Ti)',22490000,24200000,'Sale',9,36,5.0,27,'Sẵn sàng 32GB RAM đa nhiệm vừa chơi game nặng vừa livestream, chỉnh sửa video mượt mà.','https://images.pexels.com/photos/34301928/pexels-photo-34301928.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH09','pc-office-nth09',(SELECT category_id FROM categories WHERE category_code='pc-office'),'PC','PC Office NTH-09 (i3 13100 / 16GB / 512GB NVMe)',7890000,NULL,NULL,30,36,4.0,52,'Nâng cấp sẵn 16GB RAM và 512GB NVMe cho phép mở hàng chục tab trình duyệt cùng lúc không giật lag.','https://images.pexels.com/photos/33475244/pexels-photo-33475244.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH10','pc-gaming-nth10',(SELECT category_id FROM categories WHERE category_code='pc-gaming'),'PC','PC Gaming NTH-10 (Ryzen 7 7700X / 32GB / RTX 4070)',28990000,31500000,'Hot',7,36,5.0,21,'Cỗ máy chiến game 2K 165Hz+ với sức mạnh từ Ryzen 7 7700X và RTX 4070.','https://images.pexels.com/photos/39466026/pexels-photo-39466026.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH11','pc-creator-nth11',(SELECT category_id FROM categories WHERE category_code='pc-workstation'),'PC','PC Creator NTH-11 (i7 14700K / 32GB / RTX 4070 Ti)',38990000,41990000,'New',4,36,5.0,11,'20 nhân 28 luồng kết hợp RTX 4070 Ti giúp rút ngắn tối đa thời gian xuất file video và render 3D.','https://images.pexels.com/photos/20860011/pexels-photo-20860011.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH12','pc-gaming-nth12',(SELECT category_id FROM categories WHERE category_code='pc-gaming'),'PC','PC Gaming NTH-12 (Ryzen 5 5600 / 16GB / RTX 3060)',13490000,14900000,'Sale',16,36,5.0,63,'Tỷ lệ hiệu năng trên giá thành tốt nhất phân khúc dưới 14 triệu cho game thủ.','https://images.pexels.com/photos/32239563/pexels-photo-32239563.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH13','pc-office-nth13',(SELECT category_id FROM categories WHERE category_code='pc-office'),'PC','PC Office NTH-13 (i5 12400 / 16GB / 512GB SSD)',9490000,10490000,NULL,22,36,5.0,34,'PC văn phòng cao cấp chạy tốt cả Photoshop 2D, AutoCAD cơ bản và xử lý dữ liệu lớn.','https://images.pexels.com/photos/8297862/pexels-photo-8297862.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH14','pc-gaming-nth14',(SELECT category_id FROM categories WHERE category_code='pc-gaming'),'PC','PC Gaming NTH-14 (i7 13700F / 32GB / RTX 4060 Ti)',26790000,NULL,NULL,10,36,5.0,16,'Cân bằng hoàn hảo giữa chơi game FPS cao và làm việc đa nhiệm nặng.','https://images.pexels.com/photos/30469968/pexels-photo-30469968.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH15','pc-creator-nth15',(SELECT category_id FROM categories WHERE category_code='pc-workstation'),'PC','PC Creator NTH-15 (Ryzen 7 7800X3D / 32GB / RTX 4070 Ti)',37490000,39900000,'Hot',6,36,5.0,29,'Sở hữu CPU gaming 3D V-Cache hàng đầu thế giới kết hợp RTX 4070 Ti mạnh mẽ.','https://images.pexels.com/photos/33693786/pexels-photo-33693786.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH16','pc-gaming-nth16',(SELECT category_id FROM categories WHERE category_code='pc-gaming'),'PC','PC Gaming NTH-16 (i5 12400F / 16GB / RTX 3060 Ti)',16490000,17990000,'Sale',11,36,5.0,41,'Hiệu năng đồ họa vượt trội trong tầm giá 16 triệu, chiến mượt mọi game phổ biến.','https://images.pexels.com/photos/33104416/pexels-photo-33104416.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH17','pc-office-nth17',(SELECT category_id FROM categories WHERE category_code='pc-office'),'PC','PC Office NTH-17 (Ryzen 5 5600G / 16GB / 512GB SSD)',8290000,9100000,NULL,19,36,4.0,28,'Nhân đồ họa tích hợp Radeon Vega 7 mạnh mẽ, vừa làm việc vừa giải trí nhẹ nhàng.','https://images.pexels.com/photos/31236096/pexels-photo-31236096.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('NTH18','pc-workstation-nth18',(SELECT category_id FROM categories WHERE category_code='pc-workstation'),'PC','PC Workstation NTH-18 (i9 13900K / 64GB / RTX 4080)',47990000,NULL,'New',3,36,5.0,9,'Trạm làm việc chuyên nghiệp cho kiến trúc, kỹ thuật mô phỏng và dựng hình 3D.','https://images.pexels.com/photos/40987445/pexels-photo-40987445.jpeg?auto=compress&cs=tinysrgb&w=900',NULL,NULL,NULL,NULL,NULL),
('VGA4070','vga-rtx4070ti',(SELECT category_id FROM categories WHERE category_code='vga'),'VGA','VGA ASUS ROG Strix GeForce RTX 4070 Ti 12GB GDDR6X',24590000,26990000,'Sale',8,36,5.0,64,'Card đồ họa cao cấp dòng ROG Strix với hệ thống tản nhiệt 3 quạt Axial-tech và kiến trúc Ada Lovelace.','image/rtx4070ti.jpg',NULL,NULL,NULL,NULL,NULL),
('VGA-RTX4060','vga-rtx4060',(SELECT category_id FROM categories WHERE category_code='vga'),'VGA','VGA GIGABYTE GeForce RTX 4060 EAGLE OC 8GB GDDR6',8490000,9290000,'Best Seller',16,36,5.0,105,'Hệ thống làm mát WINDFORCE 3 quạt mát mẻ, tiết kiệm điện năng và hỗ trợ DLSS 3.','image/vga.jpg',NULL,NULL,NULL,NULL,NULL),
('CPU-I5-14600K','cpu-i5-14600k',(SELECT category_id FROM categories WHERE category_code='cpu'),'CPU','CPU Intel Core i5-14600K (Up to 5.3GHz, 14 Nhân 20 Luồng)',8290000,8990000,'Hot',22,36,5.0,91,'Vi xử lý Intel thế hệ 14 hỗ trợ ép xung, cân tốt cả gaming lẫn đồ họa.','image/cpu.jpg','LGA 1700',NULL,NULL,NULL,NULL),
('CPU-R7-7800X3D','cpu-r7-7800x3d',(SELECT category_id FROM categories WHERE category_code='cpu'),'CPU','CPU AMD Ryzen 7 7800X3D (Up to 5.0GHz, 8 Nhân 16 Luồng)',10490000,11500000,'Gaming King',11,36,5.0,142,'Công nghệ 3D V-Cache độc quyền 96MB L3 Cache mang lại hiệu năng chơi game hàng đầu.','image/cpu.jpg','AM5',NULL,NULL,120,NULL),
('MAIN-B760M','main-b760m',(SELECT category_id FROM categories WHERE category_code='mainboard'),'Mainboard','Mainboard ASUS TUF GAMING B760M-PLUS WIFI D4',3890000,4390000,NULL,19,36,5.0,53,'Bo mạch chủ chuẩn quân đội bền bỉ, tích hợp sẵn Wi-Fi 6 và 2 khe M.2 PCIe 4.0.','image/mainboard.jpg','LGA 1700','DDR4',NULL,NULL,NULL),
('RAM-KINGSTON-FURY-16GB','ram-kingston-fury-16gb',(SELECT category_id FROM categories WHERE category_code='ram'),'RAM','RAM Kingston Fury Beast 16GB (2x8GB) DDR5 5200MHz',1590000,1850000,'New',34,36,5.0,77,'Kit RAM DDR5 tốc độ cao hỗ trợ Intel XMP 3.0 với tản nhiệt nhôm low-profile.','image/ram.jpg',NULL,'DDR5',5200,NULL,NULL),
('RAM-CORSAIR-DDR4','ram-corsair-ddr4',(SELECT category_id FROM categories WHERE category_code='ram'),'RAM','RAM Corsair Vengeance LPX 16GB (2x8GB) DDR4 3200MHz',990000,1190000,NULL,50,36,5.0,120,'Dòng RAM DDR4 ổn định cao, thiết kế thấp dễ lắp đặt với mọi loại tản nhiệt khí.','image/ram.jpg',NULL,'DDR4',3200,NULL,NULL),
('SSD-SAMSUNG-980-PRO-1TB','ssd-samsung-980-pro-1tb',(SELECT category_id FROM categories WHERE category_code='ssd'),'SSD','Ổ cứng SSD Samsung 980 PRO 1TB PCIe NVMe 4.0',2590000,2990000,NULL,45,60,5.0,189,'Tốc độ đọc lên tới 7.000 MB/s, tối ưu cho load game nặng và dựng video 4K.','image/ssd.jpg',NULL,NULL,NULL,NULL,NULL),
('PSU-MSI-750W','psu-msi-750w',(SELECT category_id FROM categories WHERE category_code='psu-cooler'),'PSU','Nguồn máy tính MSI MAG A750GL PCIE5 750W 80 Plus Gold',2490000,2790000,NULL,26,84,5.0,58,'Nguồn Full Modular chuẩn ATX 3.0 sẵn cáp 12VHPWR 16-pin cho VGA RTX 4000 Series.','image/psu.jpg',NULL,NULL,NULL,NULL,750),
('AIO-CORSAIR','aio-corsair',(SELECT category_id FROM categories WHERE category_code='psu-cooler'),'Cooler','Tản nhiệt nước AIO Corsair iCUE H100i RGB ELITE',3290000,3690000,NULL,14,60,5.0,41,'Tản nhiệt nước 240mm kèm 2 quạt AF ELITE êm ái và LED RGB đồng bộ iCUE.','image/cooler.jpg',NULL,NULL,NULL,NULL,NULL),
('KB-F87','kb-aula-f87',(SELECT category_id FROM categories WHERE category_code='keyboard'),'Gear','Bàn phím cơ không dây Aula F87 (Gasket Mount / RGB)',990000,1200000,'Hot',45,12,5.0,88,'Cấu trúc Gasket Mount 5 lớp tiêu âm cho âm gõ trầm ấm, hỗ trợ 3 chế độ kết nối và Hotswap 5 pin.','image/aulaf87.jpg',NULL,NULL,NULL,NULL,NULL),
('MOUSE-LOGITECH-GPROX','mouse-logitech-gprox',(SELECT category_id FROM categories WHERE category_code='mouse-headset'),'Gear','Chuột Gaming không dây Logitech G Pro X Superlight',3190000,3500000,'Sale',24,24,5.0,156,'Trọng lượng siêu nhẹ dưới 63g cùng cảm biến HERO 25K chuẩn thi đấu eSports chuyên nghiệp.','image/gprox.jpg',NULL,NULL,NULL,NULL,NULL),
('LG144','monitor-lg-144hz',(SELECT category_id FROM categories WHERE category_code='monitor'),'Monitor','Màn hình Gaming LG UltraGear 24" 144Hz IPS 1ms',3490000,NULL,NULL,18,24,4.0,42,'Tấm nền IPS góc nhìn rộng 178 độ, tần số quét 144Hz và phản hồi 1ms giảm bóng mờ tối đa.','image/lg144hz.jpg',NULL,NULL,NULL,NULL,NULL),
('HEADSET-71-SURROUND','headset-71-surround',(SELECT category_id FROM categories WHERE category_code='mouse-headset'),'Gear','Tai nghe Gaming HyperX Cloud II 7.1 Surround Red',1990000,NULL,NULL,36,24,5.0,210,'Đệm tai mút hoạt tính êm ái đeo lâu không đau tai, âm thanh vòm 7.1 định vị bước chân chuẩn xác.','image/tainghe.jpg',NULL,NULL,NULL,NULL,NULL),
('KB-AKKO-3098B','kb-akko-3098b',(SELECT category_id FROM categories WHERE category_code='keyboard'),'Gear','Bàn phím cơ AKKO 3098B Multi-modes CS Jelly White',1890000,NULL,'New',50,12,5.0,112,'Layout 98 phím gọn gàng vẫn đủ cụm phím số, keycap PBT Double-Shot siêu bền.','image/akko.jpg',NULL,NULL,NULL,NULL,NULL),
('MONITOR-DELL-U2723QE','monitor-dell-u2723qe',(SELECT category_id FROM categories WHERE category_code='monitor'),'Monitor','Màn hình đồ họa Dell UltraSharp U2723QE 27" 4K IPS',12990000,NULL,NULL,12,36,5.0,88,'Công nghệ IPS Black tương phản 2000:1, chuẩn màu 98% DCI-P3, hỗ trợ sạc USB-C 90W.','image/dell.jpg',NULL,NULL,NULL,NULL,NULL);

-- Chuột Razer DeathAdder V3 Pro: có ở index.html, main.js, staff.html nhưng không có trong product.html
INSERT INTO products (product_code, slug, category_id, component_type, name, price, stock_quantity, warranty_months, short_specs, description, image_url) VALUES
('MOUSE-RAZER-DAV3', 'mouse-razer-dav3', (SELECT category_id FROM categories WHERE category_code='mouse-headset'), 'Gear',
 'Chuột Razer DeathAdder V3 Pro', 3490000, 24, 36, 'Siêu nhẹ 63g · Cảm biến Focus Pro 30K', 'Siêu nhẹ 63g · Cảm biến Focus Pro 30K', 'image/gprox.jpg');

-- Mô tả ngắn (cột "specs" ở staff.html / admin.html)
UPDATE products SET short_specs = 'i5-12400F · 16GB DDR4 · SSD 512GB · RTX 3060' WHERE slug = 'pc-gaming-nth01';
UPDATE products SET short_specs = '12GB GDDR6X · 3 Fan · PCIe 4.0' WHERE slug = 'vga-rtx4070ti';
UPDATE products SET short_specs = 'i3-12100 · 8GB DDR4 · SSD 256GB NVMe' WHERE slug = 'pc-office-nth02';
UPDATE products SET short_specs = 'Layout 98 phím · Wireless 2.4G / BT / Type-C' WHERE slug = 'kb-akko-3098b';
UPDATE products SET short_specs = '27 inch 4K UHD · IPS Black · USB-C 90W' WHERE slug = 'monitor-dell-u2723qe';
UPDATE products SET short_specs = 'Rad 240mm · Quạt ARGB · Hỗ trợ LGA 1700 / AM5' WHERE slug = 'aio-corsair';
UPDATE products SET short_specs = '16GB DDR5 · Bus 5200MHz · Tản nhiệt nhôm' WHERE slug = 'ram-kingston-fury-16gb';
UPDATE products SET short_specs = 'Âm thanh vòm 7.1 · Đệm tai Memory Foam' WHERE slug = 'headset-71-surround';
UPDATE products SET short_specs = 'i7-13700K · 32GB DDR5 · 1TB NVMe · RTX 4070' WHERE slug = 'pc-creator-nth03';
UPDATE products SET short_specs = 'i9-14900K · 64GB DDR5 · RTX 4090 24GB' WHERE slug = 'pc-gaming-corei9';
UPDATE products SET short_specs = 'Gasket Mount · 3 Modes · Hotswap 5 pin' WHERE slug = 'kb-aula-f87';
UPDATE products SET short_specs = 'HERO 25K · < 63g · LIGHTSPEED Wireless' WHERE slug = 'mouse-logitech-gprox';
UPDATE products SET short_specs = '24 inch FHD · IPS · 144Hz · 1ms' WHERE slug = 'monitor-lg-144hz';

-- Thông số kỹ thuật dạng bảng
INSERT INTO product_specs (product_id, spec_name, spec_value, sort_order) VALUES
((SELECT product_id FROM products WHERE slug='pc-gaming-nth01'),'CPU','Intel Core i5-12400F (6 nhân 12 luồng, up to 4.4GHz)',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth01'),'Mainboard','B660M DDR4',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth01'),'RAM','16GB DDR4 3200MHz',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth01'),'Card đồ họa','NVIDIA GeForce RTX 3060 12GB',4),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth01'),'Ổ cứng','512GB NVMe PCIe Gen 4',5),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth01'),'Bảo hành','36 tháng chính hãng từng linh kiện',6),
((SELECT product_id FROM products WHERE slug='pc-office-nth02'),'CPU','Intel Core i3-12100 (4 nhân 8 luồng, up to 4.3GHz)',1),
((SELECT product_id FROM products WHERE slug='pc-office-nth02'),'Mainboard','H610M DDR4',2),
((SELECT product_id FROM products WHERE slug='pc-office-nth02'),'RAM','8GB DDR4 3200MHz',3),
((SELECT product_id FROM products WHERE slug='pc-office-nth02'),'Card đồ họa','Intel UHD Graphics 730',4),
((SELECT product_id FROM products WHERE slug='pc-office-nth02'),'Ổ cứng','256GB SSD NVMe',5),
((SELECT product_id FROM products WHERE slug='pc-office-nth02'),'Bảo hành','36 tháng chính hãng',6),
((SELECT product_id FROM products WHERE slug='pc-creator-nth03'),'CPU','Intel Core i7-13700K (16 nhân 24 luồng)',1),
((SELECT product_id FROM products WHERE slug='pc-creator-nth03'),'RAM','32GB DDR5 5600MHz',2),
((SELECT product_id FROM products WHERE slug='pc-creator-nth03'),'Card đồ họa','NVIDIA GeForce RTX 4070 12GB',3),
((SELECT product_id FROM products WHERE slug='pc-creator-nth03'),'Ổ cứng','1TB SSD NVMe Gen 4',4),
((SELECT product_id FROM products WHERE slug='pc-creator-nth03'),'Tản nhiệt','AIO 360mm ARGB',5),
((SELECT product_id FROM products WHERE slug='pc-creator-nth03'),'Bảo hành','36 tháng chính hãng',6),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth04'),'CPU','AMD Ryzen 5 7600 (6 nhân 12 luồng, up to 5.1GHz)',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth04'),'Mainboard','B650M DDR5',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth04'),'RAM','16GB DDR5 5200MHz',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth04'),'Card đồ họa','AMD Radeon RX 7600 8GB',4),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth04'),'Ổ cứng','512GB NVMe Gen 4',5),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth04'),'Bảo hành','36 tháng chính hãng',6),
((SELECT product_id FROM products WHERE slug='pc-mini-nth05'),'CPU','Intel Core i5-13400 (10 nhân 16 luồng)',1),
((SELECT product_id FROM products WHERE slug='pc-mini-nth05'),'RAM','16GB DDR4',2),
((SELECT product_id FROM products WHERE slug='pc-mini-nth05'),'Ổ cứng','512GB SSD NVMe',3),
((SELECT product_id FROM products WHERE slug='pc-mini-nth05'),'Kết nối','Wi-Fi 6, Bluetooth 5.2, USB-C',4),
((SELECT product_id FROM products WHERE slug='pc-mini-nth05'),'Bảo hành','36 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='pc-gaming-corei9'),'CPU','Intel Core i9-14900K (24 nhân 32 luồng, up to 6.0GHz)',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-corei9'),'RAM','64GB DDR5 6000MHz',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-corei9'),'Card đồ họa','NVIDIA GeForce RTX 4090 24GB',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-corei9'),'Ổ cứng','2TB NVMe Gen 4 tốc độ cao',4),
((SELECT product_id FROM products WHERE slug='pc-gaming-corei9'),'Nguồn','1000W 80 Plus Gold ATX 3.0',5),
((SELECT product_id FROM products WHERE slug='pc-gaming-corei9'),'Bảo hành','36 tháng chính hãng',6),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth07'),'CPU','Intel Core i5-13400F (10 nhân 16 luồng)',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth07'),'RAM','16GB DDR4 3200MHz',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth07'),'Card đồ họa','NVIDIA GeForce RTX 4060 8GB',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth07'),'Ổ cứng','512GB NVMe',4),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth07'),'Bảo hành','36 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth08'),'CPU','Intel Core i5-14400F',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth08'),'RAM','32GB DDR5',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth08'),'Card đồ họa','NVIDIA GeForce RTX 4060 Ti 8GB',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth08'),'Ổ cứng','512GB NVMe',4),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth08'),'Bảo hành','36 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='pc-office-nth09'),'CPU','Intel Core i3-13100',1),
((SELECT product_id FROM products WHERE slug='pc-office-nth09'),'RAM','16GB DDR4',2),
((SELECT product_id FROM products WHERE slug='pc-office-nth09'),'Ổ cứng','512GB SSD NVMe',3),
((SELECT product_id FROM products WHERE slug='pc-office-nth09'),'Bảo hành','36 tháng chính hãng',4),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth10'),'CPU','AMD Ryzen 7 7700X (8 nhân 16 luồng)',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth10'),'RAM','32GB DDR5',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth10'),'Card đồ họa','NVIDIA GeForce RTX 4070 12GB',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth10'),'Ổ cứng','1TB NVMe',4),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth10'),'Bảo hành','36 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='pc-creator-nth11'),'CPU','Intel Core i7-14700K (20 nhân 28 luồng)',1),
((SELECT product_id FROM products WHERE slug='pc-creator-nth11'),'RAM','32GB DDR5',2),
((SELECT product_id FROM products WHERE slug='pc-creator-nth11'),'Card đồ họa','NVIDIA GeForce RTX 4070 Ti 12GB',3),
((SELECT product_id FROM products WHERE slug='pc-creator-nth11'),'Ổ cứng','1TB NVMe Gen 4',4),
((SELECT product_id FROM products WHERE slug='pc-creator-nth11'),'Bảo hành','36 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth12'),'CPU','AMD Ryzen 5 5600 (6 nhân 12 luồng)',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth12'),'RAM','16GB DDR4',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth12'),'Card đồ họa','NVIDIA GeForce RTX 3060 12GB',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth12'),'Ổ cứng','512GB NVMe',4),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth12'),'Bảo hành','36 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='pc-office-nth13'),'CPU','Intel Core i5-12400',1),
((SELECT product_id FROM products WHERE slug='pc-office-nth13'),'RAM','16GB DDR4',2),
((SELECT product_id FROM products WHERE slug='pc-office-nth13'),'Ổ cứng','512GB NVMe',3),
((SELECT product_id FROM products WHERE slug='pc-office-nth13'),'Bảo hành','36 tháng chính hãng',4),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth14'),'CPU','Intel Core i7-13700F',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth14'),'RAM','32GB DDR5',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth14'),'Card đồ họa','NVIDIA GeForce RTX 4060 Ti',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth14'),'Ổ cứng','1TB NVMe',4),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth14'),'Bảo hành','36 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='pc-creator-nth15'),'CPU','AMD Ryzen 7 7800X3D',1),
((SELECT product_id FROM products WHERE slug='pc-creator-nth15'),'RAM','32GB DDR5',2),
((SELECT product_id FROM products WHERE slug='pc-creator-nth15'),'Card đồ họa','NVIDIA GeForce RTX 4070 Ti',3),
((SELECT product_id FROM products WHERE slug='pc-creator-nth15'),'Ổ cứng','1TB NVMe',4),
((SELECT product_id FROM products WHERE slug='pc-creator-nth15'),'Bảo hành','36 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth16'),'CPU','Intel Core i5-12400F',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth16'),'RAM','16GB DDR4',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth16'),'Card đồ họa','NVIDIA GeForce RTX 3060 Ti 8GB',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth16'),'Ổ cứng','512GB NVMe',4),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth16'),'Bảo hành','36 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='pc-office-nth17'),'CPU','AMD Ryzen 5 5600G',1),
((SELECT product_id FROM products WHERE slug='pc-office-nth17'),'RAM','16GB DDR4',2),
((SELECT product_id FROM products WHERE slug='pc-office-nth17'),'Ổ cứng','512GB NVMe',3),
((SELECT product_id FROM products WHERE slug='pc-office-nth17'),'Bảo hành','36 tháng chính hãng',4),
((SELECT product_id FROM products WHERE slug='pc-workstation-nth18'),'CPU','Intel Core i9-13900K',1),
((SELECT product_id FROM products WHERE slug='pc-workstation-nth18'),'RAM','64GB DDR5',2),
((SELECT product_id FROM products WHERE slug='pc-workstation-nth18'),'Card đồ họa','NVIDIA GeForce RTX 4080 16GB',3),
((SELECT product_id FROM products WHERE slug='pc-workstation-nth18'),'Ổ cứng','2TB NVMe',4),
((SELECT product_id FROM products WHERE slug='pc-workstation-nth18'),'Bảo hành','36 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='vga-rtx4070ti'),'GPU','NVIDIA GeForce RTX 4070 Ti',1),
((SELECT product_id FROM products WHERE slug='vga-rtx4070ti'),'Bộ nhớ','12GB GDDR6X 192-bit',2),
((SELECT product_id FROM products WHERE slug='vga-rtx4070ti'),'Giao tiếp','PCI Express 4.0',3),
((SELECT product_id FROM products WHERE slug='vga-rtx4070ti'),'Nguồn đề xuất','750W',4),
((SELECT product_id FROM products WHERE slug='vga-rtx4070ti'),'Bảo hành','36 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='vga-rtx4060'),'GPU','NVIDIA GeForce RTX 4060',1),
((SELECT product_id FROM products WHERE slug='vga-rtx4060'),'Bộ nhớ','8GB GDDR6 128-bit',2),
((SELECT product_id FROM products WHERE slug='vga-rtx4060'),'Nguồn đề xuất','450W - 550W',3),
((SELECT product_id FROM products WHERE slug='vga-rtx4060'),'Bảo hành','36 tháng chính hãng',4),
((SELECT product_id FROM products WHERE slug='cpu-i5-14600k'),'Socket','LGA 1700',1),
((SELECT product_id FROM products WHERE slug='cpu-i5-14600k'),'Số nhân / luồng','14 nhân (6P + 8E) / 20 luồng',2),
((SELECT product_id FROM products WHERE slug='cpu-i5-14600k'),'Xung nhịp tối đa','5.3 GHz',3),
((SELECT product_id FROM products WHERE slug='cpu-i5-14600k'),'Bộ nhớ đệm','24MB Intel Smart Cache',4),
((SELECT product_id FROM products WHERE slug='cpu-i5-14600k'),'Bảo hành','36 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='cpu-r7-7800x3d'),'Socket','AM5',1),
((SELECT product_id FROM products WHERE slug='cpu-r7-7800x3d'),'Số nhân / luồng','8 nhân / 16 luồng',2),
((SELECT product_id FROM products WHERE slug='cpu-r7-7800x3d'),'Bộ nhớ đệm L3','96MB 3D V-Cache',3),
((SELECT product_id FROM products WHERE slug='cpu-r7-7800x3d'),'TDP','120W',4),
((SELECT product_id FROM products WHERE slug='cpu-r7-7800x3d'),'Bảo hành','36 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='main-b760m'),'Chipset','Intel B760',1),
((SELECT product_id FROM products WHERE slug='main-b760m'),'Socket','LGA 1700',2),
((SELECT product_id FROM products WHERE slug='main-b760m'),'RAM hỗ trợ','4 khe DDR4 tối đa 128GB',3),
((SELECT product_id FROM products WHERE slug='main-b760m'),'Kết nối không dây','Wi-Fi 6 + Bluetooth 5.2',4),
((SELECT product_id FROM products WHERE slug='main-b760m'),'Bảo hành','36 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='ram-kingston-fury-16gb'),'Dung lượng','16GB (2 x 8GB)',1),
((SELECT product_id FROM products WHERE slug='ram-kingston-fury-16gb'),'Chuẩn RAM','DDR5',2),
((SELECT product_id FROM products WHERE slug='ram-kingston-fury-16gb'),'Bus','5200MHz',3),
((SELECT product_id FROM products WHERE slug='ram-kingston-fury-16gb'),'Bảo hành','36 tháng chính hãng',4),
((SELECT product_id FROM products WHERE slug='ram-corsair-ddr4'),'Dung lượng','16GB (2 x 8GB)',1),
((SELECT product_id FROM products WHERE slug='ram-corsair-ddr4'),'Chuẩn RAM','DDR4',2),
((SELECT product_id FROM products WHERE slug='ram-corsair-ddr4'),'Bus','3200MHz CL16',3),
((SELECT product_id FROM products WHERE slug='ram-corsair-ddr4'),'Bảo hành','36 tháng chính hãng',4),
((SELECT product_id FROM products WHERE slug='ssd-samsung-980-pro-1tb'),'Dung lượng','1TB',1),
((SELECT product_id FROM products WHERE slug='ssd-samsung-980-pro-1tb'),'Chuẩn giao tiếp','M.2 2280 PCIe Gen 4.0 x4 NVMe',2),
((SELECT product_id FROM products WHERE slug='ssd-samsung-980-pro-1tb'),'Tốc độ đọc / ghi','7.000 MB/s / 5.000 MB/s',3),
((SELECT product_id FROM products WHERE slug='ssd-samsung-980-pro-1tb'),'Bảo hành','60 tháng chính hãng',4),
((SELECT product_id FROM products WHERE slug='psu-msi-750w'),'Công suất','750W',1),
((SELECT product_id FROM products WHERE slug='psu-msi-750w'),'Chứng nhận','80 Plus Gold',2),
((SELECT product_id FROM products WHERE slug='psu-msi-750w'),'Thiết kế cáp','Full Modular',3),
((SELECT product_id FROM products WHERE slug='psu-msi-750w'),'Bảo hành','84 tháng chính hãng',4),
((SELECT product_id FROM products WHERE slug='aio-corsair'),'Kích thước Rad','240mm',1),
((SELECT product_id FROM products WHERE slug='aio-corsair'),'Socket hỗ trợ','Intel LGA 1700/1200, AMD AM5/AM4',2),
((SELECT product_id FROM products WHERE slug='aio-corsair'),'LED','ARGB đồng bộ Corsair iCUE',3),
((SELECT product_id FROM products WHERE slug='aio-corsair'),'Bảo hành','60 tháng chính hãng',4),
((SELECT product_id FROM products WHERE slug='kb-aula-f87'),'Layout','TKL 87 phím',1),
((SELECT product_id FROM products WHERE slug='kb-aula-f87'),'Kết nối','USB Type-C / Bluetooth / Wireless 2.4GHz',2),
((SELECT product_id FROM products WHERE slug='kb-aula-f87'),'Tính năng','Hotswap 5 pin, LED RGB 16.8 triệu màu',3),
((SELECT product_id FROM products WHERE slug='kb-aula-f87'),'Pin','4000mAh',4),
((SELECT product_id FROM products WHERE slug='kb-aula-f87'),'Bảo hành','12 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='mouse-logitech-gprox'),'Cảm biến','HERO 25K (100 – 25.600 DPI)',1),
((SELECT product_id FROM products WHERE slug='mouse-logitech-gprox'),'Trọng lượng','< 63 gram',2),
((SELECT product_id FROM products WHERE slug='mouse-logitech-gprox'),'Kết nối','LIGHTSPEED Wireless',3),
((SELECT product_id FROM products WHERE slug='mouse-logitech-gprox'),'Pin','Lên đến 70 giờ liên tục',4),
((SELECT product_id FROM products WHERE slug='mouse-logitech-gprox'),'Bảo hành','24 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='monitor-lg-144hz'),'Kích thước','23.8 inch Full HD (1920x1080)',1),
((SELECT product_id FROM products WHERE slug='monitor-lg-144hz'),'Tấm nền','IPS',2),
((SELECT product_id FROM products WHERE slug='monitor-lg-144hz'),'Tần số quét','144Hz / 1ms MBR',3),
((SELECT product_id FROM products WHERE slug='monitor-lg-144hz'),'Công nghệ','AMD FreeSync Premium',4),
((SELECT product_id FROM products WHERE slug='monitor-lg-144hz'),'Bảo hành','24 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='headset-71-surround'),'Driver','Dynamic 53mm nam châm Neodymium',1),
((SELECT product_id FROM products WHERE slug='headset-71-surround'),'Âm thanh','Giả lập vòm 7.1 qua USB Sound Card',2),
((SELECT product_id FROM products WHERE slug='headset-71-surround'),'Micro','Khử ồn có thể tháo rời',3),
((SELECT product_id FROM products WHERE slug='headset-71-surround'),'Bảo hành','24 tháng chính hãng',4),
((SELECT product_id FROM products WHERE slug='kb-akko-3098b'),'Layout','98 phím',1),
((SELECT product_id FROM products WHERE slug='kb-akko-3098b'),'Switch','AKKO CS Jelly White',2),
((SELECT product_id FROM products WHERE slug='kb-akko-3098b'),'Keycap','PBT Double-Shot ASA Profile',3),
((SELECT product_id FROM products WHERE slug='kb-akko-3098b'),'Kết nối','Bluetooth 5.0 / Wireless 2.4GHz / Type-C',4),
((SELECT product_id FROM products WHERE slug='kb-akko-3098b'),'Bảo hành','12 tháng chính hãng',5),
((SELECT product_id FROM products WHERE slug='monitor-dell-u2723qe'),'Kích thước','27 inch 4K UHD (3840x2160)',1),
((SELECT product_id FROM products WHERE slug='monitor-dell-u2723qe'),'Tấm nền','IPS Black',2),
((SELECT product_id FROM products WHERE slug='monitor-dell-u2723qe'),'Độ phủ màu','100% sRGB, 98% DCI-P3, Delta E < 2',3),
((SELECT product_id FROM products WHERE slug='monitor-dell-u2723qe'),'Cổng kết nối','USB-C 90W PD, HDMI, DisplayPort, RJ45',4),
((SELECT product_id FROM products WHERE slug='monitor-dell-u2723qe'),'Bảo hành','36 tháng chính hãng Dell',5);

-- Thư viện ảnh
INSERT INTO product_images (product_id, image_url, sort_order) VALUES
((SELECT product_id FROM products WHERE slug='pc-gaming-nth01'),'https://images.pexels.com/photos/33693626/pexels-photo-33693626.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth01'),'https://images.unsplash.com/photo-1624705002806-5d72df19c3ad?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth01'),'https://images.unsplash.com/photo-1600861194942-f883de0dfe96?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-office-nth02'),'https://images.pexels.com/photos/31854223/pexels-photo-31854223.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-office-nth02'),'https://images.pexels.com/photos/33475244/pexels-photo-33475244.jpeg?auto=compress&cs=tinysrgb&w=900',2),
((SELECT product_id FROM products WHERE slug='pc-office-nth02'),'https://images.unsplash.com/photo-1593640408182-31c70c8268f5?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-creator-nth03'),'https://images.pexels.com/photos/33644852/pexels-photo-33644852.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-creator-nth03'),'https://images.unsplash.com/photo-1587202372775-e229f172b9d7?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='pc-creator-nth03'),'https://images.unsplash.com/photo-1587202372583-49330a15584d?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth04'),'https://images.pexels.com/photos/38388050/pexels-photo-38388050.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth04'),'https://images.unsplash.com/photo-1600861194942-f883de0dfe96?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth04'),'https://images.unsplash.com/photo-1624705002806-5d72df19c3ad?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-mini-nth05'),'https://images.pexels.com/photos/32755751/pexels-photo-32755751.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-mini-nth05'),'https://images.unsplash.com/photo-1547082299-de196ea013d6?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='pc-mini-nth05'),'https://images.unsplash.com/photo-1593640408182-31c70c8268f5?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-corei9'),'https://images.pexels.com/photos/34552793/pexels-photo-34552793.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-corei9'),'https://images.unsplash.com/photo-1587202372583-49330a15584d?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-corei9'),'https://images.unsplash.com/photo-1587202372775-e229f172b9d7?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth07'),'https://images.pexels.com/photos/36619505/pexels-photo-36619505.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth07'),'https://images.unsplash.com/photo-1624705002806-5d72df19c3ad?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth07'),'https://images.unsplash.com/photo-1600861194942-f883de0dfe96?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth08'),'https://images.pexels.com/photos/34301928/pexels-photo-34301928.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth08'),'https://images.unsplash.com/photo-1600861194942-f883de0dfe96?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth08'),'https://images.unsplash.com/photo-1624705002806-5d72df19c3ad?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-office-nth09'),'https://images.pexels.com/photos/33475244/pexels-photo-33475244.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-office-nth09'),'https://images.pexels.com/photos/31854223/pexels-photo-31854223.jpeg?auto=compress&cs=tinysrgb&w=900',2),
((SELECT product_id FROM products WHERE slug='pc-office-nth09'),'https://images.unsplash.com/photo-1593640408182-31c70c8268f5?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth10'),'https://images.pexels.com/photos/39466026/pexels-photo-39466026.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth10'),'https://images.unsplash.com/photo-1587202372775-e229f172b9d7?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth10'),'https://images.unsplash.com/photo-1624705002806-5d72df19c3ad?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-creator-nth11'),'https://images.pexels.com/photos/20860011/pexels-photo-20860011.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-creator-nth11'),'https://images.unsplash.com/photo-1587202372583-49330a15584d?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='pc-creator-nth11'),'https://images.unsplash.com/photo-1587202372775-e229f172b9d7?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth12'),'https://images.pexels.com/photos/32239563/pexels-photo-32239563.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth12'),'https://images.unsplash.com/photo-1600861194942-f883de0dfe96?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth12'),'https://images.unsplash.com/photo-1624705002806-5d72df19c3ad?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-office-nth13'),'https://images.pexels.com/photos/8297862/pexels-photo-8297862.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-office-nth13'),'https://images.pexels.com/photos/31236096/pexels-photo-31236096.jpeg?auto=compress&cs=tinysrgb&w=900',2),
((SELECT product_id FROM products WHERE slug='pc-office-nth13'),'https://images.unsplash.com/photo-1593640408182-31c70c8268f5?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth14'),'https://images.pexels.com/photos/30469968/pexels-photo-30469968.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth14'),'https://images.unsplash.com/photo-1624705002806-5d72df19c3ad?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth14'),'https://images.unsplash.com/photo-1600861194942-f883de0dfe96?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-creator-nth15'),'https://images.pexels.com/photos/33693786/pexels-photo-33693786.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-creator-nth15'),'https://images.unsplash.com/photo-1587202372775-e229f172b9d7?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='pc-creator-nth15'),'https://images.unsplash.com/photo-1587202372583-49330a15584d?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth16'),'https://images.pexels.com/photos/33104416/pexels-photo-33104416.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth16'),'https://images.unsplash.com/photo-1600861194942-f883de0dfe96?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='pc-gaming-nth16'),'https://images.unsplash.com/photo-1624705002806-5d72df19c3ad?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-office-nth17'),'https://images.pexels.com/photos/31236096/pexels-photo-31236096.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-office-nth17'),'https://images.pexels.com/photos/31854223/pexels-photo-31854223.jpeg?auto=compress&cs=tinysrgb&w=900',2),
((SELECT product_id FROM products WHERE slug='pc-office-nth17'),'https://images.unsplash.com/photo-1593640408182-31c70c8268f5?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='pc-workstation-nth18'),'https://images.pexels.com/photos/40987445/pexels-photo-40987445.jpeg?auto=compress&cs=tinysrgb&w=900',1),
((SELECT product_id FROM products WHERE slug='pc-workstation-nth18'),'https://images.unsplash.com/photo-1587202372583-49330a15584d?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='pc-workstation-nth18'),'https://images.unsplash.com/photo-1587202372775-e229f172b9d7?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='vga-rtx4070ti'),'image/rtx4070ti.jpg',1),
((SELECT product_id FROM products WHERE slug='vga-rtx4070ti'),'https://images.unsplash.com/photo-1742459059740-cfbc1bfa141a?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='vga-rtx4070ti'),'https://images.unsplash.com/photo-1587202372634-32705e3bf49c?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='vga-rtx4060'),'image/vga.jpg',1),
((SELECT product_id FROM products WHERE slug='vga-rtx4060'),'https://images.unsplash.com/photo-1591488320449-011701bb6704?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='vga-rtx4060'),'https://images.unsplash.com/photo-1587202372634-32705e3bf49c?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='cpu-i5-14600k'),'image/cpu.jpg',1),
((SELECT product_id FROM products WHERE slug='cpu-i5-14600k'),'https://images.unsplash.com/photo-1591799264318-7e6ef8ddb7ea?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='cpu-i5-14600k'),'https://images.pexels.com/photos/3665442/pexels-photo-3665442.jpeg?auto=compress&cs=tinysrgb&w=900',3),
((SELECT product_id FROM products WHERE slug='cpu-r7-7800x3d'),'image/cpu.jpg',1),
((SELECT product_id FROM products WHERE slug='cpu-r7-7800x3d'),'https://images.unsplash.com/photo-1555617981-dac3880eac6e?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='cpu-r7-7800x3d'),'https://images.pexels.com/photos/3665442/pexels-photo-3665442.jpeg?auto=compress&cs=tinysrgb&w=900',3),
((SELECT product_id FROM products WHERE slug='main-b760m'),'image/mainboard.jpg',1),
((SELECT product_id FROM products WHERE slug='main-b760m'),'https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='main-b760m'),'https://images.unsplash.com/photo-1563770660941-20978e870e26?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='ram-kingston-fury-16gb'),'image/ram.jpg',1),
((SELECT product_id FROM products WHERE slug='ram-kingston-fury-16gb'),'https://images.unsplash.com/photo-1562976540-1502c2145186?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='ram-kingston-fury-16gb'),'https://images.pexels.com/photos/2588757/pexels-photo-2588757.jpeg?auto=compress&cs=tinysrgb&w=900',3),
((SELECT product_id FROM products WHERE slug='ram-corsair-ddr4'),'image/ram.jpg',1),
((SELECT product_id FROM products WHERE slug='ram-corsair-ddr4'),'https://images.unsplash.com/photo-1541029071515-84cc54f84dc5?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='ram-corsair-ddr4'),'https://images.pexels.com/photos/2588757/pexels-photo-2588757.jpeg?auto=compress&cs=tinysrgb&w=900',3),
((SELECT product_id FROM products WHERE slug='ssd-samsung-980-pro-1tb'),'image/ssd.jpg',1),
((SELECT product_id FROM products WHERE slug='ssd-samsung-980-pro-1tb'),'https://images.unsplash.com/photo-1597872200969-2b65d56bd16b?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='ssd-samsung-980-pro-1tb'),'https://images.pexels.com/photos/4792728/pexels-photo-4792728.jpeg?auto=compress&cs=tinysrgb&w=900',3),
((SELECT product_id FROM products WHERE slug='psu-msi-750w'),'image/psu.jpg',1),
((SELECT product_id FROM products WHERE slug='psu-msi-750w'),'https://images.unsplash.com/photo-1587202372616-b43abea06c2a?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='psu-msi-750w'),'https://images.pexels.com/photos/1432675/pexels-photo-1432675.jpeg?auto=compress&cs=tinysrgb&w=900',3),
((SELECT product_id FROM products WHERE slug='aio-corsair'),'image/cooler.jpg',1),
((SELECT product_id FROM products WHERE slug='aio-corsair'),'https://images.unsplash.com/photo-1587202372775-e229f172b9d7?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='aio-corsair'),'https://images.pexels.com/photos/33644852/pexels-photo-33644852.jpeg?auto=compress&cs=tinysrgb&w=900',3),
((SELECT product_id FROM products WHERE slug='kb-aula-f87'),'image/aulaf87.jpg',1),
((SELECT product_id FROM products WHERE slug='kb-aula-f87'),'https://images.unsplash.com/photo-1538481199705-c710c4e965fc?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='kb-aula-f87'),'https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='mouse-logitech-gprox'),'image/gprox.jpg',1),
((SELECT product_id FROM products WHERE slug='mouse-logitech-gprox'),'https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='mouse-logitech-gprox'),'https://images.unsplash.com/photo-1527814050087-3793815479db?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='monitor-lg-144hz'),'image/lg144hz.jpg',1),
((SELECT product_id FROM products WHERE slug='monitor-lg-144hz'),'https://images.unsplash.com/photo-1614179924047-e1ab49a0a0cf?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='monitor-lg-144hz'),'https://images.pexels.com/photos/7915357/pexels-photo-7915357.jpeg?auto=compress&cs=tinysrgb&w=900',3),
((SELECT product_id FROM products WHERE slug='headset-71-surround'),'image/tainghe.jpg',1),
((SELECT product_id FROM products WHERE slug='headset-71-surround'),'https://images.unsplash.com/photo-1648241776507-7e3ae32698e6?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='headset-71-surround'),'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='kb-akko-3098b'),'image/akko.jpg',1),
((SELECT product_id FROM products WHERE slug='kb-akko-3098b'),'https://images.unsplash.com/photo-1595225476474-87563907a212?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='kb-akko-3098b'),'https://images.unsplash.com/photo-1618384887929-16ec33fab9ef?auto=format&fit=crop&w=900&q=80',3),
((SELECT product_id FROM products WHERE slug='monitor-dell-u2723qe'),'image/dell.jpg',1),
((SELECT product_id FROM products WHERE slug='monitor-dell-u2723qe'),'https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?auto=format&fit=crop&w=900&q=80',2),
((SELECT product_id FROM products WHERE slug='monitor-dell-u2723qe'),'https://images.pexels.com/photos/572056/pexels-photo-572056.jpeg?auto=compress&cs=tinysrgb&w=900',3);

-- Serial/IMEI mẫu theo tab Quản lý sản phẩm (admin.html): NTH01 x15, NTH02 x20, VGA4070 x8, KB-F87 x45, LG144 x18
INSERT INTO serial_items (product_id, serial_number)
WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM seq WHERE n < 45)
SELECT p.product_id, CONCAT(p.product_code, '-', LPAD(seq.n, 3, '0'))
FROM products p
JOIN (SELECT 'NTH01' AS c, 15 AS cnt UNION ALL SELECT 'NTH02', 20 UNION ALL SELECT 'VGA4070', 8
      UNION ALL SELECT 'KB-F87', 45 UNION ALL SELECT 'LG144', 18) t ON t.c = p.product_code
JOIN seq ON seq.n <= t.cnt;

-- Đồng bộ tồn kho với số serial còn trong kho
UPDATE products p
SET p.stock_quantity = (SELECT COUNT(*) FROM serial_items s WHERE s.product_id = p.product_id AND s.status = 'In_Stock')
WHERE p.product_code IN ('NTH01', 'NTH02', 'VGA4070', 'KB-F87', 'LG144');

-- Đơn hàng mẫu (customer-orders.html / staff.html)
INSERT INTO orders (order_code, user_id, voucher_id, recipient_name, recipient_phone, recipient_email, shipping_district, shipping_address, total_amount, discount_amount, final_amount, status, payment_method, created_at) VALUES
('#NTH202689', (SELECT user_id FROM users WHERE user_code='KH01'), NULL, 'Nguyễn Văn An', '0912345678', 'nguyenvanan@gmail.com', 'Đống Đa', 'Số 18 Ngõ 120 Trường Chinh, Đống Đa, Hà Nội', 18770000, 0, 18770000, 'Pending',   'VietQR', '2026-12-03 09:30:00'),
('#NTH202674', (SELECT user_id FROM users WHERE user_code='KH01'), NULL, 'Nguyễn Văn An', '0912345678', 'nguyenvanan@gmail.com', 'Đống Đa', 'Số 18 Ngõ 120 Trường Chinh, Đống Đa, Hà Nội', 2590000, 0, 2590000,   'Completed', 'VietQR', '2026-11-18 14:00:00'),
('#NTH202688', (SELECT user_id FROM users WHERE user_code='KH02'), NULL, 'Trần Minh Quân', '0987654321', 'minhquan.tran@gmail.com', 'Thanh Xuân', 'Tòa A2 Chung cư Imperia Garden, Thanh Xuân, Hà Nội', 14990000, 0, 14990000, 'Shipping',  'COD',    '2026-12-02 10:15:00'),
('#NTH202687', (SELECT user_id FROM users WHERE user_code='KH03'), NULL, 'Lê Thu Hà', '0904112233', 'thuhale99@gmail.com', 'Hoàng Mai', 'Số 45 Đường Nghiêm Xuân Yêm, Hoàng Mai, Hà Nội', 3190000, 0, 3190000,   'Completed', 'VietQR', '2026-11-29 16:45:00'),
('#NTH202686', NULL, NULL, 'Phạm Hoàng Nam', '0936889900', NULL, 'Hà Nội', 'Hà Nội', 3490000, 0, 3490000, 'Cancelled', 'COD', '2026-11-25 11:20:00');

INSERT INTO order_items (order_id, product_id, quantity, price_at_purchase) VALUES
((SELECT order_id FROM orders WHERE order_code='#NTH202689'), (SELECT product_id FROM products WHERE product_code='NTH01'), 1, 14990000),
((SELECT order_id FROM orders WHERE order_code='#NTH202689'), (SELECT product_id FROM products WHERE slug='kb-akko-3098b'), 2, 1890000),
((SELECT order_id FROM orders WHERE order_code='#NTH202674'), (SELECT product_id FROM products WHERE slug='ssd-samsung-980-pro-1tb'), 1, 2590000),
((SELECT order_id FROM orders WHERE order_code='#NTH202688'), (SELECT product_id FROM products WHERE product_code='NTH01'), 1, 14990000),
((SELECT order_id FROM orders WHERE order_code='#NTH202687'), (SELECT product_id FROM products WHERE slug='mouse-logitech-gprox'), 1, 3190000),
((SELECT order_id FROM orders WHERE order_code='#NTH202686'), (SELECT product_id FROM products WHERE product_code='LG144'), 1, 3490000);

-- Phiếu bảo hành / tư vấn / đổi trả mẫu (staff.html)
INSERT INTO support_tickets (ticket_code, ticket_type, user_id, contact_name, contact_phone, detail, status, created_at, resolved_at) VALUES
('#BH-104', 'Warranty',   (SELECT user_id FROM users WHERE user_code='KH01'), 'Nguyễn Văn An', '0912345678', 'Kiểm tra keo tản nhiệt & vệ sinh bộ PC Gaming NTH-01', 'Received', '2026-12-04 08:30:00', NULL),
('#TV-209', 'Consulting', NULL, 'Hoàng Minh Đức', '0978221445', 'Xin báo giá nâng cấp RAM 32GB và SSD 1TB cho PC đồ họa', 'Processing', '2026-12-04 10:00:00', NULL),
('#DT-088', 'Return',     (SELECT user_id FROM users WHERE user_code='KH03'), 'Lê Thu Hà', '0904112233', 'Đổi chuột Logitech G Pro X sang màu trắng', 'Resolved', '2026-12-01 09:00:00', '2026-12-02 15:00:00');
