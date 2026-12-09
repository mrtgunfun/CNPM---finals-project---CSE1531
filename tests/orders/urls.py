from django.urls import path
from . import views

urlpatterns = [
    path('vouchers/', views.voucher_list_create, name='voucher-list-create'),
    path('vouchers/<int:voucher_id>/', views.voucher_detail, name='voucher-detail'),
    path('vouchers/apply/', views.voucher_apply, name='voucher-apply'),

    path('cart/', views.cart_detail, name='cart-detail'),
    path('cart/items/', views.cart_add_item, name='cart-add-item'),
    path('cart/items/<int:cart_item_id>/', views.cart_item_detail, name='cart-item-detail'),
    path('cart/sync/', views.cart_sync, name='cart-sync'),
    path('cart/clear/', views.cart_clear, name='cart-clear'),

    path('orders/', views.order_list_create, name='order-list-create'),
    path('orders/lookup/', views.order_public_lookup, name='order-public-lookup'),
    path('orders/stats/', views.order_dashboard_stats, name='order-dashboard-stats'),
    path('orders/<str:order_code_or_id>/', views.order_detail, name='order-detail'),
]