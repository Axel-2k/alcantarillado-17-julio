from django.db import migrations


def ampliar(apps, schema_editor):
    calles = apps.get_model("reportes", "Calle").objects.using(schema_editor.connection.alias)
    if not calles.filter(nombre="Otro punto del cantón").exists():
        calles.filter(nombre="Otro punto del barrio").update(nombre="Otro punto del cantón")
    for nombre in ['San Miguel de los Bancos · Cabecera cantonal', 'Mindo', 'San Bernabé', 'San Pedro', 'El Salazar', 'La Mina', 'Playas del Río Blanco', 'Unión Provincial', 'Otro punto del cantón']:
        calles.get_or_create(nombre=nombre)


class Migration(migrations.Migration):
    dependencies = [("reportes", "0003_referencias_viales")]
    operations = [migrations.RunPython(ampliar, migrations.RunPython.noop)]
