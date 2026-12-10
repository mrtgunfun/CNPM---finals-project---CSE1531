from django.db import models
from accounts.models import User
from catalog.models import Product


class BuildPC(models.Model):
    build_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='user_id',
        related_name='builds',
    )
    build_name = models.CharField(max_length=150, default='Cấu hình PC mới')
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'build_pcs'
        ordering = ['-created_at']


class BuildPCItem(models.Model):
    id = models.AutoField(primary_key=True)
    build = models.ForeignKey(
        BuildPC,
        on_delete=models.CASCADE,
        db_column='build_id',
        related_name='items',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        db_column='product_id',
    )
    quantity = models.IntegerField(default=1)

    class Meta:
        managed = False
        db_table = 'build_pc_items'