import uuid
from django.db import transaction
from django.db.models import Q
from django.utils.text import slugify
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from accounts.permissions import IsAdminRole, IsStaffOrAdmin, check_staff_permission
from .models import Category, Product, ProductSpec, ProductImage, SerialItem
from .serializers import (
    CategorySerializer,
    ProductListSerializer,
    ProductDetailSerializer,
    SerialItemSerializer,
)


def _unique_slug(base_text: str) -> str:
    base = slugify(base_text) or f"sp-{uuid.uuid4().hex[:6]}"
    slug = base
    counter = 1
    while Product.objects.filter(slug=slug).exists():
        slug = f"{base}-{counter}"
        counter += 1
    return slug


# ==================== CATEGORIES ====================

@api_view(['GET', 'POST'])
def category_list_create(request):
    if request.method == 'GET':
        categories = Category.objects.select_related('parent').all().order_by('category_id')
        return Response(CategorySerializer(categories, many=True).data)

    # POST: Chỉ Admin mới được thêm danh mục mới
    if not (request.user and getattr(request.user, 'role', None) == 'Admin'):
        return Response({'detail': 'Chỉ Quản trị viên mới có quyền thêm danh mục.'}, status=status.HTTP_403_FORBIDDEN)

    serializer = CategorySerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_201_CREATED)


# ==================== PRODUCTS ====================

@api_view(['GET', 'POST'])
def product_list_create(request):
    if request.method == 'GET':
        qs = Product.objects.select_related('category').all()

        # Mặc định khách chỉ thấy sản phẩm đang kinh doanh (trừ khi truyền include_inactive=1)
        include_inactive = request.query_params.get('include_inactive')
        if include_inactive not in ('1', 'true', 'True'):
            qs = qs.filter(is_active=True)

        category = request.query_params.get('category')
        if category:
            if category.isdigit():
                qs = qs.filter(Q(category_id=int(category)) | Q(category__parent_id=int(category)))
            else:
                qs = qs.filter(Q(category__category_code__iexact=category) | Q(category__parent__category_code__iexact=category))

        comp_type = request.query_params.get('component_type')
        if comp_type:
            qs = qs.filter(component_type__iexact=comp_type)

        search = (request.query_params.get('search') or request.query_params.get('q') or '').strip()
        if search:
            qs = qs.filter(
                Q(name__icontains=search)
                | Q(product_code__icontains=search)
                | Q(short_specs__icontains=search)
            )

        if request.query_params.get('in_stock') in ('1', 'true', 'True'):
            qs = qs.filter(stock_quantity__gt=0)

        min_price = request.query_params.get('min_price')
        max_price = request.query_params.get('max_price')
        if min_price and min_price.isdigit():
            qs = qs.filter(price__gte=int(min_price))
        if max_price and max_price.isdigit():
            qs = qs.filter(price__lte=int(max_price))

        sort_by = request.query_params.get('sort', 'newest')
        sort_map = {
            'price_asc': 'price',
            'price_desc': '-price',
            'rating': '-rating_avg',
            'newest': '-product_id',
        }
        qs = qs.order_by(sort_map.get(sort_by, '-product_id'))

        return Response(ProductListSerializer(qs, many=True).data)

    # POST: Chỉ Admin được tạo sản phẩm mới
    if not (request.user and getattr(request.user, 'role', None) == 'Admin'):
        return Response({'detail': 'Chỉ Quản trị viên mới có quyền thêm sản phẩm mới.'}, status=status.HTTP_403_FORBIDDEN)

    data = request.data.copy()
    name = str(data.get('name') or '').strip()
    product_code = str(data.get('product_code') or '').strip().upper()
    if not name or not product_code or 'price' not in data:
        return Response({'detail': 'Mã sản phẩm, tên sản phẩm và giá bán là bắt buộc.'}, status=status.HTTP_400_BAD_REQUEST)

    if Product.objects.filter(product_code=product_code).exists():
        return Response({'detail': f'Mã sản phẩm {product_code} đã tồn tại.'}, status=status.HTTP_400_BAD_REQUEST)

    specs_data = data.pop('specs', [])
    images_data = data.pop('images', [])

    with transaction.atomic():
        product = Product.objects.create(
            product_code=product_code,
            slug=data.get('slug') or _unique_slug(name),
            category_id=data.get('category') or None,
            component_type=data.get('component_type') or 'Other',
            name=name,
            price=data['price'],
            old_price=data.get('old_price') or None,
            badge=data.get('badge') or None,
            stock_quantity=int(data.get('stock_quantity') or 0),
            warranty_months=int(data.get('warranty_months') or 36),
            short_specs=data.get('short_specs') or '',
            description=data.get('description') or '',
            image_url=data.get('image_url') or '',
            is_active=bool(data.get('is_active', True)),
            socket=data.get('socket') or None,
            ram_type=data.get('ram_type') or None,
            bus_speed=data.get('bus_speed') or None,
            max_bus=data.get('max_bus') or None,
            tdp=data.get('tdp') or None,
            psu_wattage=data.get('psu_wattage') or None,
            form_factor=data.get('form_factor') or None,
            supported_form_factors=data.get('supported_form_factors') or None,
        )

        for idx, sp in enumerate(specs_data):
            if isinstance(sp, dict) and sp.get('spec_name') and sp.get('spec_value'):
                ProductSpec.objects.create(
                    product=product,
                    spec_name=sp['spec_name'],
                    spec_value=sp['spec_value'],
                    sort_order=sp.get('sort_order', idx),
                )

        for idx, img in enumerate(images_data):
            url = img.get('image_url') if isinstance(img, dict) else str(img)
            if url:
                ProductImage.objects.create(product=product, image_url=url, sort_order=idx)

    return Response(ProductDetailSerializer(product).data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PATCH', 'DELETE'])
def product_detail(request, slug_or_id):
    if str(slug_or_id).isdigit():
        product = Product.objects.select_related('category').filter(product_id=int(slug_or_id)).first()
    else:
        product = Product.objects.select_related('category').filter(slug=slug_or_id).first()

    if not product:
        return Response({'detail': 'Không tìm thấy sản phẩm.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        return Response(ProductDetailSerializer(product).data)

    # Kiểm tra đăng nhập cho PATCH / DELETE
    user = request.user
    if not (user and getattr(user, 'role', None) in ('Staff', 'Admin')):
        return Response({'detail': 'Bạn không có quyền chỉnh sửa sản phẩm.'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'DELETE':
        if user.role != 'Admin':
            return Response({'detail': 'Chỉ Quản trị viên mới được xóa sản phẩm.'}, status=status.HTTP_403_FORBIDDEN)
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    # PATCH: Kiểm tra phân quyền chi tiết cho Staff
    data = request.data
    price_fields = {'price', 'old_price'}
    stock_fields = {'stock_quantity'}
    requested_fields = set(data.keys())

    if requested_fields & price_fields and not check_staff_permission(user, 'can_edit_price'):
        return Response({'detail': 'Bạn chưa được cấp quyền cập nhật giá bán.'}, status=status.HTTP_403_FORBIDDEN)

    if requested_fields & stock_fields and not check_staff_permission(user, 'can_manage_stock'):
        return Response({'detail': 'Bạn chưa được cấp quyền cập nhật tồn kho.'}, status=status.HTTP_403_FORBIDDEN)

    non_staff_fields = requested_fields - price_fields - stock_fields - {'specs', 'images'}
    if non_staff_fields and user.role != 'Admin':
        return Response({'detail': 'Nhân viên chỉ được phép cập nhật giá bán và số lượng tồn kho.'}, status=status.HTTP_403_FORBIDDEN)

    updatable = [
        'name', 'category_id', 'component_type', 'price', 'old_price', 'badge',
        'stock_quantity', 'warranty_months', 'short_specs', 'description',
        'image_url', 'is_active', 'socket', 'ram_type', 'bus_speed',
        'max_bus', 'tdp', 'psu_wattage', 'form_factor', 'supported_form_factors',
    ]
    for field in updatable:
        key = 'category' if field == 'category_id' else field
        if key in data:
            setattr(product, field, data[key])
    product.save()

    if user.role == 'Admin' and isinstance(data.get('specs'), list):
        product.specs.all().delete()
        for idx, sp in enumerate(data['specs']):
            if isinstance(sp, dict) and sp.get('spec_name') and sp.get('spec_value'):
                ProductSpec.objects.create(
                    product=product,
                    spec_name=sp['spec_name'],
                    spec_value=sp['spec_value'],
                    sort_order=sp.get('sort_order', idx),
                )

    return Response(ProductDetailSerializer(product).data)


# ==================== SERIAL / IMEI MANAGEMENT ====================

@api_view(['GET', 'POST'])
@permission_classes([IsStaffOrAdmin])
def serial_list_create(request):
    if not check_staff_permission(request.user, 'can_manage_stock'):
        return Response({'detail': 'Bạn không có quyền quản lý kho / Serial.'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'GET':
        qs = SerialItem.objects.select_related('product').all().order_by('-serial_id')
        product_id = request.query_params.get('product_id')
        if product_id and product_id.isdigit():
            qs = qs.filter(product_id=int(product_id))

        st = request.query_params.get('status')
        if st:
            qs = qs.filter(status=st)

        q = (request.query_params.get('search') or request.query_params.get('q') or '').strip()
        if q:
            qs = qs.filter(Q(serial_number__icontains=q) | Q(product__name__icontains=q) | Q(product__product_code__icontains=q))

        return Response(SerialItemSerializer(qs, many=True).data)

    # POST: Nhập 1 hoặc danh sách nhiều Serial mới cho sản phẩm
    product_id = request.data.get('product_id') or request.data.get('product')
    product = Product.objects.filter(product_id=product_id).first()
    if not product:
        return Response({'detail': 'Vui lòng chọn sản phẩm hợp lệ.'}, status=status.HTTP_400_BAD_REQUEST)

    raw_serials = request.data.get('serial_numbers')
    if not raw_serials and request.data.get('serial_number'):
        raw_serials = [request.data.get('serial_number')]

    if not isinstance(raw_serials, list) or not raw_serials:
        return Response({'detail': 'Vui lòng nhập ít nhất 1 mã Serial.'}, status=status.HTTP_400_BAD_REQUEST)

    cleaned_serials = []
    for s in raw_serials:
        code = str(s).strip().upper()
        if code and code not in cleaned_serials:
            cleaned_serials.append(code)

    duplicates = list(
        SerialItem.objects.filter(serial_number__in=cleaned_serials).values_list('serial_number', flat=True)
    )
    if duplicates:
        return Response(
            {'detail': f"Các mã Serial sau đã tồn tại: {', '.join(duplicates)}"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    sync_stock = bool(request.data.get('sync_stock', True))
    with transaction.atomic():
        created_items = [
            SerialItem.objects.create(product=product, serial_number=code, status='In_Stock')
            for code in cleaned_serials
        ]
        if sync_stock:
            product.stock_quantity = (product.stock_quantity or 0) + len(created_items)
            product.save(update_fields=['stock_quantity'])

    return Response(SerialItemSerializer(created_items, many=True).data, status=status.HTTP_201_CREATED)


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsStaffOrAdmin])
def serial_detail(request, serial_id):
    if not check_staff_permission(request.user, 'can_manage_stock'):
        return Response({'detail': 'Bạn không có quyền quản lý kho / Serial.'}, status=status.HTTP_403_FORBIDDEN)

    item = SerialItem.objects.select_related('product').filter(serial_id=serial_id).first()
    if not item:
        return Response({'detail': 'Không tìm thấy mã Serial.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'DELETE':
        if item.status == 'Sold':
            return Response({'detail': 'Không thể xóa Serial đã bán cho khách.'}, status=status.HTTP_400_BAD_REQUEST)
        with transaction.atomic():
            if item.status == 'In_Stock' and item.product.stock_quantity > 0:
                item.product.stock_quantity -= 1
                item.product.save(update_fields=['stock_quantity'])
            item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    new_status = request.data.get('status')
    valid_statuses = {'In_Stock', 'Sold', 'In_Warranty', 'Broken'}
    if new_status not in valid_statuses:
        return Response({'detail': 'Trạng thái Serial không hợp lệ.'}, status=status.HTTP_400_BAD_REQUEST)

    old_status = item.status
    if old_status != new_status:
        with transaction.atomic():
            if old_status == 'In_Stock' and new_status != 'In_Stock' and item.product.stock_quantity > 0:
                item.product.stock_quantity -= 1
                item.product.save(update_fields=['stock_quantity'])
            elif old_status != 'In_Stock' and new_status == 'In_Stock':
                item.product.stock_quantity += 1
                item.product.save(update_fields=['stock_quantity'])
            item.status = new_status
            item.save(update_fields=['status'])

    return Response(SerialItemSerializer(item).data)


@api_view(['GET'])
def serial_warranty_lookup(request, serial_number):
    code = serial_number.strip().upper()
    item = SerialItem.objects.select_related('product').filter(serial_number__iexact=code).first()
    if not item:
        return Response({'detail': 'Không tìm thấy thông tin bảo hành cho mã Serial này.'}, status=status.HTTP_404_NOT_FOUND)
    return Response(SerialItemSerializer(item).data)