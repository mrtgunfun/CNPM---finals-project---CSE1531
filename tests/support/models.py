from django.db import models
from accounts.models import User
from catalog.models import Product, SerialItem


class SupportTicket(models.Model):
    TYPE_CHOICES = [
        ('Warranty', 'Warranty'),
        ('Consulting', 'Consulting'),
        ('Return', 'Return'),
        ('Order_Lookup', 'Order_Lookup'),
        ('Other', 'Other'),
    ]
    STATUS_CHOICES = [
        ('Received', 'Received'),
        ('Processing', 'Processing'),
        ('Resolved', 'Resolved'),
    ]

    ticket_id = models.AutoField(primary_key=True)
    ticket_code = models.CharField(max_length=20, unique=True)
    ticket_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='user_id',
        related_name='tickets',
    )
    contact_name = models.CharField(max_length=100)
    contact_phone = models.CharField(max_length=20)
    contact_email = models.CharField(max_length=100, null=True, blank=True)
    serial = models.ForeignKey(
        SerialItem,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='serial_id',
        related_name='tickets',
    )
    staff = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='staff_id',
        related_name='assigned_tickets',
    )
    detail = models.TextField()
    resolution_notes = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Received')
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'support_tickets'
        ordering = ['-created_at']


class Review(models.Model):
    review_id = models.AutoField(primary_key=True)
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        db_column='product_id',
        related_name='reviews',
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='reviews',
    )
    rating = models.SmallIntegerField()
    comment = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'reviews'
        ordering = ['-created_at']