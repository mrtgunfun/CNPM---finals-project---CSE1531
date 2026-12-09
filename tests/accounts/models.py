from django.db import models


class User(models.Model):
    ROLE_CHOICES = [
        ('Customer', 'Customer'),
        ('Staff', 'Staff'),
        ('Admin', 'Admin'),
    ]

    user_id = models.AutoField(primary_key=True)
    user_code = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=100)
    email = models.EmailField(max_length=100, unique=True)
    phone = models.CharField(max_length=20, unique=True, null=True, blank=True)
    address = models.CharField(max_length=255, null=True, blank=True)
    password_hash = models.CharField(max_length=255)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Customer')
    department = models.CharField(max_length=100, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'users'

    @property
    def is_authenticated(self):
        return True

    def __str__(self):
        return f"{self.user_code} - {self.full_name}"


class StaffPermission(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        primary_key=True,
        db_column='user_id',
        related_name='permissions',
    )
    can_process_orders = models.BooleanField(default=True)
    can_manage_stock = models.BooleanField(default=True)
    can_handle_support = models.BooleanField(default=True)
    can_edit_price = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = 'staff_permissions'