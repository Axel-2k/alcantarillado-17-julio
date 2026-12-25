from django.contrib import admin
from django.http import HttpResponse
from django.utils.html import format_html, format_html_join

admin.site.site_header = "San Miguel de los Bancos · Gestión ciudadana"
admin.site.index_title = "Revisión privada"


from .models import Calle, Reporte


@admin.register(Reporte)
class ReporteAdmin(admin.ModelAdmin):
    search_fields = ["nombre", "apellido", "calle__nombre", "descripcion"]
    date_hierarchy = "creado"
    list_select_related = ["calle"]
    list_per_page = 30
    actions = ["exportar", "imprimir", "aprobar_foto", "rechazar_foto"]

    @admin.action(description="Exportar selección a Excel", permissions=["view"])
    def exportar(self, request, queryset):
        from openpyxl import Workbook
        from openpyxl.cell import WriteOnlyCell
        book = Workbook(write_only=True)
        sheet = book.create_sheet("Reportes")
        for row in self.filas(queryset):
            cells = []
            for value in row:
                cell = WriteOnlyCell(sheet, value=str(value))
                cell.data_type = "s"
                cells.append(cell)
            sheet.append(cells)
        response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        response["Content-Disposition"] = 'attachment; filename="reportes-smb.xlsx"'
        response["Cache-Control"] = "private, no-store"
        book.save(response)
        return response

    def filas(self, queryset):
        yield ("Código", "Registro UTC", "Vecino", "Sector", "Incidente", "Gravedad", "Estado")
        for r in queryset.select_related("calle").iterator():
            yield (r.pk, r.creado.isoformat(), f"{r.nombre} {r.apellido}".strip(), r.calle.nombre, r.get_tipo_display(),
                   r.get_gravedad_display(), r.get_estado_display())

    @admin.action(description="Informe para imprimir o guardar en PDF", permissions=["view"])
    def imprimir(self, request, queryset):
        rows = format_html_join("", "<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>", self.filas(queryset))
        response = HttpResponse(format_html(
            '<html lang="es"><title>Informe SMB</title><style>body{{font:14px sans-serif;color:#102d23}}td{{padding:8px;border-bottom:1px solid #ccc}}tr:first-child{{font-weight:bold}}</style><h1>SMB · Informe privado</h1><p>Use Imprimir para guardar en PDF.</p><table>{}</table></html>', rows))
        response["Cache-Control"] = "private, no-store"
        return response

    def revisar(self, request, queryset, decision):
        count = 0
        for obj in queryset.filter(evidencia__isnull=False):
            if self.has_change_permission(request, obj):
                self.log_change(request, obj, decision + " · Uso interno. Sin publicación.")
                count += 1
        self.message_user(request, f"{count} decisiones registradas en el historial privado.")

    @admin.action(description="Registrar aprobación interna de fotos", permissions=["change"])
    def aprobar_foto(self, request, queryset):
        self.revisar(request, queryset, "Foto aprobada")

    @admin.action(description="Registrar rechazo interno de fotos", permissions=["change"])
    def rechazar_foto(self, request, queryset):
        self.revisar(request, queryset, "Foto rechazada")

    readonly_fields = ["foto"]

    @admin.display(description="Vecino", ordering="apellido")
    def vecino(self, obj):
        return f"{obj.nombre} {obj.apellido}".strip() or "Sin nombre"

    def foto(self, obj):
        from base64 import b64encode
        from django.utils.html import format_html
        if not obj or not obj.evidencia:
            return "Sin foto"
        return format_html('<img src="data:image/jpeg;base64,{}" style="max-width:100%;display:block;width:560px" alt="Evidencia vecinal">', b64encode(obj.evidencia).decode())

    def get_queryset(self, request):
        return super().get_queryset(request).defer("evidencia")

    list_display = ["tipo", "vecino", "calle", "gravedad", "estado", "creado"]
    list_filter = ["estado", "tipo", "gravedad", "calle"]
    list_editable = ["estado"]


admin.site.register(Calle)
