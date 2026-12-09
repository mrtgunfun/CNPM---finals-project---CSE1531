from django.urls import path
from . import views

urlpatterns = [
    path('customer/register/', views.customer_register, name='customer-register'),
    path('customer/login/', views.customer_login, name='customer-login'),
    path('staff/login/', views.staff_login, name='staff-login'),
    path('admin/login/', views.admin_login, name='admin-login'),
    path('me/', views.current_user_profile, name='current-user-profile'),
    path('users/', views.admin_users_list_create, name='admin-users-list-create'),
    path('users/<int:user_id>/', views.admin_user_detail, name='admin-user-detail'),
]