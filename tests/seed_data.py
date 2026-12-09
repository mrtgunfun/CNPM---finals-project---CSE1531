import os
from datetime import timedelta
from decimal import Decimal
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.hashers import make_password
from django.utils import timezone
from accounts.models import User, StaffPermission
from catalog.models import Category, Product, SerialItem
from orders.models import Voucher


def seed():
    # 1. Tai khoan Admin & Staff mau
    admin_user, _ = User.objects.get_or_create(
        email='admin@nthpc.vn',
        defaults={
            'user_code': 'AD01',
            'full_name': 'Quản trị viên NTH PC',
            'phone': '0901000001',
            'address': 'Thanh Xuân, Hà Nội',
            'password_hash': make_password('123456'),
            'role': 'Admin',
            'is_active': True,
        },
    )

    staff_user, _ = User.objects.get_or_create(
        email='nhanvien@nthpc.vn',
        defaults={
            'user_code': 'NV001',
            'full_name': 'Trần Minh Nhân Viên',
            'phone': '0901000002',
            'address': 'Đống Đa, Hà Nội',
            'password_hash': make_password('123456'),
            'role': 'Staff',
            'department': 'Bán hàng & Kỹ thuật',
            'is_active': True,
        },
    )
    StaffPermission.objects.get_or_create(
        user=staff_user,
        defaults={
            'can_process_orders': True,
            'can_manage_stock': True,
            'can_handle_support': True,
            'can_edit_price': True,
        },
    )

    # 2. Danh muc san pham
    cat_pc, _ = Category.objects.get_or_create(
        category_code='PC',
        defaults={'name': 'PC Build sẵn', 'description': 'PC Gaming, Workstation, Văn phòng'},
    )
    cat_lk, _ = Category.objects.get_or_create(
        category_code='LK',
        defaults={'name': 'Linh kiện máy tính', 'description': 'CPU, Mainboard, RAM, VGA, Nguồn, SSD'},
    )
    cat_gear, _ = Category.objects.get_or_create(
        category_code='GEAR',
        defaults={'name': 'Màn hình & Gaming Gear', 'description': 'Bàn phím cơ, chuột, tai nghe, màn hình'},
    )

    # 3. San pham mau (co du thong so Build PC)
    sample_products = [
        {
            'product_code': 'SP001',
            'slug': 'cpu-i5-14600k',
            'category': cat_lk,
            'component_type': 'CPU',
            'name': 'CPU Intel Core i5-14600K (Up to 5.3GHz, 14 Nhân 20 Luồng)',
            'price': Decimal('8290000'),
            'old_price': Decimal('8990000'),
            'badge': 'HOT',
            'stock_quantity': 22,
            'warranty_months': 36,
            'short_specs': 'Socket LGA1700 · 14 Nhân 20 Luồng · TDP 125W',
            'image_url': 'image/cpu.jpg',
            'socket': 'LGA1700',
            'tdp': 125,
        },
        {
            'product_code': 'SP002',
            'slug': 'main-b760m',
            'category': cat_lk,
            'component_type': 'Mainboard',
            'name': 'Mainboard ASUS TUF GAMING B760M-PLUS WIFI D4',
            'price': Decimal('3890000'),
            'old_price': Decimal('4390000'),
            'badge': 'NEW',
            'stock_quantity': 19,
            'warranty_months': 36,
            'short_specs': 'Socket LGA1700 · DDR4 Max 5333MHz · mATX',
            'image_url': 'image/mainboard.jpg',
            'socket': 'LGA1700',
            'ram_type': 'DDR4',
            'max_bus': 5333,
            'form_factor': 'mATX',
        },
        {
            'product_code': 'SP003',
            'slug': 'ram-corsair-ddr4',
            'category': cat_lk,
            'component_type': 'RAM',
            'name': 'RAM Corsair Vengeance LPX 16GB (2x8GB) DDR4 3200MHz',
            'price': Decimal('990000'),
            'old_price': Decimal('1190000'),
            'badge': None,
            'stock_quantity': 50,
            'warranty_months': 36,
            'short_specs': 'DDR4 · Bus 3200MHz · Kit 2x8GB',
            'image_url': 'image/ram.jpg',
            'ram_type': 'DDR4',
            'bus_speed': 3200,
            'tdp': 10,
        },
        {
            'product_code': 'SP004',
            'slug': 'vga-rtx4070ti',
            'category': cat_lk,
            'component_type': 'VGA',
            'name': 'VGA ASUS ROG Strix GeForce RTX 4070 Ti 12GB GDDR6X',
            'price': Decimal('24590000'),
            'old_price': Decimal('26990000'),
            'badge': 'HOT',
            'stock_quantity': 8,
            'warranty_months': 36,
            'short_specs': '12GB GDDR6X · TDP 285W',
            'image_url': 'image/rtx4070ti.jpg',
            'tdp': 285,
        },
        {
            'product_code': 'SP005',
            'slug': 'psu-msi-750w',
            'category': cat_lk,
            'component_type': 'PSU',
            'name': 'Nguồn máy tính MSI MAG A750GL PCIE5 750W 80 Plus Gold',
            'price': Decimal('2490000'),
            'old_price': Decimal('2790000'),
            'badge': None,
            'stock_quantity': 26,
            'warranty_months': 36,
            'short_specs': '750W · 80 Plus Gold · Full Modular',
            'image_url': 'image/psu.jpg',
            'psu_wattage': 750,
        },
        {
            'product_code': 'SP006',
            'slug': 'kb-aula-f87',
            'category': cat_gear,
            'component_type': 'Gear',
            'name': 'Bàn phím cơ không dây Aula F87 (Gasket Mount / RGB)',
            'price': Decimal('990000'),
            'old_price': Decimal('1200000'),
            'badge': 'SALE',
            'stock_quantity': 45,
            'warranty_months': 12,
            'short_specs': '3 Mode · Gasket Mount · Hot-swap',
            'image_url': 'image/aulaf87.jpg',
        },
    ]

    created_products = []
    for item in sample_products:
        prod, _ = Product.objects.get_or_create(
            product_code=item['product_code'],
            defaults=item,
        )
        created_products.append(prod)

    # 4. Nhap ma Serial mau cho CPU & VGA de test xuat/hoan Serial khi dat/huy don
    for prod in created_products[:2]:
        for idx in range(1, 6):
            SerialItem.objects.get_or_create(
                serial_number=f"SN-{prod.product_code}-00{idx}",
                defaults={'product': prod, 'status': 'In_Stock'},
            )

    # 5. Ma giam gia mau (tu dong lay dung gia tri ENUM cua cot discount_type)
    from django.db import connection
    with connection.cursor() as cursor:
        cursor.execute("SHOW COLUMNS FROM vouchers LIKE 'discount_type'")
        row = cursor.fetchone()
        col_type = str(row[1]) if row else ''

    enum_vals = (
        [v.strip("'") for v in col_type[5:-1].split(',')]
        if col_type.lower().startswith('enum(')
        else []
    )
    fixed_type = next(
        (v for v in enum_vals if not v.lower().startswith('percent')),
        enum_vals[0] if enum_vals else 'Amount',
    )

    Voucher.objects.get_or_create(
        code='KHUYENMAIPC',
        defaults={
            'discount_value': Decimal('500000'),
            'discount_type': fixed_type,
            'max_discount_amount': Decimal('500000'),
            'min_order_value': Decimal('5000000'),
            'quantity': 50,
            'expiry_date': timezone.now() + timedelta(days=90),
            'is_active': True,
        },
    )
    print("Nap du lieu mau thanh cong!")
    print(f"- Admin: {admin_user.email} / 123456")
    print(f"- Staff: {staff_user.email} (hoac {staff_user.user_code}) / 123456")
    print(f"- Danh muc: {Category.objects.count()} | San pham: {Product.objects.count()} | Serial: {SerialItem.objects.count()} | Voucher: {Voucher.objects.count()}")


if __name__ == '__main__':
    seed()