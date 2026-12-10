from django.conf import settings
from django.http import HttpResponse


class CorsMiddleware:
    """CORS đơn giản. API dùng Bearer token (không dùng cookie) nên không cần Allow-Credentials."""

    def __init__(self, get_response):
        self.get_response = get_response

    def _allowed(self, origin):
        allowed = settings.CORS_ALLOWED_ORIGINS
        return "*" in allowed or origin in allowed

    def __call__(self, request):
        if request.method == "OPTIONS" and request.path.startswith("/api/"):
            response = HttpResponse(status=204)
        else:
            response = self.get_response(request)
        origin = request.headers.get("Origin")
        if origin and self._allowed(origin):
            response["Access-Control-Allow-Origin"] = "*" if "*" in settings.CORS_ALLOWED_ORIGINS else origin
            response["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
            response["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
            response["Access-Control-Max-Age"] = "86400"
            response["Vary"] = "Origin"
        return response
