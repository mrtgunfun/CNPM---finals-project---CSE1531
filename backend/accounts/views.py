import re
from django.db import transaction
from django.db.models import Q
from django.contrib.auth.hashers import make_password, check_password
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import User, StaffPermission
from .serializers import UserSerializer, CustomerRegisterSerializer
from .authentication import get_tokens_for_user
from .permissions import IsAuthenticatedUser, IsAdminRole


def _generate_user_code(role: str) -> str:
    prefix_map = {'Customer': 'KH', 'Staff': 'NV', 'Admin': 'AD'}
    pad_map = {'Customer': 2, 'Staff': 3, 'Admin': 2}
    prefix = prefix_map.get(role, 'KH')
    pad = pad_map.get(role, 2)

    existing_codes = User.objects.filter(user_code__startswith=prefix).values_list('user_code', flat=True)
    max_num = 0
    for code in existing_codes:
        digits = re.sub(r'\D', '', code)
        if digits:
            max_num = max(max_num, int(digits))
    return f"{prefix}{str(max_num + 1).zfill(pad)}"


def _verify_password(raw_password: str, stored_hash: str) -> bool:
    if not stored_hash:
        return False
    return check_password(raw_password, stored_hash) or (stored_hash == raw_password)


@api_view(['POST'])
def customer_register(request):
    serializer = CustomerRegisterSerializer(data=request.data)
    if not serializer.is_valid():
        first_err = next(iter(serializer.errors.values()))[0]
        return Response({'detail': str(first_err), 'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data
    user = User.objects.create(
        user_code=_generate_user_code('Customer'),
        full_name=data['full_name'],
        email=data['email'],
        phone=data['phone'],
        address=data.get('address') or 'Hà Nội',
        password_hash=make_password(data['password']),
        role='Customer',
        is_active=True,
    )
    tokens = get_tokens_for_user(user)
    return Response({
        'user': UserSerializer(user).data,
        'tokens': tokens,
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def customer_login(request):
    identifier = str(request.data.get('identifier') or request.data.get('email') or '').strip()
    password = str(request.data.get('password') or '')

    if not identifier or not password:
        return Response({'detail': 'Vui lòng nhập đầy đủ tài khoản và mật khẩu.'}, status=status.HTTP_400_BAD_REQUEST)

    clean_phone = re.sub(r'[\s.-]', '', identifier)
    if clean_phone.startswith('+84'):
        clean_phone = '0' + clean_phone[3:]

    user = User.objects.filter(role='Customer').filter(
        Q(email__iexact=identifier) | Q(phone=clean_phone)
    ).first()

    if not user or not _verify_password(password, user.password_hash):
        return Response({'detail': 'Email/SĐT hoặc mật khẩu không chính xác.'}, status=status.HTTP_401_UNAUTHORIZED)

    if not user.is_active:
        return Response({'detail': 'Tài khoản của bạn hiện đang tạm khóa.'}, status=status.HTTP_403_FORBIDDEN)

    return Response({
        'user': UserSerializer(user).data,
        'tokens': get_tokens_for_user(user),
    })


@api_view(['POST'])
def staff_login(request):
    identifier = str(request.data.get('identifier') or request.data.get('email') or '').strip()
    password = str(request.data.get('password') or '')

    if not identifier or not password:
        return Response({'detail': 'Vui lòng nhập Email hoặc Mã nhân viên và mật khẩu.'}, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.filter(role='Staff').filter(
        Q(email__iexact=identifier) | Q(user_code__iexact=identifier)
    ).first()

    if not user or not _verify_password(password, user.password_hash):
        return Response({'detail': 'Thông tin đăng nhập nhân viên không chính xác.'}, status=status.HTTP_401_UNAUTHORIZED)

    if not user.is_active:
        return Response({'detail': 'Tài khoản nhân viên đang bị khóa.'}, status=status.HTTP_403_FORBIDDEN)

    return Response({
        'user': UserSerializer(user).data,
        'tokens': get_tokens_for_user(user),
    })


@api_view(['POST'])
def admin_login(request):
    email = str(request.data.get('email') or request.data.get('identifier') or '').strip()
    password = str(request.data.get('password') or '')

    if not email or not password:
        return Response({'detail': 'Vui lòng nhập Email quản trị và mật khẩu.'}, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.filter(role='Admin', email__iexact=email).first()
    if not user or not _verify_password(password, user.password_hash):
        return Response({'detail': 'Email quản trị hoặc mật khẩu không chính xác.'}, status=status.HTTP_401_UNAUTHORIZED)

    if not user.is_active:
        return Response({'detail': 'Tài khoản quản trị đang bị khóa.'}, status=status.HTTP_403_FORBIDDEN)

    return Response({
        'user': UserSerializer(user).data,
        'tokens': get_tokens_for_user(user),
    })


@api_view(['GET'])
@permission_classes([IsAuthenticatedUser])
def current_user_profile(request):
    return Response(UserSerializer(request.user).data)


@api_view(['GET', 'POST'])
@permission_classes([IsAdminRole])
def admin_users_list_create(request):
    if request.method == 'GET':
        role = request.query_params.get('role')
        qs = User.objects.all().order_by('user_id')
        if role in ('Customer', 'Staff', 'Admin'):
            qs = qs.filter(role=role)
        return Response(UserSerializer(qs, many=True).data)

    # POST: Admin tạo tài khoản nhân viên mới
    full_name = str(request.data.get('full_name') or '').strip()
    email = str(request.data.get('email') or '').strip().lower()
    phone = re.sub(r'[\s.-]', '', str(request.data.get('phone') or '').strip()) or None
    password = str(request.data.get('password') or '123456')
    department = str(request.data.get('department') or 'Bán hàng & Đơn hàng').strip()
    perms_data = request.data.get('permissions') or {}

    if not full_name or not email:
        return Response({'detail': 'Họ tên và Email nhân viên là bắt buộc.'}, status=status.HTTP_400_BAD_REQUEST)
    if User.objects.filter(email__iexact=email).exists():
        return Response({'detail': 'Email đã tồn tại trong hệ thống.'}, status=status.HTTP_400_BAD_REQUEST)

    with transaction.atomic():
        staff = User.objects.create(
            user_code=_generate_user_code('Staff'),
            full_name=full_name,
            email=email,
            phone=phone,
            password_hash=make_password(password),
            role='Staff',
            department=department,
            is_active=True,
        )
        StaffPermission.objects.create(
            user=staff,
            can_process_orders=bool(perms_data.get('can_process_orders', True)),
            can_manage_stock=bool(perms_data.get('can_manage_stock', True)),
            can_handle_support=bool(perms_data.get('can_handle_support', True)),
            can_edit_price=bool(perms_data.get('can_edit_price', True)),
        )

    return Response(UserSerializer(staff).data, status=status.HTTP_201_CREATED)


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAdminRole])
def admin_user_detail(request, user_id):
    user = User.objects.filter(user_id=user_id).first()
    if not user:
        return Response({'detail': 'Không tìm thấy người dùng.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'DELETE':
        if user.role == 'Admin':
            return Response({'detail': 'Không thể xóa tài khoản Admin.'}, status=status.HTTP_400_BAD_REQUEST)
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    if 'is_active' in request.data:
        user.is_active = bool(request.data['is_active'])
    if 'department' in request.data and user.role == 'Staff':
        user.department = str(request.data['department']).strip()
    if 'full_name' in request.data:
        user.full_name = str(request.data['full_name']).strip()
    user.save()

    if user.role == 'Staff' and isinstance(request.data.get('permissions'), dict):
        perms, _ = StaffPermission.objects.get_or_create(user=user)
        p = request.data['permissions']
        for field in ('can_process_orders', 'can_manage_stock', 'can_handle_support', 'can_edit_price'):
            if field in p:
                setattr(perms, field, bool(p[field]))
        perms.save()

    return Response(UserSerializer(user).data)