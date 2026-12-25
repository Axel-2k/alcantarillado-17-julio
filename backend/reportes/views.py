from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.serializers import ValidationError
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import Calle, Reporte
from .permissions import PermisosReporte
from .serializers import CalleSerializer, ReporteEstadoSerializer, ReporteSerializer


class CalleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Calle.objects.all()
    serializer_class = CalleSerializer
    permission_classes = [AllowAny]


class LimiteReportes(AnonRateThrottle):
    """Freno para envíos automáticos. Holgado: un aula o un barrio puede compartir la misma conexión."""

    scope = "crear_reporte"
    rate = "40/hour"


class ReporteViewSet(viewsets.ModelViewSet):
    queryset = Reporte.objects.select_related("calle").defer("evidencia")
    serializer_class = ReporteSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [PermisosReporte]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_throttles(self):
        return [LimiteReportes()] if self.action == "create" else []

    def create(self, request, *args, **kwargs):
        # Casilla invisible: una persona no la ve, un programa la llena.
        if request.data.get("sitio_web"):
            raise ValidationError({"detalle": "Envío no válido."})
        return super().create(request, *args, **kwargs)

    def get_serializer_class(self):
        if self.action == "partial_update":
            return ReporteEstadoSerializer
        return super().get_serializer_class()

    def partial_update(self, request, *args, **kwargs):
        reporte = self.get_object()
        serializer = self.get_serializer(reporte, data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(ReporteSerializer(reporte, context=self.get_serializer_context()).data)
