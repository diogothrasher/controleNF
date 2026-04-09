from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # NOTE: In production, consider restricting /admin/ to specific IPs (IP whitelist)
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("cadastros/", include("cadastros.urls")),
    path("documentos/", include("documentos.urls")),
    path("controle/", include("controle.urls")),
    path("auditoria/", include("auditoria.urls")),
    path("relatorios/", include("relatorios.urls")),
    path("accounts/", include("accounts.urls")),
]
