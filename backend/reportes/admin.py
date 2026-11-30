from django.contrib import admin

from .models import Calle, Reporte


@admin.register(Reporte)
class ReporteAdmin(admin.ModelAdmin):
    list_display = ["tipo", "calle", "gravedad", "estado", "creado"]
    list_filter = ["estado", "tipo", "gravedad", "calle"]
    list_editable = ["estado"]


admin.site.register(Calle)
