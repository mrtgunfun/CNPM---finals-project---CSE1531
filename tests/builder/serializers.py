from rest_framework import serializers
from .models import BuildPC, BuildPCItem


class BuildPCItemSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField(source='product.product_id', read_only=True)
    product_code = serializers.CharField(source='product.product_code', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)
    component_type = serializers.CharField(source='product.component_type', read_only=True)
    price = serializers.DecimalField(source='product.price', max_digits=12, decimal_places=2, read_only=True)
    image_url = serializers.CharField(source='product.image_url', read_only=True)
    short_specs = serializers.CharField(source='product.short_specs', read_only=True)
    stock_quantity = serializers.IntegerField(source='product.stock_quantity', read_only=True)
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = BuildPCItem
        fields = [
            'id',
            'product_id',
            'product_code',
            'product_name',
            'component_type',
            'price',
            'image_url',
            'short_specs',
            'stock_quantity',
            'quantity',
            'line_total',
        ]

    def get_line_total(self, obj):
        return obj.product.price * obj.quantity


class BuildPCSerializer(serializers.ModelSerializer):
    user_code = serializers.CharField(source='user.user_code', read_only=True, default=None)
    items = BuildPCItemSerializer(many=True, read_only=True)

    class Meta:
        model = BuildPC
        fields = [
            'build_id',
            'user',
            'user_code',
            'build_name',
            'total_price',
            'created_at',
            'items',
        ]