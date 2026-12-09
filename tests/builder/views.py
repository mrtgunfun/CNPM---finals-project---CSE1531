from decimal import Decimal
from django.db import transaction
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from accounts.permissions import IsAuthenticatedUser
from catalog.models import Product
from .models import BuildPC, BuildPCItem
from .serializers import BuildPCSerializer


def _analyze_compatibility(product_pairs):
    """
    product_pairs: list of (Product, quantity)
    Trả về dict đánh giá tương thích và công suất ước tính.
    """
    by_type = {}
    estimated_wattage = 75  # Công suất nền cho mainboard, quạt, ổ cứng
    total_price = Decimal('0')

    for product, qty in product_pairs:
        by_type.setdefault(product.component_type, []).append((product, qty))
        if product.tdp:
            estimated_wattage += product.tdp * qty
        total_price += product.price * qty

    errors = []
    warnings = []

    cpu = by_type.get('CPU', [(None, 0)])[0][0]
    mainboard = by_type.get('Mainboard', [(None, 0)])[0][0]
    ram_list = by_type.get('RAM', [])
    case = by_type.get('Case', [(None, 0)])[0][0]
    psu = by_type.get('PSU', [(None, 0)])[0][0]

    # 1. Kiểm tra Socket CPU & Mainboard
    if cpu and mainboard and cpu.socket and mainboard.socket:
        if cpu.socket.strip().upper() != mainboard.socket.strip().upper():
            errors.append(
                f"Xung đột Socket: CPU {cpu.name} dùng socket {cpu.socket}, "
                f"không tương thích với Mainboard {mainboard.name} ({mainboard.socket})."
            )

    # 2. Kiểm tra chuẩn RAM & Bus RAM với Mainboard
    for ram, _ in ram_list:
        if mainboard and mainboard.ram_type and ram.ram_type:
            if mainboard.ram_type.strip().upper() != ram.ram_type.strip().upper():
                errors.append(
                    f"Xung đột chuẩn RAM: Mainboard {mainboard.name} hỗ trợ {mainboard.ram_type}, "
                    f"không lắp được RAM {ram.name} ({ram.ram_type})."
                )
        if mainboard and mainboard.max_bus and ram.bus_speed:
            if ram.bus_speed > mainboard.max_bus:
                warnings.append(
                    f"RAM {ram.name} ({ram.bus_speed}MHz) có bus cao hơn mức tối đa của Mainboard "
                    f"({mainboard.max_bus}MHz) và sẽ tự hạ xung về {mainboard.max_bus}MHz."
                )

    # 3. Kiểm tra kích thước Form Factor Mainboard & Case
    if mainboard and case and mainboard.form_factor and case.supported_form_factors:
        supported = [f.strip().upper() for f in case.supported_form_factors.split(',') if f.strip()]
        if supported and mainboard.form_factor.strip().upper() not in supported:
            errors.append(
                f"Kích thước không khớp: Case {case.name} chỉ hỗ trợ ({case.supported_form_factors}), "
                f"không lắp vừa Mainboard {mainboard.name} chuẩn {mainboard.form_factor}."
            )

    # 4. Kiểm tra công suất nguồn PSU
    if psu and psu.psu_wattage:
        if psu.psu_wattage < estimated_wattage:
            errors.append(
                f"Thiếu công suất nguồn: Hệ thống tiêu thụ ước tính ~{estimated_wattage}W, "
                f"nguồn {psu.name} ({psu.psu_wattage}W) không đủ tải."
            )
        elif psu.psu_wattage < int(estimated_wattage * 1.2):
            warnings.append(
                f"Công suất nguồn sát ngưỡng tải (~{estimated_wattage}W / {psu.psu_wattage}W). "
                f"Khuyến nghị chọn nguồn từ {int(estimated_wattage * 1.25)}W trở lên để tối ưu độ bền."
            )

    return {
        'compatible': len(errors) == 0,
        'errors': errors,
        'warnings': warnings,
        'estimated_wattage': estimated_wattage,
        'recommended_psu_wattage': int(estimated_wattage * 1.25),
        'total_price': total_price,
    }


@api_view(['POST'])
def check_build_compatibility(request):
    raw_items = request.data.get('items') or []
    if not isinstance(raw_items, list):
        return Response({'detail': 'Danh sách linh kiện không hợp lệ.'}, status=status.HTTP_400_BAD_REQUEST)

    product_pairs = []
    for entry in raw_items:
        pid = entry.get('product_id') if isinstance(entry, dict) else entry
        qty = int(entry.get('quantity', 1)) if isinstance(entry, dict) else 1
        if not pid or qty <= 0:
            continue
        product = Product.objects.filter(product_id=pid).first()
        if product:
            product_pairs.append((product, qty))

    return Response(_analyze_compatibility(product_pairs))


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticatedUser])
def build_list_create(request):
    if request.method == 'GET':
        if request.user.role in ('Staff', 'Admin') and request.query_params.get('all') in ('1', 'true', 'True'):
            qs = BuildPC.objects.select_related('user').prefetch_related('items__product').all()
        else:
            qs = BuildPC.objects.select_related('user').prefetch_related('items__product').filter(user=request.user)
        return Response(BuildPCSerializer(qs, many=True).data)

    build_name = str(request.data.get('build_name') or 'Cấu hình PC của tôi').strip()
    raw_items = request.data.get('items')
    if not isinstance(raw_items, list) or not raw_items:
        return Response({'detail': 'Vui lòng chọn ít nhất 1 linh kiện để lưu cấu hình.'}, status=status.HTTP_400_BAD_REQUEST)

    product_pairs = []
    for entry in raw_items:
        if not isinstance(entry, dict):
            continue
        pid = entry.get('product_id')
        qty = int(entry.get('quantity') or 1)
        if not pid or qty <= 0:
            continue
        product = Product.objects.filter(product_id=pid, is_active=True).first()
        if not product:
            return Response({'detail': f'Linh kiện ID {pid} không tồn tại.'}, status=status.HTTP_400_BAD_REQUEST)
        product_pairs.append((product, qty))

    if not product_pairs:
        return Response({'detail': 'Không có linh kiện hợp lệ trong cấu hình.'}, status=status.HTTP_400_BAD_REQUEST)

    analysis = _analyze_compatibility(product_pairs)

    with transaction.atomic():
        build = BuildPC.objects.create(
            user=request.user,
            build_name=build_name,
            total_price=analysis['total_price'],
        )
        for product, qty in product_pairs:
            BuildPCItem.objects.create(build=build, product=product, quantity=qty)

    build = BuildPC.objects.select_related('user').prefetch_related('items__product').get(pk=build.pk)
    data = BuildPCSerializer(build).data
    data['compatibility'] = analysis
    return Response(data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticatedUser])
def build_detail(request, build_id):
    build = BuildPC.objects.select_related('user').prefetch_related('items__product').filter(build_id=build_id).first()
    if not build:
        return Response({'detail': 'Không tìm thấy cấu hình PC.'}, status=status.HTTP_404_NOT_FOUND)

    if request.user.role not in ('Staff', 'Admin') and build.user_id != request.user.user_id:
        return Response({'detail': 'Bạn không có quyền truy cập cấu hình này.'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'GET':
        return Response(BuildPCSerializer(build).data)

    if request.method == 'DELETE':
        build.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    if 'build_name' in request.data:
        build.build_name = str(request.data['build_name']).strip() or build.build_name

    if isinstance(request.data.get('items'), list):
        product_pairs = []
        for entry in request.data['items']:
            pid = entry.get('product_id')
            qty = int(entry.get('quantity') or 1)
            product = Product.objects.filter(product_id=pid, is_active=True).first()
            if product and qty > 0:
                product_pairs.append((product, qty))

        analysis = _analyze_compatibility(product_pairs)
        with transaction.atomic():
            build.items.all().delete()
            for product, qty in product_pairs:
                BuildPCItem.objects.create(build=build, product=product, quantity=qty)
            build.total_price = analysis['total_price']

    build.save()
    build.refresh_from_db()
    return Response(BuildPCSerializer(build).data)