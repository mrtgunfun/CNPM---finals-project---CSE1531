from django.urls import path
from . import views

urlpatterns = [
    path('builds/', views.build_list_create, name='build-list-create'),
    path('builds/check-compatibility/', views.check_build_compatibility, name='build-check-compatibility'),
    path('builds/<int:build_id>/', views.build_detail, name='build-detail'),
]