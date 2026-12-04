-- KHỞI TẠO CƠ SỞ DỮ LIỆU CHO WEBSITE BÁN HÀNG & PHỤ KIỆN MÁY TÍNH NHT PC

DROP DATABASE IF EXISTS nht_pc;
CREATE DATABASE nht_pc CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE nht_pc;

-- 1. Bảng User 
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    role ENUM('Customer', 'Staff', 'Admin') DEFAULT 'Customer',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Bảng Danh mục sản phẩm (Category)
CREATE TABLE IF NOT EXISTS categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT
);

-- 3. Bảng Sản phẩm / Linh kiện 
CREATE TABLE IF NOT EXISTS products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT,
    name VARCHAR(255) NOT NULL,
    price DECIMAL(12, 2) NOT NULL,
    stock_quantity INT DEFAULT 0,
    warranty_months INT DEFAULT 12, -- Phục vụ tính hạn bảo hành (GUEST06)
    description TEXT,
    image_url VARCHAR(255),
    -- Các trường thông số kỹ thuật phục vụ tính năng Build PC
    socket VARCHAR(50),
    ram_type VARCHAR(50),
    bus_speed INT,     -- Tốc độ Bus thực tế của RAM (VD: 3200, 5600)
    max_bus INT,       -- Mức Bus tối đa Mainboard/CPU hỗ trợ
    tdp INT,           -- Công suất tiêu thụ của CPU/VGA
    psu_wattage INT,   -- Công suất cấp của bộ nguồn PSU (VD: 750)
    form_factor VARCHAR(50),
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE SET NULL
);

-- 4. Bảng Mã giảm giá (Bổ sung quantity và max_discount_amount)
CREATE TABLE IF NOT EXISTS vouchers (
    voucher_id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(50) NOT NULL UNIQUE,
    discount_value DECIMAL(12, 2) NOT NULL,
    discount_type ENUM('Percent', 'Amount') NOT NULL,
    max_discount_amount DECIMAL(12, 2) NULL, -- Giảm tối đa nếu giảm theo %
    min_order_value DECIMAL(12, 2) DEFAULT 0,
    quantity INT DEFAULT 1,                  -- Số lượng mã phát hành
    expiry_date DATETIME
);

-- 5. Bảng Giỏ hàng (Cart)
CREATE TABLE IF NOT EXISTS carts (
    cart_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- 6. Bảng Chi tiết giỏ hàng (CartItem)
CREATE TABLE IF NOT EXISTS cart_items (
    cart_item_id INT AUTO_INCREMENT PRIMARY KEY,
    cart_id INT,
    product_id INT,
    quantity INT DEFAULT 1,
    FOREIGN KEY (cart_id) REFERENCES carts(cart_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- 7. Bảng Đơn hàng COD 
CREATE TABLE IF NOT EXISTS orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    voucher_id INT NULL,
    recipient_name VARCHAR(100) NOT NULL,
    recipient_phone VARCHAR(20) NOT NULL,
    shipping_address TEXT NOT NULL,
    total_amount DECIMAL(12, 2) NOT NULL,       -- Tổng tiền hàng gốc
    discount_amount DECIMAL(12, 2) DEFAULT 0,   -- Số tiền được giảm từ voucher
    final_amount DECIMAL(12, 2) NOT NULL,       -- Khách phải trả COD thực tế
    status ENUM('Pending', 'Packing', 'Shipping', 'Completed', 'Cancelled') DEFAULT 'Pending',
    payment_method VARCHAR(50) DEFAULT 'COD',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (voucher_id) REFERENCES vouchers(voucher_id) ON DELETE SET NULL
);

-- 8. Bảng Chi tiết đơn hàng 
CREATE TABLE IF NOT EXISTS order_items (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT,
    product_id INT,
    quantity INT NOT NULL,
    price_at_purchase DECIMAL(12, 2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE SET NULL
);

-- 9. Bảng Quản lý mã Serial / IMEI 
CREATE TABLE IF NOT EXISTS serial_items (
    serial_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT,
    order_item_id INT NULL, -- NULL khi hàng còn trong kho; gắn ID dòng đơn hàng khi xuất bán
    serial_number VARCHAR(100) NOT NULL UNIQUE,
    status ENUM('In_Stock', 'Sold', 'In_Warranty', 'Broken') DEFAULT 'In_Stock',
    import_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
    FOREIGN KEY (order_item_id) REFERENCES order_items(order_item_id) ON DELETE SET NULL
);

-- 10. Bảng Build PC cá nhân của khách 
CREATE TABLE IF NOT EXISTS build_pcs (
    build_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    build_name VARCHAR(150) DEFAULT 'Cấu hình PC mới', -- Tên cấu hình khách đặt (CUST05)
    total_price DECIMAL(12, 2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL
);

-- 11. Bảng Chi tiết linh kiện trong Build PC (BuildPCItem)
CREATE TABLE IF NOT EXISTS build_pc_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    build_id INT,
    product_id INT,
    quantity INT DEFAULT 1,
    FOREIGN KEY (build_id) REFERENCES build_pcs(build_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- 12. Bảng Phiếu bảo hành 
CREATE TABLE IF NOT EXISTS warranty_tickets (
    ticket_id INT AUTO_INCREMENT PRIMARY KEY,
    serial_id INT,
    user_id INT,          -- Khách hàng yêu cầu bảo hành
    staff_id INT NULL,    -- Nhân viên kỹ thuật tiếp nhận/xử lý
    issue_description TEXT NOT NULL,
    resolution_notes TEXT NULL, -- Ghi chú hướng xử lý (đã sửa / đổi mới linh kiện)
    status ENUM('Received', 'Processing', 'Resolved') DEFAULT 'Received',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at DATETIME NULL,
    FOREIGN KEY (serial_id) REFERENCES serial_items(serial_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (staff_id) REFERENCES users(user_id) ON DELETE SET NULL
);

-- 13. Bảng Đánh giá & Hỏi đáp (Review)
CREATE TABLE IF NOT EXISTS reviews (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT,
    user_id INT,
    rating INT CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);