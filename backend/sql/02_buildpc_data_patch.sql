-- =====================================================================
-- (TÙY CHỌN) Bổ sung dữ liệu cho công cụ Build PC kiểm tra tương thích.
-- Script_NHT_PC.sql để NULL các cột socket / tdp / form_factor... của nhiều linh kiện
-- và chưa có Case, nên 05 quy tắc BR-R1..BR-R5 chỉ hiện cảnh báo "thiếu dữ liệu".
-- Chạy file này SAU Script_NHT_PC.sql:  mysql -u root -p nht_pc < sql/02_buildpc_data_patch.sql
-- Các giá trị TDP / công suất / Bus chỉ mang tính minh họa cho đồ án.
-- =====================================================================
USE nht_pc;

UPDATE products SET tdp = 125, max_bus = 5600 WHERE slug = 'cpu-i5-14600k';
UPDATE products SET max_bus = 5200            WHERE slug = 'cpu-r7-7800x3d';
UPDATE products SET tdp = 285 WHERE slug = 'vga-rtx4070ti';
UPDATE products SET tdp = 115 WHERE slug = 'vga-rtx4060';
UPDATE products SET form_factor = 'Micro-ATX', max_bus = 5333 WHERE slug = 'main-b760m';
UPDATE products SET psu_wattage = 750 WHERE slug = 'psu-msi-750w';

INSERT INTO products (product_code, slug, category_id, component_type, name, price, old_price, stock_quantity, warranty_months,
                      rating_avg, review_count, short_specs, description, image_url, socket, ram_type, max_bus, form_factor) VALUES
('MAIN-B650M', 'main-b650m', (SELECT category_id FROM categories WHERE category_code='mainboard'), 'Mainboard',
 'Mainboard GIGABYTE B650M GAMING WIFI (AM5, DDR5)', 3990000, 4290000, 12, 36, 5.0, 20,
 'AM5 · DDR5 · Micro-ATX · Wi-Fi 6', 'Bo mạch chủ AM5 hỗ trợ RAM DDR5, kích thước Micro-ATX.', 'image/mainboard.jpg', 'AM5', 'DDR5', 4800, 'Micro-ATX');

INSERT INTO products (product_code, slug, category_id, component_type, name, price, stock_quantity, warranty_months,
                      short_specs, description, image_url, psu_wattage) VALUES
('PSU-550W', 'psu-generic-550w', (SELECT category_id FROM categories WHERE category_code='psu-cooler'), 'PSU',
 'Nguồn máy tính 550W 80 Plus Bronze', 990000, 30, 36, '550W · 80 Plus Bronze', 'Nguồn 550W cho cấu hình phổ thông.', 'image/psu.jpg', 550);

INSERT INTO products (product_code, slug, category_id, component_type, name, price, stock_quantity, warranty_months,
                      short_specs, description, image_url, supported_form_factors) VALUES
('CASE-MID-ATX', 'case-mid-tower-atx', (SELECT category_id FROM categories WHERE category_code='psu-cooler'), 'Case',
 'Vỏ case Mid Tower kính cường lực (ATX / Micro-ATX / Mini-ITX)', 1290000, 20, 12,
 'Mid Tower · Hỗ trợ ATX, Micro-ATX, Mini-ITX', 'Vỏ case Mid Tower hỗ trợ nhiều chuẩn mainboard.', 'image/pcgaming.jpg', 'ATX,Micro-ATX,Mini-ITX'),
('CASE-ITX', 'case-mini-itx', (SELECT category_id FROM categories WHERE category_code='psu-cooler'), 'Case',
 'Vỏ case Mini-ITX nhỏ gọn', 1590000, 10, 12,
 'Mini-ITX · Chỉ hỗ trợ Mini-ITX', 'Vỏ case nhỏ gọn chỉ lắp được mainboard Mini-ITX.', 'image/pcoffice.jpg', 'Mini-ITX');
