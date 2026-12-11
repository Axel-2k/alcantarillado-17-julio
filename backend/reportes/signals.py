"""Aviso interno después de guardar un reporte nuevo."""
import logging

from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Reporte

logger = logging.getLogger("reportes.eventos")


@receiver(post_save, sender=Reporte, dispatch_uid="reportes.aviso_reporte_nuevo")
def avisar_reporte_nuevo(sender, instance, created, raw, using, **kwargs):
    if not created or raw:
        return

    reporte_id = instance.pk
    transaction.on_commit(
        lambda: logger.info("Nuevo reporte registrado (ID: %s).", reporte_id),
        using=using,
    )
