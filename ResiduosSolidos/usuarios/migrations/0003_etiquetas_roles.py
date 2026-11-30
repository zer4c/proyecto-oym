from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('usuarios', '0002_usuarioplanta_rol')]

    operations = [
        migrations.AlterField(
            model_name='usuarioplanta',
            name='rol',
            field=models.CharField(
                choices=[('ADMIN', 'Administrador'), ('OPERADOR', 'Usuario')],
                default='OPERADOR',
                max_length=15,
            ),
        ),
    ]
