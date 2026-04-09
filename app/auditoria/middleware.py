from django.db import connection
from .threadlocal import set_current_user


class AuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user if request.user.is_authenticated else None
        set_current_user(user)
        if user and connection.vendor == "postgresql":
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SET app.usuario_id = %s", [user.id])
            except Exception:
                pass
        response = self.get_response(request)
        return response
