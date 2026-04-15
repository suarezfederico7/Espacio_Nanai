from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('web', '0005_estilositio_seccionhome_boton_texto_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='seccionhome',
            name='contenido_tipo',
            field=models.CharField(
                choices=[
                    ('texto',   'Texto plano'),
                    ('banner',  'Banner / Carrusel'),
                    ('galeria', 'Galería de fotos'),
                ],
                default='texto',
                help_text='Define cómo se muestra el contenido de esta sección',
                max_length=10,
                verbose_name='Tipo de contenido',
            ),
        ),
    ]
