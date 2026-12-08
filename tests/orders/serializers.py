from rest_framework import serializers
from .models import Voucher, Cart, CartItem, Order, OrderItem


class VoucherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Voucher
        fields = [
            'voucher_id',
            'code',
            'discount_value',
            'discount_type',
            'max_discount_amount',
            'min_order_value',
            'quantity',
            'expiry_date',
            'is_active',
        ]


class CartItemSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField(source='product.product_id', read_only=True)
    product_code = serializers.CharField(source='product.product_code', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)
    slug = serializers.CharField(source='product.slug', read_only=True)
    price = serializers.DecimalField(source='product.price', max_digits=12, decimal_places=2, read_only=True)
    old_price = serializers.DecimalField(source='product.old_price', max_digits=12, decimal_places=2, read_only=True)
    image_url = serializers.CharField(source='product.image_url', read_only=True)
    stock_quantity = serializers.IntegerField(source='product.stock_quantity', read_only=True)
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = [
            'cart_item_id',
            'product_id',
            'product_code',
            'product_name',
            'slug',
            'price',
            'old_price',
            'image_url',
            'stock_quantity',
            'variant',
            'quantity',
            'line_total',
        ]

    def get_line_total(self, obj):
        return obj.product.price * obj.quantity


class OrderItemSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField(source='product.product_id', read_only=True, default=None)
    product_code = serializers.CharField(source='product.product_code', read_only=True, default=None)
    product_name = serializers.CharField(source='product.name', read_only=True, default='Sản phẩm không còn kinh doanh')
    image_url = serializers.CharField(source='product.image_url', read_only=True, default='')
    serial_numbers = serializers.SerializerMethodField()
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = [
            'order_item_id',
            'product_id',
            'product_code',
            'product_name',
            'image_url',
            'variant',
            'quantity',
            'price_at_purchase',
            'line_total',
            'serial_numbers',
        ]

    def get_line_total(self, obj):
        return obj.price_at_purchase * obj.quantity

    def get_serial_numbers(self, obj):
        return list(obj.serials.values_list('serial_number', flat=True))


class OrderSerializer(serializers.ModelSerializer):
    user_code = serializers.CharField(source='user.user_code', read_only=True, default=None)
    voucher_code = serializers.CharField(source='voucher.code', read_only=True, default=None)
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'order_id',
            'order_code',
            'user',
            'user_code',
            'voucher',
            'voucher_code',
            'recipient_name',
            'recipient_phone',
            'recipient_email',
            'shipping_district',
            'shipping_address',
            'total_amount',
            'discount_amount',
            'final_amount',
            'status',
            'payment_method',
            'created_at',
            'items',
        ]