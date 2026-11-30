from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Alcantarillado 17 de Julio"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("reportes.urls")),
]
