import re
from rest_framework import serializers
from .models import User, StaffPermission


class StaffPermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StaffPermission
        fields = [
            'can_process_orders',
            'can_manage_stock',
            'can_handle_support',
            'can_edit_price',
        ]


class UserSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'user_id',
            'user_code',
            'full_name',
            'email',
            'phone',
            'address',
            'role',
            'department',
            'is_active',
            'created_at',
            'permissions',
        ]

    def get_permissions(self, obj):
        if obj.role != 'Staff':
            return None
        perms = StaffPermission.objects.filter(user=obj).first()
        if not perms:
            return {
                'can_process_orders': True,
                'can_manage_stock': True,
                'can_handle_support': True,
                'can_edit_price': True,
            }
        return StaffPermissionSerializer(perms).data


class CustomerRegisterSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=100)
    phone = serializers.CharField(max_length=20)
    email = serializers.EmailField(max_length=100)
    password = serializers.CharField(min_length=6, write_only=True)
    address = serializers.CharField(max_length=255, required=False, allow_blank=True, default='Hà Nội')

    def validate_full_name(self, value):
        name = value.strip()
        if len(name) < 2:
            raise serializers.ValidationError('Họ và tên phải có ít nhất 2 ký tự.')
        return name

    def validate_phone(self, value):
        cleaned = re.sub(r'[\s.-]', '', value.strip())
        if cleaned.startswith('+84'):
            cleaned = '0' + cleaned[3:]
        if not re.match(r'^0\d{9,10}$', cleaned):
            raise serializers.ValidationError('Số điện thoại không đúng định dạng (10–11 số, bắt đầu bằng 0).')
        if User.objects.filter(phone=cleaned).exists():
            raise serializers.ValidationError('Số điện thoại này đã được sử dụng.')
        return cleaned

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError('Email này đã được đăng ký tài khoản.')
        return email