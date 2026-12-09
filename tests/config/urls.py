from django.contrib import admin
from django.urls import path, include
from django.db import connection
from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(['GET'])
def health_check(request):
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT DATABASE(), COUNT(*) FROM information_schema.tables WHERE table_schema = 'nht_pc'"
        )
        db_name, table_count = cursor.fetchone()
    return Response({
        "status": "ok",
        "database": db_name,
        "tables": table_count,
    })


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/health/', health_check),
    path('api/auth/', include('accounts.urls')),
    path('api/', include('catalog.urls')),
    path('api/', include('orders.urls')),
    path('api/', include('builder.urls')),
    path('api/', include('support.urls')),
]