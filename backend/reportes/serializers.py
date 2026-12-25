from rest_framework import serializers

from .models import Calle, Reporte


class CalleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calle
        fields = "__all__"


class ReporteSerializer(serializers.ModelSerializer):
    nombre = serializers.CharField(write_only=True, min_length=2, max_length=60)
    apellido = serializers.CharField(write_only=True, min_length=2, max_length=60)

    def _persona(self, valor):
        valor = " ".join(valor.split())
        if not all(c.isalpha() or c in " '’.-" for c in valor) or not any(c.isalpha() for c in valor):
            raise serializers.ValidationError("Escribe solo letras.")
        return valor

    validate_nombre = validate_apellido = _persona

    def to_representation(self, reporte):
        """El texto escrito por un vecino se publica cuando el personal lo revisa."""
        datos = super().to_representation(reporte)
        usuario = getattr(self.context.get("request"), "user", None)
        datos["en_revision"] = reporte.estado == Reporte.Estado.PENDIENTE
        if datos["en_revision"] and not (usuario and usuario.is_staff):
            datos["descripcion"] = ""
        return datos

    foto = serializers.FileField(source="evidencia", write_only=True, required=False)

    def validate_foto(self, archivo):
        from io import BytesIO
        from PIL import Image, ImageOps

        if archivo.size > 5 * 1024**2:
            raise serializers.ValidationError("Máximo 5 MB.")
        try:
            with Image.open(archivo, formats=["JPEG", "PNG", "WEBP"]) as imagen:
                if imagen.width * imagen.height > 20000000:
                    raise serializers.ValidationError("Máximo 20 megapíxeles.")
                imagen.thumbnail((1600, 1600))
                limpia = ImageOps.exif_transpose(imagen).convert("RGB")
                limpia.info.clear()
                salida = BytesIO()
                limpia.save(salida, "JPEG", quality=82)
                return salida.getvalue()
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
            raise serializers.ValidationError("Foto inválida. Usa JPG, PNG o WebP.")

    calle = CalleSerializer(read_only=True)
    calle_id = serializers.PrimaryKeyRelatedField(source="calle", queryset=Calle.objects.all(), write_only=True)
    tipo_texto = serializers.CharField(source="get_tipo_display", read_only=True)
    gravedad_texto = serializers.CharField(source="get_gravedad_display", read_only=True)
    estado_texto = serializers.CharField(source="get_estado_display", read_only=True)

    class Meta:
        model = Reporte
        exclude = ("evidencia",)
        # Crear un reporte nunca permite fijar el estado.
        read_only_fields = ["estado", "creado"]


class ReporteEstadoSerializer(serializers.ModelSerializer):
    estado = serializers.ChoiceField(choices=Reporte.Estado.choices)
    class Meta:
        model = Reporte
        fields = ("estado",)

    def to_internal_value(self, data):
        extras = set(data) - {"estado"} if hasattr(data, "keys") else set()
        if extras:
            raise serializers.ValidationError({"detalle": "Solo se puede modificar estado."})
        return super().to_internal_value(data)
