from django.urls import path

from . import views_auth as a
from . import views_catalog as c
from . import views_manage as m
from . import views_shop as s

urlpatterns = [
    # Xác thực
    path("auth/register", a.register),
    path("auth/login", a.login),
    path("auth/logout", a.logout),
    path("auth/me", a.me),
    path("auth/change-password", a.change_password),

    # Danh mục & sản phẩm (công khai)
    path("categories", c.categories),
    path("products", c.products),
    path("products/<str:slug>", c.product),
    path("products/<str:slug>/related", c.related),
    path("products/<str:slug>/reviews", c.reviews),

    # Giỏ hàng, voucher, đặt hàng
    path("cart/quote", s.quote),
    path("vouchers/validate", s.voucher_validate),
    path("cart", s.cart),
    path("cart/items", s.cart_add),
    path("cart/items/<int:item_id>", s.cart_item),
    path("orders", s.orders),
    path("me/orders", s.my_orders),
    path("me/orders/<str:code>", s.my_order_detail),
    path("me/orders/<str:code>/cancel", s.my_order_cancel),
    path("me/warranty", s.my_warranty),
    path("warranty/lookup", s.warranty_lookup),

    # Build PC
    path("build-pc/components", s.build_components),
    path("build-pc/check", s.build_check),
    path("build-pc", s.builds),
    path("build-pc/<int:build_id>", s.build_detail),

    # Liên hệ / hỗ trợ
    path("support-tickets", s.support_ticket),

    # Nhân viên + Admin
    path("manage/overview", m.staff_overview),
    path("manage/orders", m.manage_orders),
    path("manage/orders/<str:code>", m.manage_order_detail),
    path("manage/orders/<str:code>/status", m.manage_order_status),
    path("manage/inventory", m.manage_inventory),
    path("manage/products/<str:slug>/stock", m.manage_stock),
    path("manage/products/<str:slug>/price", m.manage_price),
    path("manage/products/<str:slug>/serials", m.product_serials),
    path("manage/serials/<str:serial>", m.serial_delete),
    path("manage/tickets", m.manage_tickets),
    path("manage/tickets/<str:code>", m.manage_ticket_update),

    # Chỉ Admin
    path("admin/dashboard", m.admin_dashboard),
    path("admin/reports", m.admin_reports),
    path("admin/products", m.admin_products),
    path("admin/products/<str:slug>", m.admin_product),
    path("admin/categories", m.admin_categories),
    path("admin/categories/<str:code>", m.admin_category),
    path("admin/customers", m.admin_customers),
    path("admin/customers/<str:user_code>/active", m.admin_user_active),
    path("admin/staff", m.admin_staff),
    path("admin/staff/permissions", m.admin_staff_permissions),
    path("admin/staff/<str:user_code>", m.admin_staff_item),
    path("admin/vouchers", m.admin_vouchers),
    path("admin/vouchers/<int:voucher_id>", m.admin_voucher),
]
