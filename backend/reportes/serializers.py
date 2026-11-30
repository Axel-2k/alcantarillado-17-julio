from rest_framework import serializers

from .models import Calle, Reporte


class CalleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calle
        fields = "__all__"


class ReporteSerializer(serializers.ModelSerializer):
    calle = CalleSerializer(read_only=True)
    calle_id = serializers.PrimaryKeyRelatedField(source="calle", queryset=Calle.objects.all(), write_only=True)
    tipo_texto = serializers.CharField(source="get_tipo_display", read_only=True)
    gravedad_texto = serializers.CharField(source="get_gravedad_display", read_only=True)
    estado_texto = serializers.CharField(source="get_estado_display", read_only=True)

    class Meta:
        model = Reporte
        fields = "__all__"
        # El estado lo cambia el presidente del barrio desde el admin, no el vecino
        read_only_fields = ["estado", "creado"]
