from django.contrib import admin

from .models import Calle, Reporte


@admin.register(Reporte)
class ReporteAdmin(admin.ModelAdmin):
    readonly_fields = ["foto"]

    def foto(self, obj):
        from base64 import b64encode
        from django.utils.html import format_html
        if not obj or not obj.evidencia:
            return "Sin foto"
        return format_html('<img src="data:image/jpeg;base64,{}" style="max-width:100%;display:block;width:560px" alt="Evidencia vecinal">', b64encode(obj.evidencia).decode())

    def get_queryset(self, request):
        return super().get_queryset(request).defer("evidencia")

    list_display = ["tipo", "calle", "gravedad", "estado", "creado"]
    list_filter = ["estado", "tipo", "gravedad", "calle"]
    list_editable = ["estado"]


admin.site.register(Calle)
