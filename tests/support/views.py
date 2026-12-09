import re
from decimal import Decimal
from django.db import transaction
from django.db.models import Avg, Q
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from accounts.permissions import IsAuthenticatedUser, check_staff_permission
from catalog.models import Product, SerialItem
from .models import SupportTicket, Review
from .serializers import SupportTicketSerializer, ReviewSerializer


def _generate_ticket_code() -> str:
    existing = SupportTicket.objects.filter(ticket_code__startswith='TK').values_list('ticket_code', flat=True)
    max_num = 0
    for code in existing:
        digits = re.sub(r'\D', '', code)
        if digits:
            max_num = max(max_num, int(digits))
    return f"TK{str(max_num + 1).zfill(3)}"


def _sync_product_rating(product: Product):
    agg = Review.objects.filter(product=product).aggregate(avg=Avg('rating'))
    count = Review.objects.filter(product=product).count()
    avg_val = agg['avg']
    product.review_count = count
    product.rating_avg = Decimal(str(round(avg_val, 1))) if avg_val is not None else None
    product.save(update_fields=['review_count', 'rating_avg'])


# ==================== SUPPORT TICKETS ====================

@api_view(['GET', 'POST'])
def ticket_list_create(request):
    user = request.user if getattr(request.user, 'user_id', None) else None

    if request.method == 'GET':
        if not user:
            return Response({'detail': 'Vui lòng đăng nhập để xem phiếu hỗ trợ.'}, status=status.HTTP_401_UNAUTHORIZED)

        qs = SupportTicket.objects.select_related('user', 'staff', 'serial__product').all()
        if user.role not in ('Staff', 'Admin'):
            cond = Q(user=user)
            if user.phone:
                cond |= Q(contact_phone=user.phone)
            qs = qs.filter(cond)

        st = request.query_params.get('status')
        if st:
            qs = qs.filter(status=st)

        t_type = request.query_params.get('ticket_type')
        if t_type:
            qs = qs.filter(ticket_type=t_type)

        q = (request.query_params.get('search') or request.query_params.get('q') or '').strip()
        if q:
            qs = qs.filter(
                Q(ticket_code__icontains=q)
                | Q(contact_name__icontains=q)
                | Q(contact_phone__icontains=q)
                | Q(detail__icontains=q)
            )

        return Response(SupportTicketSerializer(qs, many=True).data)

    # POST: Tạo phiếu hỗ trợ / bảo hành / tư vấn mới
    data = request.data
    valid_types = {'Warranty', 'Consulting', 'Return', 'Order_Lookup', 'Other'}
    ticket_type = data.get('ticket_type') if data.get('ticket_type') in valid_types else 'Consulting'
    contact_name = str(data.get('contact_name') or (user.full_name if user else '')).strip()
    contact_phone = re.sub(r'[\s.-]', '', str(data.get('contact_phone') or (user.phone if user else '')).strip())
    contact_email = str(data.get('contact_email') or (user.email if user else '')).strip() or None
    detail = str(data.get('detail') or '').strip()

    if not contact_name or not contact_phone or not detail:
        return Response(
            {'detail': 'Vui lòng điền đầy đủ họ tên, số điện thoại và nội dung yêu cầu.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    serial_obj = None
    serial_code = str(data.get('serial_number') or '').strip().upper()
    if serial_code:
        serial_obj = SerialItem.objects.filter(serial_number__iexact=serial_code).first()
        if not serial_obj and ticket_type == 'Warranty':
            return Response(
                {'detail': f'Không tìm thấy mã Serial {serial_code} trong hệ thống bảo hành của NTH PC.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

    ticket = SupportTicket.objects.create(
        ticket_code=_generate_ticket_code(),
        ticket_type=ticket_type,
        user=user,
        contact_name=contact_name,
        contact_phone=contact_phone,
        contact_email=contact_email,
        serial=serial_obj,
        detail=detail,
        status='Received',
    )
    ticket = SupportTicket.objects.select_related('user', 'staff', 'serial__product').get(pk=ticket.pk)
    return Response(SupportTicketSerializer(ticket).data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def ticket_public_lookup(request):
    ticket_code = (request.query_params.get('ticket_code') or '').strip().upper()
    phone = re.sub(r'[\s.-]', '', (request.query_params.get('phone') or '').strip())
    if not ticket_code or not phone:
        return Response({'detail': 'Vui lòng nhập mã phiếu hỗ trợ và số điện thoại.'}, status=status.HTTP_400_BAD_REQUEST)

    ticket = (
        SupportTicket.objects.select_related('user', 'staff', 'serial__product')
        .filter(ticket_code__iexact=ticket_code, contact_phone=phone)
        .first()
    )
    if not ticket:
        return Response({'detail': 'Không tìm thấy phiếu hỗ trợ khớp với thông tin đã nhập.'}, status=status.HTTP_404_NOT_FOUND)

    return Response(SupportTicketSerializer(ticket).data)


@api_view(['GET', 'PATCH'])
def ticket_detail(request, ticket_code_or_id):
    user = request.user if getattr(request.user, 'user_id', None) else None
    if not user:
        return Response({'detail': 'Vui lòng đăng nhập để xem chi tiết phiếu hỗ trợ.'}, status=status.HTTP_401_UNAUTHORIZED)

    qs = SupportTicket.objects.select_related('user', 'staff', 'serial__product')
    if str(ticket_code_or_id).isdigit():
        ticket = qs.filter(ticket_id=int(ticket_code_or_id)).first()
    else:
        ticket = qs.filter(ticket_code__iexact=ticket_code_or_id).first()

    if not ticket:
        return Response({'detail': 'Không tìm thấy phiếu hỗ trợ.'}, status=status.HTTP_404_NOT_FOUND)

    is_staff_or_admin = user.role in ('Staff', 'Admin')
    if not is_staff_or_admin and ticket.user_id != user.user_id and ticket.contact_phone != user.phone:
        return Response({'detail': 'Bạn không có quyền truy cập phiếu này.'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'GET':
        return Response(SupportTicketSerializer(ticket).data)

    if not is_staff_or_admin or not check_staff_permission(user, 'can_handle_support'):
        return Response({'detail': 'Bạn chưa được cấp quyền xử lý phiếu hỗ trợ.'}, status=status.HTTP_403_FORBIDDEN)

    new_status = request.data.get('status')
    if new_status:
        if new_status not in ('Received', 'Processing', 'Resolved'):
            return Response({'detail': 'Trạng thái phiếu không hợp lệ.'}, status=status.HTTP_400_BAD_REQUEST)
        ticket.status = new_status
        if new_status == 'Resolved' and not ticket.resolved_at:
            ticket.resolved_at = timezone.now()

    if 'resolution_notes' in request.data:
        ticket.resolution_notes = str(request.data['resolution_notes']).strip()

    if not ticket.staff_id:
        ticket.staff = user

    ticket.save()
    ticket.refresh_from_db()
    return Response(SupportTicketSerializer(ticket).data)


# ==================== PRODUCT REVIEWS ====================

@api_view(['GET', 'POST'])
def product_review_list_create(request, product_id):
    product = Product.objects.filter(product_id=product_id).first()
    if not product:
        return Response({'detail': 'Không tìm thấy sản phẩm.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        reviews = Review.objects.select_related('user').filter(product=product)
        return Response(ReviewSerializer(reviews, many=True).data)

    user = request.user if getattr(request.user, 'user_id', None) else None
    if not user:
        return Response({'detail': 'Vui lòng đăng nhập để gửi đánh giá.'}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        rating = int(request.data.get('rating'))
    except (TypeError, ValueError):
        return Response({'detail': 'Số sao đánh giá phải từ 1 đến 5.'}, status=status.HTTP_400_BAD_REQUEST)

    if rating < 1 or rating > 5:
        return Response({'detail': 'Số sao đánh giá phải nằm trong khoảng 1 đến 5.'}, status=status.HTTP_400_BAD_REQUEST)

    comment = str(request.data.get('comment') or '').strip()

    with transaction.atomic():
        review, created = Review.objects.update_or_create(
            product=product,
            user=user,
            defaults={'rating': rating, 'comment': comment},
        )
        _sync_product_rating(product)

    review = Review.objects.select_related('user').get(pk=review.pk)
    return Response(
        ReviewSerializer(review).data,
        status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
    )


@api_view(['DELETE'])
@permission_classes([IsAuthenticatedUser])
def review_delete(request, review_id):
    review = Review.objects.select_related('product').filter(review_id=review_id).first()
    if not review:
        return Response({'detail': 'Không tìm thấy đánh giá.'}, status=status.HTTP_404_NOT_FOUND)

    if request.user.role != 'Admin' and review.user_id != request.user.user_id:
        return Response({'detail': 'Bạn không có quyền xóa đánh giá này.'}, status=status.HTTP_403_FORBIDDEN)

    product = review.product
    with transaction.atomic():
        review.delete()
        _sync_product_rating(product)

    return Response(status=status.HTTP_204_NO_CONTENT)