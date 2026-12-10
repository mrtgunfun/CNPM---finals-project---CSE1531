"""Model ánh xạ 1-1 với các bảng trong Script_NHT_PC.sql (managed = False).

Khóa ngoại dùng DO_NOTHING vì hành vi ON DELETE (CASCADE / SET NULL) đã được
khai báo ở cấp cơ sở dữ liệu.
"""
from django.db import models
from django.utils import timezone

DO_NOTHING = models.DO_NOTHING


class User(models.Model):
    ROLES = (("Customer", "Customer"), ("Staff", "Staff"), ("Admin", "Admin"))

    user_id = models.AutoField(primary_key=True)
    user_code = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=100)
    email = models.CharField(max_length=100, unique=True)
    phone = models.CharField(max_length=20, null=True, blank=True, unique=True)
    address = models.CharField(max_length=255, null=True, blank=True)
    password_hash = models.CharField(max_length=255)
    role = models.CharField(max_length=10, choices=ROLES, default="Customer")
    department = models.CharField(max_length=100, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        managed = False
        db_table = "users"


class StaffPermission(models.Model):
    user = models.OneToOneField(User, primary_key=True, db_column="user_id", on_delete=DO_NOTHING, related_name="perms")
    can_process_orders = models.BooleanField(default=True)
    can_manage_stock = models.BooleanField(default=True)
    can_handle_support = models.BooleanField(default=True)
    can_edit_price = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "staff_permissions"


class Category(models.Model):
    category_id = models.AutoField(primary_key=True)
    parent = models.ForeignKey("self", null=True, blank=True, db_column="parent_id", on_delete=DO_NOTHING, related_name="children")
    category_code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "categories"


class Product(models.Model):
    product_id = models.AutoField(primary_key=True)
    product_code = models.CharField(max_length=50, unique=True)
    slug = models.CharField(max_length=100, unique=True)
    category = models.ForeignKey(Category, null=True, blank=True, db_column="category_id", on_delete=DO_NOTHING, related_name="products")
    component_type = models.CharField(max_length=20, default="Other")
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    old_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    badge = models.CharField(max_length=30, null=True, blank=True)
    stock_quantity = models.IntegerField(default=0)
    warranty_months = models.IntegerField(default=36)
    rating_avg = models.DecimalField(max_digits=2, decimal_places=1, null=True, blank=True)
    review_count = models.IntegerField(default=0)
    short_specs = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    image_url = models.CharField(max_length=500, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    socket = models.CharField(max_length=30, null=True, blank=True)
    ram_type = models.CharField(max_length=10, null=True, blank=True)
    bus_speed = models.IntegerField(null=True, blank=True)
    max_bus = models.IntegerField(null=True, blank=True)
    tdp = models.IntegerField(null=True, blank=True)
    psu_wattage = models.IntegerField(null=True, blank=True)
    form_factor = models.CharField(max_length=20, null=True, blank=True)
    supported_form_factors = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        managed = False
        db_table = "products"


class ProductSpec(models.Model):
    spec_id = models.AutoField(primary_key=True)
    product = models.ForeignKey(Product, db_column="product_id", on_delete=DO_NOTHING, related_name="specs")
    spec_name = models.CharField(max_length=100)
    spec_value = models.CharField(max_length=255)
    sort_order = models.IntegerField(default=0)

    class Meta:
        managed = False
        db_table = "product_specs"


class ProductImage(models.Model):
    image_id = models.AutoField(primary_key=True)
    product = models.ForeignKey(Product, db_column="product_id", on_delete=DO_NOTHING, related_name="images")
    image_url = models.CharField(max_length=500)
    sort_order = models.IntegerField(default=0)

    class Meta:
        managed = False
        db_table = "product_images"


class Voucher(models.Model):
    voucher_id = models.AutoField(primary_key=True)
    code = models.CharField(max_length=50, unique=True)
    discount_value = models.DecimalField(max_digits=12, decimal_places=2)
    discount_type = models.CharField(max_length=10)  # Percent | Amount
    max_discount_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    min_order_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    quantity = models.IntegerField(default=1)
    expiry_date = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "vouchers"


class Cart(models.Model):
    cart_id = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, db_column="user_id", on_delete=DO_NOTHING, related_name="cart")

    class Meta:
        managed = False
        db_table = "carts"


class CartItem(models.Model):
    cart_item_id = models.AutoField(primary_key=True)
    cart = models.ForeignKey(Cart, db_column="cart_id", on_delete=DO_NOTHING, related_name="items")
    product = models.ForeignKey(Product, db_column="product_id", on_delete=DO_NOTHING)
    variant = models.CharField(max_length=255, default="Chính hãng · Bảo hành 36 tháng")
    quantity = models.IntegerField(default=1)

    class Meta:
        managed = False
        db_table = "cart_items"


class Order(models.Model):
    order_id = models.AutoField(primary_key=True)
    order_code = models.CharField(max_length=20, unique=True)
    user = models.ForeignKey(User, null=True, blank=True, db_column="user_id", on_delete=DO_NOTHING, related_name="orders")
    voucher = models.ForeignKey(Voucher, null=True, blank=True, db_column="voucher_id", on_delete=DO_NOTHING)
    recipient_name = models.CharField(max_length=100)
    recipient_phone = models.CharField(max_length=20)
    recipient_email = models.CharField(max_length=100, null=True, blank=True)
    shipping_district = models.CharField(max_length=100)
    shipping_address = models.CharField(max_length=255)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    final_amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=12, default="Pending")
    payment_method = models.CharField(max_length=10, default="COD")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        managed = False
        db_table = "orders"


class OrderItem(models.Model):
    order_item_id = models.AutoField(primary_key=True)
    order = models.ForeignKey(Order, db_column="order_id", on_delete=DO_NOTHING, related_name="items")
    product = models.ForeignKey(Product, null=True, blank=True, db_column="product_id", on_delete=DO_NOTHING)
    variant = models.CharField(max_length=255, default="Chính hãng · Bảo hành 36 tháng")
    quantity = models.IntegerField()
    price_at_purchase = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        managed = False
        db_table = "order_items"


class SerialItem(models.Model):
    serial_id = models.AutoField(primary_key=True)
    product = models.ForeignKey(Product, db_column="product_id", on_delete=DO_NOTHING, related_name="serials")
    order_item = models.ForeignKey(OrderItem, null=True, blank=True, db_column="order_item_id", on_delete=DO_NOTHING, related_name="serials")
    serial_number = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=12, default="In_Stock")  # In_Stock | Sold | In_Warranty | Broken
    import_date = models.DateTimeField(default=timezone.now)
    sold_date = models.DateTimeField(null=True, blank=True)
    warranty_end_date = models.DateField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "serial_items"


class BuildPC(models.Model):
    build_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, null=True, blank=True, db_column="user_id", on_delete=DO_NOTHING)
    build_name = models.CharField(max_length=150, default="Cấu hình PC mới")
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        managed = False
        db_table = "build_pcs"


class BuildPCItem(models.Model):
    id = models.AutoField(primary_key=True)
    build = models.ForeignKey(BuildPC, db_column="build_id", on_delete=DO_NOTHING, related_name="items")
    product = models.ForeignKey(Product, db_column="product_id", on_delete=DO_NOTHING)
    quantity = models.IntegerField(default=1)

    class Meta:
        managed = False
        db_table = "build_pc_items"


class SupportTicket(models.Model):
    ticket_id = models.AutoField(primary_key=True)
    ticket_code = models.CharField(max_length=20, unique=True)
    ticket_type = models.CharField(max_length=15)
    user = models.ForeignKey(User, null=True, blank=True, db_column="user_id", on_delete=DO_NOTHING, related_name="tickets")
    contact_name = models.CharField(max_length=100)
    contact_phone = models.CharField(max_length=20)
    contact_email = models.CharField(max_length=100, null=True, blank=True)
    serial = models.ForeignKey(SerialItem, null=True, blank=True, db_column="serial_id", on_delete=DO_NOTHING)
    staff = models.ForeignKey(User, null=True, blank=True, db_column="staff_id", on_delete=DO_NOTHING, related_name="handled_tickets")
    detail = models.TextField()
    resolution_notes = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=12, default="Received")
    created_at = models.DateTimeField(default=timezone.now)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "support_tickets"


class Review(models.Model):
    review_id = models.AutoField(primary_key=True)
    product = models.ForeignKey(Product, db_column="product_id", on_delete=DO_NOTHING, related_name="reviews")
    user = models.ForeignKey(User, db_column="user_id", on_delete=DO_NOTHING)
    rating = models.SmallIntegerField()
    comment = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        managed = False
        db_table = "reviews"
