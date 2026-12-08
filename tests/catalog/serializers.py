from rest_framework import serializers
from .models import Category, Product, ProductSpec, ProductImage, SerialItem


class CategorySerializer(serializers.ModelSerializer):
    parent_name = serializers.CharField(source='parent.name', read_only=True, default=None)

    class Meta:
        model = Category
        fields = [
            'category_id',
            'parent',
            'parent_name',
            'category_code',
            'name',
            'description',
        ]


class ProductSpecSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductSpec
        fields = ['spec_id', 'spec_name', 'spec_value', 'sort_order']


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['image_id', 'image_url', 'sort_order']


class ProductListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True, default=None)
    category_code = serializers.CharField(source='category.category_code', read_only=True, default=None)

    class Meta:
        model = Product
        fields = [
            'product_id',
            'product_code',
            'slug',
            'category',
            'category_name',
            'category_code',
            'component_type',
            'name',
            'price',
            'old_price',
            'badge',
            'stock_quantity',
            'warranty_months',
            'rating_avg',
            'review_count',
            'short_specs',
            'image_url',
            'is_active',
            'socket',
            'ram_type',
            'bus_speed',
            'max_bus',
            'tdp',
            'psu_wattage',
            'form_factor',
            'supported_form_factors',
        ]


class ProductDetailSerializer(ProductListSerializer):
    specs = ProductSpecSerializer(many=True, read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)

    class Meta(ProductListSerializer.Meta):
        fields = ProductListSerializer.Meta.fields + [
            'description',
            'specs',
            'images',
            'created_at',
        ]


class SerialItemSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source='product.product_code', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)
    warranty_months = serializers.IntegerField(source='product.warranty_months', read_only=True)

    class Meta:
        model = SerialItem
        fields = [
            'serial_id',
            'product',
            'product_code',
            'product_name',
            'warranty_months',
            'order_item',
            'serial_number',
            'status',
            'import_date',
            'sold_date',
            'warranty_end_date',
        ]