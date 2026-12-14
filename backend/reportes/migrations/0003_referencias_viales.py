from django.db import migrations


def actualizar(apps, schema_editor):
    calles = apps.get_model("reportes", "Calle").objects.using(schema_editor.connection.alias)
    for original, nombre in [('Bajada de Boncha Café · Sector Virgen del Cisne', 'Bajada del sector Virgen del Cisne'), ('Av. 17 de Julio y Virgen del Cisne · Boncha Café', 'Av. 17 de Julio y Virgen del Cisne')]:
        if not calles.filter(nombre=nombre).exists():
            calles.filter(nombre=original).update(nombre=nombre)


class Migration(migrations.Migration):
    dependencies = [("reportes", "0002_reporte_evidencia")]
    operations = [migrations.RunPython(actualizar, migrations.RunPython.noop)]
