from django.urls import path
from . import views

urlpatterns = [
    path('tickets/', views.ticket_list_create, name='ticket-list-create'),
    path('tickets/lookup/', views.ticket_public_lookup, name='ticket-public-lookup'),
    path('tickets/<str:ticket_code_or_id>/', views.ticket_detail, name='ticket-detail'),
    path('products/<int:product_id>/reviews/', views.product_review_list_create, name='product-review-list-create'),
    path('reviews/<int:review_id>/', views.review_delete, name='review-delete'),
]