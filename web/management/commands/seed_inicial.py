"""
Comando para cargar datos iniciales de Espacio Nanai.
Uso: python manage.py seed_inicial
"""
from django.core.management.base import BaseCommand
from web.models import SiteConfig, Servicio, RedSocial, Recurso


class Command(BaseCommand):
    help = 'Carga datos iniciales para Espacio Nanai'

    def handle(self, *args, **options):
        # Configuracion del sitio
        config, _ = SiteConfig.objects.get_or_create(pk=1)
        config.nombre_sitio = 'Espacio Nanai Fonoaudiologia'
        config.tagline = 'Te acompanamos en tu camino terapeutico de una forma empatica y amorosa.'
        config.email_principal = 'espacionanaifono@gmail.com'
        config.direccion = 'Barrio de Flores, CABA, Argentina'
        config.solo_particular = True
        config.texto_solo_particular = 'Solo atencion particular. No atendemos obras sociales ni prepagas.'
        config.meta_descripcion = (
            'Espacio Nanai - Fonoaudiologia y Musicoterapia para ninos y adultos en Flores, CABA. '
            'Atencion empatica y amorosa. Solo atencion particular.'
        )
        config.save()
        self.stdout.write(self.style.SUCCESS('[OK] Configuracion del sitio creada'))

        # Servicios
        servicios = [
            {
                'titulo': 'Fonoaudiologia',
                'descripcion': (
                    'Evaluacion y tratamiento de alteraciones en el habla, lenguaje, voz y deglucion. '
                    'Trabajamos con ninos y adultos en un espacio calido y personalizado.'
                ),
                'icono': 'bi-chat-dots',
                'para_quienes': 'Ninos y Adultos',
                'orden': 1,
            },
            {
                'titulo': 'Musicoterapia',
                'descripcion': (
                    'Uso terapeutico de la musica y sus elementos para mejorar y mantener la salud fisica, '
                    'psicologica, social y comunicativa. Especialmente indicada para ninos.'
                ),
                'icono': 'bi-music-note-beamed',
                'para_quienes': 'Ninos',
                'orden': 2,
            },
        ]

        for s in servicios:
            obj, created = Servicio.objects.get_or_create(titulo=s['titulo'], defaults=s)
            status = 'creado' if created else 'ya existia'
            self.stdout.write(self.style.SUCCESS(f'[OK] Servicio "{s["titulo"]}" {status}'))

        # Redes sociales
        redes = [
            {'plataforma': 'instagram', 'url': 'https://instagram.com/espacionanai_fono', 'orden': 1},
        ]

        for r in redes:
            obj, created = RedSocial.objects.get_or_create(plataforma=r['plataforma'], defaults=r)
            status = 'creada' if created else 'ya existia'
            self.stdout.write(self.style.SUCCESS(f'[OK] Red social {r["plataforma"]} {status}'))

        # Recurso
        recurso, created = Recurso.objects.get_or_create(
            titulo='Guia Integral de Disfagia',
            defaults={
                'descripcion': 'Guia gratuita sobre disfagia (trastornos de la deglucion). Descargue el material.',
                'url_externa': 'https://drive.google.com',
                'icono': 'bi-file-earmark-pdf',
                'gratuito': True,
                'orden': 1,
            }
        )
        status = 'creado' if created else 'ya existia'
        self.stdout.write(self.style.SUCCESS(f'[OK] Recurso Guia de Disfagia {status}'))

        self.stdout.write(self.style.SUCCESS('\nDatos iniciales cargados correctamente!'))
        self.stdout.write('Ahora corra: python manage.py createsuperuser')
