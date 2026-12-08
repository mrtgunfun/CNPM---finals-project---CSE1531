from rest_framework import serializers
from .models import SupportTicket, Review


class SupportTicketSerializer(serializers.ModelSerializer):
    user_code = serializers.CharField(source='user.user_code', read_only=True, default=None)
    staff_code = serializers.CharField(source='staff.user_code', read_only=True, default=None)
    staff_name = serializers.CharField(source='staff.full_name', read_only=True, default=None)
    serial_number = serializers.CharField(source='serial.serial_number', read_only=True, default=None)
    product_name = serializers.CharField(source='serial.product.name', read_only=True, default=None)

    class Meta:
        model = SupportTicket
        fields = [
            'ticket_id',
            'ticket_code',
            'ticket_type',
            'user',
            'user_code',
            'contact_name',
            'contact_phone',
            'contact_email',
            'serial',
            'serial_number',
            'product_name',
            'staff',
            'staff_code',
            'staff_name',
            'detail',
            'resolution_notes',
            'status',
            'created_at',
            'resolved_at',
        ]


class ReviewSerializer(serializers.ModelSerializer):
    user_code = serializers.CharField(source='user.user_code', read_only=True)
    user_name = serializers.CharField(source='user.full_name', read_only=True)

    class Meta:
        model = Review
        fields = [
            'review_id',
            'product',
            'user',
            'user_code',
            'user_name',
            'rating',
            'comment',
            'created_at',
        ]