import re
from datetime import timedelta
from decimal import Decimal
from django.db import transaction
from django.db.models import Q, Sum
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from accounts.permissions import (
    IsAuthenticatedUser,
    IsAdminRole,
    IsStaffOrAdmin,
    check_staff_permission,
)
from catalog.models import Product, SerialItem
from .models import Voucher, Cart, CartItem, Order, OrderItem
from .serializers import VoucherSerializer, CartItemSerializer, OrderSerializer


def _generate_order_code() -> str:
    existing = Order.objects.filter(order_code__startswith='DH').values_list('order_code', flat=True)
    max_num = 0
    for code in existing:
        digits = re.sub(r'\D', '', code)
        if digits:
            max_num = max(max_num, int(digits))
    return f"DH{str(max_num + 1).zfill(3)}"


def _evaluate_voucher(code: str, subtotal: Decimal):
    clean_code = (code or '').strip().upper()
    if not clean_code:
        return None, Decimal('0'), 'Vui lòng nhập mã giảm giá.'

    voucher = Voucher.objects.filter(code__iexact=clean_code).first()
    if not voucher or not voucher.is_active:
        return None, Decimal('0'), 'Mã giảm giá không tồn tại hoặc đã ngừng áp dụng.'

    if voucher.quantity <= 0:
        return None, Decimal('0'), 'Mã giảm giá đã hết lượt sử dụng.'

    if voucher.expiry_date:
        exp = voucher.expiry_date
        if timezone.is_naive(exp):
            exp = timezone.make_aware(exp, timezone.get_current_timezone())
        if exp < timezone.now():
            return None, Decimal('0'), 'Mã giảm giá đã hết hạn sử dụng.'

    if subtotal < voucher.min_order_value:
        min_fmt = f"{int(voucher.min_order_value):,}".replace(',', '.')
        return None, Decimal('0'), f"Đơn hàng tối thiểu {min_fmt}đ để áp dụng mã này."

    if voucher.discount_type == 'Percent':
        discount = (subtotal * voucher.discount_value) / Decimal('100')
        if voucher.max_discount_amount and discount > voucher.max_discount_amount:
            discount = voucher.max_discount_amount
    else:
        discount = voucher.discount_value

    if discount > subtotal:
        discount = subtotal

    return voucher, discount.quantize(Decimal('1')), None


def _serialize_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    items = CartItem.objects.select_related('product').filter(cart=cart).order_by('cart_item_id')
    serialized = CartItemSerializer(items, many=True).data
    subtotal = sum((item.product.price * item.quantity for item in items), Decimal('0'))
    total_items = sum(item.quantity for item in items)
    return {
        'cart_id': cart.cart_id,
        'items': serialized,
        'total_items': total_items,
        'subtotal': subtotal,
    }


# ==================== VOUCHERS ====================

@api_view(['GET', 'POST'])
def voucher_list_create(request):
    if request.method == 'GET':
        qs = Voucher.objects.all().order_by('-voucher_id')
        include_all = request.query_params.get('all') in ('1', 'true', 'True')
        is_staff_or_admin = bool(request.user and getattr(request.user, 'role', None) in ('Staff', 'Admin'))
        if not (include_all and is_staff_or_admin):
            qs = qs.filter(is_active=True, quantity__gt=0)
        return Response(VoucherSerializer(qs, many=True).data)

    if not (request.user and getattr(request.user, 'role', None) == 'Admin'):
        return Response({'detail': 'Chỉ Quản trị viên mới có quyền tạo mã giảm giá.'}, status=status.HTTP_403_FORBIDDEN)

    data = request.data.copy()
    data['code'] = str(data.get('code') or '').strip().upper()
    serializer = VoucherSerializer(data=data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAdminRole])
def voucher_detail(request, voucher_id):
    voucher = Voucher.objects.filter(voucher_id=voucher_id).first()
    if not voucher:
        return Response({'detail': 'Không tìm thấy mã giảm giá.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'DELETE':
        voucher.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    data = request.data.copy()
    if 'code' in data:
        data['code'] = str(data['code']).strip().upper()
    serializer = VoucherSerializer(voucher, data=data, partial=True)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    serializer.save()
    return Response(serializer.data)


@api_view(['POST'])
def voucher_apply(request):
    code = request.data.get('code') or request.data.get('voucher_code') or ''
    try:
        subtotal = Decimal(str(request.data.get('subtotal') or request.data.get('total_amount') or 0))
    except Exception:
        return Response({'detail': 'Tổng tiền đơn hàng không hợp lệ.'}, status=status.HTTP_400_BAD_REQUEST)

    voucher, discount, error_msg = _evaluate_voucher(code, subtotal)
    if error_msg:
        return Response({'detail': error_msg}, status=status.HTTP_400_BAD_REQUEST)

    return Response({
        'voucher': VoucherSerializer(voucher).data,
        'subtotal': subtotal,
        'discount_amount': discount,
        'final_amount': max(Decimal('0'), subtotal - discount),
    })


# ==================== SHOPPING CART ====================

@api_view(['GET'])
@permission_classes([IsAuthenticatedUser])
def cart_detail(request):
    return Response(_serialize_cart(request.user))


@api_view(['POST'])
@permission_classes([IsAuthenticatedUser])
def cart_add_item(request):
    product_id = request.data.get('product_id')
    variant = str(request.data.get('variant') or 'Chính hãng · Bảo hành 36 tháng').strip()
    try:
        quantity = int(request.data.get('quantity') or 1)
    except (TypeError, ValueError):
        quantity = 1

    if quantity <= 0:
        return Response({'detail': 'Số lượng sản phẩm phải lớn hơn 0.'}, status=status.HTTP_400_BAD_REQUEST)

    product = Product.objects.filter(product_id=product_id, is_active=True).first()
    if not product:
        return Response({'detail': 'Sản phẩm không tồn tại hoặc đã ngừng kinh doanh.'}, status=status.HTTP_404_NOT_FOUND)

    cart, _ = Cart.objects.get_or_create(user=request.user)
    item = CartItem.objects.filter(cart=cart, product=product, variant=variant).first()
    new_qty = (item.quantity + quantity) if item else quantity

    if new_qty > product.stock_quantity:
        return Response(
            {'detail': f"Sản phẩm '{product.name}' chỉ còn {product.stock_quantity} chiếc trong kho."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if item:
        item.quantity = new_qty
        item.save(update_fields=['quantity'])
    else:
        CartItem.objects.create(cart=cart, product=product, variant=variant, quantity=quantity)

    return Response(_serialize_cart(request.user), status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticatedUser])
def cart_sync(request):
    items = request.data.get('items')
    if not isinstance(items, list):
        return Response({'detail': 'Danh sách sản phẩm đồng bộ không hợp lệ.'}, status=status.HTTP_400_BAD_REQUEST)

    cart, _ = Cart.objects.get_or_create(user=request.user)
    for entry in items:
        if not isinstance(entry, dict):
            continue
        pid = entry.get('product_id')
        qty = int(entry.get('quantity') or 1)
        variant = str(entry.get('variant') or 'Chính hãng · Bảo hành 36 tháng').strip()
        if not pid or qty <= 0:
            continue

        product = Product.objects.filter(product_id=pid, is_active=True).first()
        if not product or product.stock_quantity <= 0:
            continue

        existing = CartItem.objects.filter(cart=cart, product=product, variant=variant).first()
        target_qty = min((existing.quantity + qty) if existing else qty, product.stock_quantity)
        if existing:
            existing.quantity = target_qty
            existing.save(update_fields=['quantity'])
        else:
            CartItem.objects.create(cart=cart, product=product, variant=variant, quantity=target_qty)

    return Response(_serialize_cart(request.user))


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAuthenticatedUser])
def cart_item_detail(request, cart_item_id):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    item = CartItem.objects.select_related('product').filter(cart=cart, cart_item_id=cart_item_id).first()
    if not item:
        return Response({'detail': 'Không tìm thấy sản phẩm trong giỏ hàng.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'DELETE':
        item.delete()
        return Response(_serialize_cart(request.user))

    try:
        quantity = int(request.data.get('quantity'))
    except (TypeError, ValueError):
        return Response({'detail': 'Số lượng không hợp lệ.'}, status=status.HTTP_400_BAD_REQUEST)

    if quantity <= 0:
        item.delete()
        return Response(_serialize_cart(request.user))

    if quantity > item.product.stock_quantity:
        return Response(
            {'detail': f"Kho chỉ còn {item.product.stock_quantity} sản phẩm."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    item.quantity = quantity
    item.save(update_fields=['quantity'])
    return Response(_serialize_cart(request.user))


@api_view(['DELETE'])
@permission_classes([IsAuthenticatedUser])
def cart_clear(request):
    cart = Cart.objects.filter(user=request.user).first()
    if cart:
        cart.items.all().delete()
    return Response(_serialize_cart(request.user))


# ==================== ORDERS ====================

@api_view(['GET', 'POST'])
def order_list_create(request):
    user = request.user if getattr(request.user, 'user_id', None) else None

    if request.method == 'GET':
        if not user:
            return Response({'detail': 'Vui lòng đăng nhập để xem danh sách đơn hàng.'}, status=status.HTTP_401_UNAUTHORIZED)

        if user.role in ('Staff', 'Admin'):
            qs = Order.objects.select_related('user', 'voucher').prefetch_related('items__product', 'items__serials').all()
        else:
            qs = Order.objects.select_related('user', 'voucher').prefetch_related('items__product', 'items__serials').filter(user=user)

        st = request.query_params.get('status')
        if st:
            qs = qs.filter(status=st)

        q = (request.query_params.get('search') or request.query_params.get('q') or '').strip()
        if q:
            qs = qs.filter(
                Q(order_code__icontains=q)
                | Q(recipient_name__icontains=q)
                | Q(recipient_phone__icontains=q)
            )

        return Response(OrderSerializer(qs, many=True).data)

    # POST: Tạo đơn hàng mới (hỗ trợ cả khách đã đăng nhập & đặt hàng nhanh)
    data = request.data
    recipient_name = str(data.get('recipient_name') or (user.full_name if user else '')).strip()
    recipient_phone = str(data.get('recipient_phone') or (user.phone if user else '')).strip()
    recipient_email = str(data.get('recipient_email') or (user.email if user else '')).strip() or None
    shipping_district = str(data.get('shipping_district') or 'Hà Nội').strip()
    shipping_address = str(data.get('shipping_address') or (user.address if user else '')).strip()
    payment_method = data.get('payment_method') if data.get('payment_method') in ('COD', 'VietQR') else 'COD'
    voucher_code = str(data.get('voucher_code') or '').strip()

    if not recipient_name or not recipient_phone or not shipping_address:
        return Response(
            {'detail': 'Vui lòng điền đầy đủ họ tên, số điện thoại và địa chỉ nhận hàng.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    raw_items = data.get('items')
    use_db_cart = False
    if not raw_items and user:
        cart = Cart.objects.filter(user=user).first()
        if cart:
            raw_items = [
                {'product_id': ci.product_id, 'quantity': ci.quantity, 'variant': ci.variant}
                for ci in cart.items.all()
            ]
            use_db_cart = True

    if not isinstance(raw_items, list) or not raw_items:
        return Response({'detail': 'Giỏ hàng trống, không thể tạo đơn hàng.'}, status=status.HTTP_400_BAD_REQUEST)

    with transaction.atomic():
        validated_lines = []
        total_amount = Decimal('0')

        for entry in raw_items:
            pid = entry.get('product_id')
            qty = int(entry.get('quantity') or 1)
            variant = str(entry.get('variant') or 'Chính hãng · Bảo hành 36 tháng').strip()
            if qty <= 0:
                return Response({'detail': 'Số lượng sản phẩm phải lớn hơn 0.'}, status=status.HTTP_400_BAD_REQUEST)

            product = Product.objects.select_for_update().filter(product_id=pid, is_active=True).first()
            if not product:
                return Response({'detail': f'Sản phẩm ID {pid} không tồn tại hoặc đã ngừng bán.'}, status=status.HTTP_400_BAD_REQUEST)

            if product.stock_quantity < qty:
                return Response(
                    {'detail': f"Sản phẩm '{product.name}' chỉ còn {product.stock_quantity} chiếc trong kho."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            validated_lines.append((product, qty, variant))
            total_amount += product.price * qty

        voucher = None
        discount_amount = Decimal('0')
        if voucher_code:
            voucher, discount_amount, err = _evaluate_voucher(voucher_code, total_amount)
            if err:
                return Response({'detail': err}, status=status.HTTP_400_BAD_REQUEST)
            voucher.quantity -= 1
            voucher.save(update_fields=['quantity'])

        final_amount = max(Decimal('0'), total_amount - discount_amount)

        order = Order.objects.create(
            order_code=_generate_order_code(),
            user=user,
            voucher=voucher,
            recipient_name=recipient_name,
            recipient_phone=recipient_phone,
            recipient_email=recipient_email,
            shipping_district=shipping_district,
            shipping_address=shipping_address,
            total_amount=total_amount,
            discount_amount=discount_amount,
            final_amount=final_amount,
            status='Pending',
            payment_method=payment_method,
        )

        now = timezone.now()
        for product, qty, variant in validated_lines:
            order_item = OrderItem.objects.create(
                order=order,
                product=product,
                variant=variant,
                quantity=qty,
                price_at_purchase=product.price,
            )

            # Trừ tồn kho sản phẩm
            product.stock_quantity -= qty
            product.save(update_fields=['stock_quantity'])

            # Tự động xuất kho các mã Serial khả dụng (nếu có) và kích hoạt hạn bảo hành
            available_serials = list(
                SerialItem.objects.select_for_update()
                .filter(product=product, status='In_Stock')
                .order_by('serial_id')[:qty]
            )
            warranty_end = (now + timedelta(days=30 * (product.warranty_months or 36))).date()
            for sn in available_serials:
                sn.order_item = order_item
                sn.status = 'Sold'
                sn.sold_date = now
                sn.warranty_end_date = warranty_end
                sn.save(update_fields=['order_item', 'status', 'sold_date', 'warranty_end_date'])

        if user and (use_db_cart or data.get('clear_cart', True)):
            CartItem.objects.filter(cart__user=user).delete()

    order = Order.objects.select_related('user', 'voucher').prefetch_related('items__product', 'items__serials').get(pk=order.pk)
    return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PATCH'])
def order_detail(request, order_code_or_id):
    user = request.user if getattr(request.user, 'user_id', None) else None
    if not user:
        return Response({'detail': 'Vui lòng đăng nhập để thao tác với đơn hàng.'}, status=status.HTTP_401_UNAUTHORIZED)

    qs = Order.objects.select_related('user', 'voucher').prefetch_related('items__product', 'items__serials')
    if str(order_code_or_id).isdigit():
        order = qs.filter(order_id=int(order_code_or_id)).first()
    else:
        order = qs.filter(order_code__iexact=order_code_or_id).first()

    if not order:
        return Response({'detail': 'Không tìm thấy đơn hàng.'}, status=status.HTTP_404_NOT_FOUND)

    is_staff_or_admin = user.role in ('Staff', 'Admin')
    if not is_staff_or_admin and order.user_id != user.user_id:
        return Response({'detail': 'Bạn không có quyền xem đơn hàng này.'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'GET':
        return Response(OrderSerializer(order).data)

    # PATCH: Cập nhật trạng thái đơn hàng
    new_status = request.data.get('status')
    valid_statuses = {'Pending', 'Shipping', 'Completed', 'Cancelled'}
    if new_status not in valid_statuses:
        return Response({'detail': 'Trạng thái đơn hàng không hợp lệ.'}, status=status.HTTP_400_BAD_REQUEST)

    if not is_staff_or_admin:
        if new_status != 'Cancelled' or order.status != 'Pending':
            return Response(
                {'detail': 'Khách hàng chỉ có thể hủy đơn khi đơn đang ở trạng thái Chờ xử lý (Pending).'},
                status=status.HTTP_403_FORBIDDEN,
            )
    else:
        if not check_staff_permission(user, 'can_process_orders'):
            return Response({'detail': 'Bạn chưa được cấp quyền xử lý đơn hàng.'}, status=status.HTTP_403_FORBIDDEN)

    old_status = order.status
    if old_status == new_status:
        return Response(OrderSerializer(order).data)

    if old_status == 'Cancelled' and new_status != 'Cancelled':
        return Response({'detail': 'Không thể khôi phục đơn hàng đã hủy.'}, status=status.HTTP_400_BAD_REQUEST)

    with transaction.atomic():
        if new_status == 'Cancelled' and old_status != 'Cancelled':
            # Hoàn lại tồn kho, giải phóng Serial và hoàn lượt mã giảm giá
            for item in order.items.select_related('product').all():
                if item.product:
                    item.product.stock_quantity += item.quantity
                    item.product.save(update_fields=['stock_quantity'])

                SerialItem.objects.filter(order_item=item).update(
                    order_item=None,
                    status='In_Stock',
                    sold_date=None,
                    warranty_end_date=None,
                )

            if order.voucher:
                order.voucher.quantity += 1
                order.voucher.save(update_fields=['quantity'])

        order.status = new_status
        order.save(update_fields=['status'])

    order.refresh_from_db()
    return Response(OrderSerializer(order).data)


@api_view(['GET'])
def order_public_lookup(request):
    order_code = (request.query_params.get('order_code') or '').strip().upper()
    phone = re.sub(r'[\s.-]', '', (request.query_params.get('phone') or '').strip())
    if not order_code or not phone:
        return Response({'detail': 'Vui lòng nhập mã đơn hàng và số điện thoại đặt hàng.'}, status=status.HTTP_400_BAD_REQUEST)

    order = (
        Order.objects.select_related('user', 'voucher')
        .prefetch_related('items__product', 'items__serials')
        .filter(order_code__iexact=order_code, recipient_phone=phone)
        .first()
    )
    if not order:
        return Response({'detail': 'Không tìm thấy đơn hàng khớp với thông tin đã nhập.'}, status=status.HTTP_404_NOT_FOUND)

    return Response(OrderSerializer(order).data)


@api_view(['GET'])
@permission_classes([IsStaffOrAdmin])
def order_dashboard_stats(request):
    revenue = (
        Order.objects.exclude(status='Cancelled').aggregate(total=Sum('final_amount'))['total']
        or Decimal('0')
    )
    return Response({
        'total_revenue': revenue,
        'total_orders': Order.objects.count(),
        'pending_orders': Order.objects.filter(status='Pending').count(),
        'shipping_orders': Order.objects.filter(status='Shipping').count(),
        'completed_orders': Order.objects.filter(status='Completed').count(),
        'cancelled_orders': Order.objects.filter(status='Cancelled').count(),
        'low_stock_products': Product.objects.filter(is_active=True, stock_quantity__lte=5).count(),
    })