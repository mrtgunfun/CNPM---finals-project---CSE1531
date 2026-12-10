from pathlib import Path

from django.conf import settings
from django.http import Http404
from django.urls import include, path, re_path
from django.views.static import serve as static_serve


def serve_frontend(request, path=""):
    root = Path(settings.FRONTEND_DIR)
    if not root.exists():
        raise Http404("Không tìm thấy thư mục frontend")
    return static_serve(request, path or "index.html", document_root=str(root))


urlpatterns = [path("api/", include("shop.urls"))]

if settings.SERVE_FRONTEND:
    urlpatterns.append(re_path(r"^(?P<path>.*)$", serve_frontend))
