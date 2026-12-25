from rest_framework.permissions import SAFE_METHODS, BasePermission


class PermisosReporte(BasePermission):
    """Lectura y creación públicas; moderación administrativa."""

    message = "Tu rol no tiene permiso para moderar reportes."

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS or view.action == "create":
            return True
        usuario = request.user
        if not usuario or not usuario.is_authenticated:
            return False
        permiso = {
            "partial_update": "reportes.change_reporte",
            "destroy": "reportes.delete_reporte",
        }.get(view.action)
        return bool(permiso and usuario.is_staff and usuario.has_perm(permiso))
