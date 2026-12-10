from django.db import models


class Category(models.Model):
    category_id = models.AutoField(primary_key=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_column='parent_id',
        related_name='children',
    )
    category_code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'categories'

    def __str__(self):
        return self.name


class Product(models.Model):
    COMPONENT_CHOICES = [
        ('PC', 'PC'),
        ('CPU', 'CPU'),
        ('Mainboard', 'Mainboard'),
        ('RAM', 'RAM'),
        ('VGA', 'VGA'),
        ('SSD', 'SSD'),
        ('PSU', 'PSU'),
        ('Cooler', 'Cooler'),
        ('Case', 'Case'),
        ('Monitor', 'Monitor'),
        ('Gear', 'Gear'),
        ('Other', 'Other'),
    ]

    product_id = models.AutoField(primary_key=True)
    product_code = models.CharField(max_length=50, unique=True)
    slug = models.CharField(max_length=100, unique=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='category_id',
        related_name='products',
    )
    component_type = models.CharField(max_length=20, choices=COMPONENT_CHOICES, default='Other')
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

    # Thông số kiểm tra tương thích Build PC
    socket = models.CharField(max_length=30, null=True, blank=True)
    ram_type = models.CharField(max_length=10, null=True, blank=True)
    bus_speed = models.IntegerField(null=True, blank=True)
    max_bus = models.IntegerField(null=True, blank=True)
    tdp = models.IntegerField(null=True, blank=True)
    psu_wattage = models.IntegerField(null=True, blank=True)
    form_factor = models.CharField(max_length=20, null=True, blank=True)
    supported_form_factors = models.CharField(max_length=100, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'products'

    def __str__(self):
        return f"{self.product_code} - {self.name}"


class ProductSpec(models.Model):
    spec_id = models.AutoField(primary_key=True)
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        db_column='product_id',
        related_name='specs',
    )
    spec_name = models.CharField(max_length=100)
    spec_value = models.CharField(max_length=255)
    sort_order = models.IntegerField(default=0)

    class Meta:
        managed = False
        db_table = 'product_specs'
        ordering = ['sort_order', 'spec_id']


class ProductImage(models.Model):
    image_id = models.AutoField(primary_key=True)
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        db_column='product_id',
        related_name='images',
    )
    image_url = models.CharField(max_length=500)
    sort_order = models.IntegerField(default=0)

    class Meta:
        managed = False
        db_table = 'product_images'
        ordering = ['sort_order', 'image_id']


class SerialItem(models.Model):
    STATUS_CHOICES = [
        ('In_Stock', 'In_Stock'),
        ('Sold', 'Sold'),
        ('In_Warranty', 'In_Warranty'),
        ('Broken', 'Broken'),
    ]

    serial_id = models.AutoField(primary_key=True)
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        db_column='product_id',
        related_name='serials',
    )
    order_item = models.ForeignKey(
        'orders.OrderItem',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='order_item_id',
        related_name='serials',
    )
    serial_number = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='In_Stock')
    import_date = models.DateTimeField(auto_now_add=True)
    sold_date = models.DateTimeField(null=True, blank=True)
    warranty_end_date = models.DateField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'serial_items'