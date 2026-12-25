from django.db import models


class Calle(models.Model):
    """Calle o sector del cantón San Miguel de los Bancos."""

    nombre = models.CharField(max_length=100, unique=True)
    referencia = models.CharField(max_length=150, blank=True, help_text="Ej.: junto a la tienda, esquina de la escuela")

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Reporte(models.Model):
    """Reporte de un vecino sobre un problema del alcantarillado."""

    class Tipo(models.TextChoices):
        INUNDACION = "inundacion", "Calle inundada"
        TAPADA = "tapada", "Alcantarilla tapada"
        ROTA = "rota", "Tapa rota o hundida"
        OLOR = "olor", "Malos olores"

    class Gravedad(models.IntegerChoices):
        LEVE = 1, "Leve"
        MEDIA = 2, "Media"
        GRAVE = 3, "Grave"

    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente"
        REVISADO = "revisado", "Revisado"
        ATENDIDO = "atendido", "Atendido"

    # Quién avisa: solo lo ve el personal en el panel, nunca la lista pública.
    nombre = models.CharField(max_length=60, blank=True, default="", db_default="")
    apellido = models.CharField(max_length=60, blank=True, default="", db_default="")
    calle = models.ForeignKey(Calle, on_delete=models.PROTECT, related_name="reportes")
    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    gravedad = models.PositiveSmallIntegerField(choices=Gravedad.choices, default=Gravedad.MEDIA)
    descripcion = models.TextField(max_length=500)
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.PENDIENTE)
    creado = models.DateTimeField(auto_now_add=True)
    evidencia = models.BinaryField(null=True, editable=False)

    class Meta:
        ordering = ["-creado"]

    def __str__(self):
        return f"{self.get_tipo_display()} en {self.calle}"
