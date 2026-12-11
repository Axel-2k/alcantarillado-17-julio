from rest_framework.permissions import SAFE_METHODS, BasePermission


class PermisosReporte(BasePermission):
    """Lectura pública, creación autenticada y moderación administrativa."""

    message = "Tu rol no tiene permiso para moderar reportes."

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        usuario = request.user
        if not usuario or not usuario.is_authenticated:
            return False
        if view.action == "create":
            return True
        permiso = {
            "partial_update": "reportes.change_reporte",
            "destroy": "reportes.delete_reporte",
        }.get(view.action)
        return bool(permiso and usuario.is_staff and usuario.has_perm(permiso))
