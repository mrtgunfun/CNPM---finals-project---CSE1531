from django.urls import path
from . import views

urlpatterns = [
    path('categories/', views.category_list_create, name='category-list-create'),
    path('products/', views.product_list_create, name='product-list-create'),
    path('products/<str:slug_or_id>/', views.product_detail, name='product-detail'),
    path('serials/', views.serial_list_create, name='serial-list-create'),
    path('serials/<int:serial_id>/', views.serial_detail, name='serial-detail'),
    path('serials/lookup/<str:serial_number>/', views.serial_warranty_lookup, name='serial-warranty-lookup'),
]