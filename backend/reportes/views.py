from rest_framework import viewsets

from .models import Calle, Reporte
from .serializers import CalleSerializer, ReporteSerializer


class CalleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Calle.objects.all()
    serializer_class = CalleSerializer


class ReporteViewSet(viewsets.ModelViewSet):
    queryset = Reporte.objects.select_related("calle")
    serializer_class = ReporteSerializer
    # Los vecinos solo consultan y crean reportes; no editan ni borran
    http_method_names = ["get", "post", "head", "options"]
