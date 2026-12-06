from django.db import models
from django.core.validators import FileExtensionValidator

# Tipos de archivo permitidos al subir (evita HTML, SVG, scripts, etc.)
EXTENSIONES_VIDEO = ['mp4', 'webm', 'ogg']
EXTENSIONES_RECURSO = ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'odt', 'txt', 'jpg', 'jpeg', 'png', 'zip']


def _read_img_dims(field):
    """Lee (ancho, alto) de un ImageField usando Pillow. Devuelve (None, None) si falla."""
    if not field:
        return None, None
    try:
        from PIL import Image as PILImage
        with PILImage.open(field.path) as img:
            return img.size   # (width, height)
    except Exception:
        return None, None


class SiteConfig(models.Model):
    nombre_sitio = models.CharField(max_length=100, default='Espacio Nanai Fonoaudiología')
    tagline = models.CharField(max_length=255, default='Te acompañamos en tu camino terapéutico de una forma empática y amorosa.')
    logo = models.ImageField(upload_to='site/', blank=True, null=True)
    favicon = models.ImageField(upload_to='site/', blank=True, null=True)
    email_principal = models.EmailField(default='espacionanaifono@gmail.com')
    telefono = models.CharField(max_length=30, blank=True)
    direccion = models.CharField(max_length=255, default='Barrio de Flores, CABA, Argentina')
    google_maps_url = models.URLField(blank=True)
    solo_particular = models.BooleanField(default=True, verbose_name='Solo atención particular')
    texto_solo_particular = models.CharField(
        max_length=255,
        default='Solo atención particular. No atendemos obras sociales.',
        blank=True
    )
    meta_descripcion = models.TextField(
        blank=True,
        default='Espacio Nanai Fonoaudiología. Atención en Fonoaudiología y Musicoterapia para niños y adultos en Flores, CABA.'
    )

    class Meta:
        verbose_name = 'Configuración del sitio'
        verbose_name_plural = 'Configuración del sitio'

    def __str__(self):
        return self.nombre_sitio

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_config(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class Banner(models.Model):
    titulo = models.CharField(max_length=200)
    subtitulo = models.CharField(max_length=500, blank=True)
    imagen = models.ImageField(upload_to='banners/')
    imagen_ancho = models.PositiveIntegerField(null=True, blank=True, editable=False)
    imagen_alto  = models.PositiveIntegerField(null=True, blank=True, editable=False)
    imagen_movil = models.ImageField(upload_to='banners/', blank=True, null=True, verbose_name='Imagen para móvil (opcional)')
    imagen_movil_ancho = models.PositiveIntegerField(null=True, blank=True, editable=False)
    imagen_movil_alto  = models.PositiveIntegerField(null=True, blank=True, editable=False)
    texto_boton = models.CharField(max_length=60, blank=True)
    url_boton = models.CharField(max_length=255, blank=True)
    orden = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Banner'
        verbose_name_plural = 'Banners'
        ordering = ['orden', '-creado']

    def __str__(self):
        return self.titulo

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        updates = {}
        if self.imagen:
            w, h = _read_img_dims(self.imagen)
            updates['imagen_ancho'] = w
            updates['imagen_alto']  = h
        if self.imagen_movil:
            w, h = _read_img_dims(self.imagen_movil)
            updates['imagen_movil_ancho'] = w
            updates['imagen_movil_alto']  = h
        if updates:
            Banner.objects.filter(pk=self.pk).update(**updates)
            for k, v in updates.items():
                setattr(self, k, v)


class Servicio(models.Model):
    ICONO_CHOICES = [
        ('bi-heart-pulse', 'Salud'),
        ('bi-music-note-beamed', 'Música'),
        ('bi-chat-dots', 'Comunicación'),
        ('bi-person-heart', 'Persona'),
        ('bi-ear', 'Audición'),
        ('bi-clipboard2-pulse', 'Clínica'),
        ('bi-book', 'Aprendizaje'),
        ('bi-star', 'Estrella'),
    ]
    titulo = models.CharField(max_length=150)
    descripcion = models.TextField()
    icono = models.CharField(max_length=50, choices=ICONO_CHOICES, default='bi-heart-pulse')
    imagen = models.ImageField(upload_to='servicios/', blank=True, null=True)
    imagen_ancho = models.PositiveIntegerField(null=True, blank=True, editable=False)
    imagen_alto  = models.PositiveIntegerField(null=True, blank=True, editable=False)
    para_quienes = models.CharField(max_length=100, blank=True, verbose_name='¿Para quiénes?', help_text='Ej: Niños y Adultos')
    url_turno = models.URLField(blank=True, verbose_name='Link para sacar turno')
    email_turno = models.EmailField(blank=True, verbose_name='Email para sacar turno')
    orden = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Servicio'
        verbose_name_plural = 'Servicios'
        ordering = ['orden']

    def __str__(self):
        return self.titulo

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.imagen:
            w, h = _read_img_dims(self.imagen)
            Servicio.objects.filter(pk=self.pk).update(imagen_ancho=w, imagen_alto=h)
            self.imagen_ancho, self.imagen_alto = w, h


class Profesional(models.Model):
    nombre = models.CharField(max_length=150)
    titulo_profesional = models.CharField(max_length=200, verbose_name='Título / Profesión')
    foto = models.ImageField(upload_to='team/', blank=True, null=True)
    foto_ancho = models.PositiveIntegerField(null=True, blank=True, editable=False)
    foto_alto  = models.PositiveIntegerField(null=True, blank=True, editable=False)
    biografia = models.TextField(blank=True, verbose_name='Biografía')
    email = models.EmailField(blank=True)
    instagram = models.URLField(blank=True)
    orden = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Profesional'
        verbose_name_plural = 'Equipo profesional'
        ordering = ['orden']

    def __str__(self):
        return f'{self.nombre} — {self.titulo_profesional}'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.foto:
            w, h = _read_img_dims(self.foto)
            Profesional.objects.filter(pk=self.pk).update(foto_ancho=w, foto_alto=h)
            self.foto_ancho, self.foto_alto = w, h


class Foto(models.Model):
    CATEGORIA_CHOICES = [
        ('espacio', 'El espacio'),
        ('actividades', 'Actividades'),
        ('equipo', 'Equipo'),
        ('general', 'General'),
    ]
    titulo = models.CharField(max_length=150, blank=True)
    imagen = models.ImageField(upload_to='photos/')
    imagen_ancho = models.PositiveIntegerField(null=True, blank=True, editable=False)
    imagen_alto  = models.PositiveIntegerField(null=True, blank=True, editable=False)
    descripcion = models.TextField(blank=True)
    categoria = models.CharField(max_length=30, choices=CATEGORIA_CHOICES, default='general')
    orden = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Foto'
        verbose_name_plural = 'Galería de fotos'
        ordering = ['orden', '-creado']

    def __str__(self):
        return self.titulo or f'Foto #{self.pk}'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.imagen:
            w, h = _read_img_dims(self.imagen)
            Foto.objects.filter(pk=self.pk).update(imagen_ancho=w, imagen_alto=h)
            self.imagen_ancho, self.imagen_alto = w, h


class Video(models.Model):
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    youtube_id = models.CharField(
        max_length=50, blank=True,
        verbose_name='ID de YouTube',
        help_text='El código al final de la URL de YouTube. Ej: dQw4w9WgXcQ'
    )
    archivo_video = models.FileField(
        upload_to='videos/', blank=True, null=True, verbose_name='Archivo de video (alternativo)',
        validators=[FileExtensionValidator(EXTENSIONES_VIDEO)],
        help_text='Formatos: ' + ', '.join(EXTENSIONES_VIDEO),
    )
    miniatura = models.ImageField(upload_to='videos/', blank=True, null=True, verbose_name='Miniatura personalizada')
    miniatura_ancho = models.PositiveIntegerField(null=True, blank=True, editable=False)
    miniatura_alto  = models.PositiveIntegerField(null=True, blank=True, editable=False)
    orden = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Video'
        verbose_name_plural = 'Videos'
        ordering = ['orden', '-creado']

    def __str__(self):
        return self.titulo

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.miniatura:
            w, h = _read_img_dims(self.miniatura)
            Video.objects.filter(pk=self.pk).update(miniatura_ancho=w, miniatura_alto=h)
            self.miniatura_ancho, self.miniatura_alto = w, h

    @property
    def thumbnail_url(self):
        if self.miniatura:
            return self.miniatura.url
        if self.youtube_id:
            return f'https://img.youtube.com/vi/{self.youtube_id}/hqdefault.jpg'
        return None

    @property
    def embed_url(self):
        if self.youtube_id:
            return f'https://www.youtube.com/embed/{self.youtube_id}'
        return None


class Recurso(models.Model):
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    archivo = models.FileField(
        upload_to='resources/', blank=True, null=True,
        validators=[FileExtensionValidator(EXTENSIONES_RECURSO)],
        help_text='Formatos: ' + ', '.join(EXTENSIONES_RECURSO),
    )
    url_externa = models.URLField(blank=True, verbose_name='URL externa (Google Drive, etc.)')
    icono = models.CharField(max_length=50, default='bi-file-earmark-pdf', verbose_name='Ícono Bootstrap')
    gratuito = models.BooleanField(default=True, verbose_name='Gratuito')
    orden = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Recurso'
        verbose_name_plural = 'Recursos descargables'
        ordering = ['orden', '-creado']

    def __str__(self):
        return self.titulo

    @property
    def download_url(self):
        if self.archivo:
            return self.archivo.url
        return self.url_externa


class RedSocial(models.Model):
    PLATAFORMA_CHOICES = [
        ('instagram', 'Instagram'),
        ('facebook', 'Facebook'),
        ('tiktok', 'TikTok'),
        ('youtube', 'YouTube'),
        ('whatsapp', 'WhatsApp'),
        ('twitter', 'Twitter/X'),
        ('linkedin', 'LinkedIn'),
        ('otra', 'Otra'),
    ]
    ICONO_MAP = {
        'instagram': 'bi-instagram',
        'facebook': 'bi-facebook',
        'tiktok': 'bi-tiktok',
        'youtube': 'bi-youtube',
        'whatsapp': 'bi-whatsapp',
        'twitter': 'bi-twitter-x',
        'linkedin': 'bi-linkedin',
        'otra': 'bi-link-45deg',
    }
    plataforma = models.CharField(max_length=20, choices=PLATAFORMA_CHOICES)
    url = models.URLField()
    orden = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Red social'
        verbose_name_plural = 'Redes sociales'
        ordering = ['orden']

    def __str__(self):
        return self.get_plataforma_display()

    @property
    def icono(self):
        return self.ICONO_MAP.get(self.plataforma, 'bi-link-45deg')


class EmailConfig(models.Model):
    """Configuración SMTP para envío de correos. Singleton pk=1."""
    email_host = models.CharField(
        max_length=200, default='smtp.gmail.com',
        verbose_name='Servidor SMTP',
        help_text='Ej: smtp.gmail.com  /  smtp-mail.outlook.com'
    )
    email_port = models.PositiveIntegerField(
        default=587,
        verbose_name='Puerto',
        help_text='587 para TLS · 465 para SSL · 25 sin cifrado'
    )
    email_host_user = models.EmailField(
        blank=True, verbose_name='Dirección de correo remitente',
        help_text='El email desde el que se envían los mensajes'
    )
    email_host_password = models.CharField(
        max_length=300, blank=True,
        verbose_name='Contraseña / Clave de aplicación',
        help_text='Para Gmail usá una "Contraseña de aplicación" (no tu clave personal)'
    )
    use_tls = models.BooleanField(
        default=True, verbose_name='Usar TLS',
        help_text='Activar para puerto 587 (recomendado)'
    )
    use_ssl = models.BooleanField(
        default=False, verbose_name='Usar SSL',
        help_text='Activar para puerto 465. No usar junto con TLS'
    )
    nombre_remitente = models.CharField(
        max_length=100, default='Espacio Nanai', blank=True,
        verbose_name='Nombre del remitente',
        help_text='Aparece como nombre en los correos enviados'
    )
    activo = models.BooleanField(
        default=False,
        verbose_name='Envío de correos activo',
        help_text='Desactivar para suspender todos los envíos sin borrar la configuración'
    )

    class Meta:
        verbose_name = 'Configuración de correo'
        verbose_name_plural = 'Configuración de correo'

    def __str__(self):
        return f'Correo: {self.email_host_user or "(sin configurar)"}'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_config(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def esta_configurado(self):
        return bool(self.activo and self.email_host and self.email_host_user and self.email_host_password)

    def get_connection(self):
        from django.core.mail import get_connection
        return get_connection(
            backend='django.core.mail.backends.smtp.EmailBackend',
            host=self.email_host,
            port=self.email_port,
            username=self.email_host_user,
            password=self.email_host_password,
            use_tls=self.use_tls,
            use_ssl=self.use_ssl,
            fail_silently=False,
        )

    @property
    def from_address(self):
        if self.nombre_remitente:
            return f'{self.nombre_remitente} <{self.email_host_user}>'
        return self.email_host_user


class MensajeContacto(models.Model):
    nombre = models.CharField(max_length=150)
    email = models.EmailField()
    telefono = models.CharField(max_length=30, blank=True)
    asunto = models.CharField(max_length=200, blank=True)
    mensaje = models.TextField()
    leido = models.BooleanField(default=False)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Mensaje de contacto'
        verbose_name_plural = 'Mensajes de contacto'
        ordering = ['-creado']

    def __str__(self):
        return f'{self.nombre} — {self.creado.strftime("%d/%m/%Y %H:%M")}'


class EstiloSitio(models.Model):
    """Configuración visual: tipografía, header y footer. Singleton pk=1."""

    FONT_TITULO_CHOICES = [
        ('playfair',     'Playfair Display — Elegante (predeterminada)'),
        ('lora',         'Lora — Clásica'),
        ('merriweather', 'Merriweather — Formal'),
        ('montserrat',   'Montserrat — Moderna'),
        ('raleway',      'Raleway — Suave'),
    ]
    FONT_CUERPO_CHOICES = [
        ('nunito',   'Nunito — Amigable (predeterminada)'),
        ('opensans', 'Open Sans — Limpia'),
        ('lato',     'Lato — Neutra'),
        ('roboto',   'Roboto — Técnica'),
        ('poppins',  'Poppins — Contemporánea'),
    ]
    HEADER_FONDO_CHOICES = [
        ('blanco',       'Blanco'),
        ('transparente', 'Transparente (sobre el banner)'),
        ('suave',        'Rosa suave'),
        ('oscuro',       'Oscuro / Vino'),
    ]
    FOOTER_FONDO_CHOICES = [
        ('oscuro', 'Oscuro (predeterminado)'),
        ('rose',   'Vino / Marca'),
        ('blanco', 'Blanco / Claro'),
    ]
    TAMANO_CHOICES = [
        ('sm', 'Pequeña (14 px)'),
        ('md', 'Normal (16 px)'),
        ('lg', 'Grande (18 px)'),
    ]

    # ── Header ──
    header_logo_alto = models.PositiveSmallIntegerField(
        default=48,
        verbose_name='Altura del logo (px)',
        help_text='Entre 32 y 120 px. Afecta el navbar y el footer.',
    )
    header_fondo = models.CharField(
        max_length=15, default='blanco', choices=HEADER_FONDO_CHOICES,
        verbose_name='Fondo del menú de navegación',
    )

    # ── Tipografía ──
    tipografia_titulo = models.CharField(
        max_length=20, default='playfair', choices=FONT_TITULO_CHOICES,
        verbose_name='Fuente de títulos y encabezados',
    )
    tipografia_cuerpo = models.CharField(
        max_length=20, default='nunito', choices=FONT_CUERPO_CHOICES,
        verbose_name='Fuente del cuerpo de texto',
    )
    tamano_fuente_base = models.CharField(
        max_length=5, default='md', choices=TAMANO_CHOICES,
        verbose_name='Tamaño base de la fuente',
    )

    # ── Footer ──
    footer_fondo = models.CharField(
        max_length=10, default='oscuro', choices=FOOTER_FONDO_CHOICES,
        verbose_name='Color de fondo del footer',
    )

    class Meta:
        verbose_name = 'Estilo del sitio'
        verbose_name_plural = 'Estilo del sitio'

    def __str__(self):
        return 'Estilo del sitio'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_config(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    # ── Helpers para templates ──

    _FONT_GFONTS = {
        'playfair':     'Playfair+Display:ital,wght@0,600;1,500',
        'lora':         'Lora:wght@400;600;700',
        'merriweather': 'Merriweather:wght@300;400;700',
        'montserrat':   'Montserrat:wght@300;400;600;700;800',
        'raleway':      'Raleway:wght@300;400;600;700;800',
        'nunito':       'Nunito:wght@300;400;600;700;800',
        'opensans':     'Open+Sans:wght@300;400;600;700',
        'lato':         'Lato:wght@300;400;700',
        'roboto':       'Roboto:wght@300;400;500;700',
        'poppins':      'Poppins:wght@300;400;500;600;700',
    }
    _FONT_CSS = {
        'playfair':     "'Playfair Display', serif",
        'lora':         "'Lora', serif",
        'merriweather': "'Merriweather', serif",
        'montserrat':   "'Montserrat', sans-serif",
        'raleway':      "'Raleway', sans-serif",
        'nunito':       "'Nunito', sans-serif",
        'opensans':     "'Open Sans', sans-serif",
        'lato':         "'Lato', sans-serif",
        'roboto':       "'Roboto', sans-serif",
        'poppins':      "'Poppins', sans-serif",
    }

    @property
    def google_fonts_url(self):
        fonts = {
            self._FONT_GFONTS.get(self.tipografia_titulo, ''),
            self._FONT_GFONTS.get(self.tipografia_cuerpo, ''),
        }
        fonts.discard('')
        if not fonts:
            return ''
        family_param = '&family='.join(sorted(fonts))
        return f'https://fonts.googleapis.com/css2?family={family_param}&display=swap'

    @property
    def css_font_titulo(self):
        return self._FONT_CSS.get(self.tipografia_titulo, "'Playfair Display', serif")

    @property
    def css_font_cuerpo(self):
        return self._FONT_CSS.get(self.tipografia_cuerpo, "'Nunito', sans-serif")

    @property
    def css_tamano_base(self):
        return {'sm': '14px', 'md': '16px', 'lg': '18px'}.get(self.tamano_fuente_base, '16px')


class SeccionHome(models.Model):
    """Controla el orden, visibilidad y opciones de cada sección de la página principal."""

    CLAVE_CHOICES = [
        ('banners',   'Banners / Hero'),
        ('servicios', 'Servicios'),
        ('equipo',    'Sobre nosotros / Equipo'),
        ('galeria',   'Galería de fotos'),
        ('videos',    'Videos'),
        ('recursos',  'Recursos descargables'),
        ('redes',     'Redes sociales'),
        ('contacto',  'Contacto'),
        ('custom',    'Sección personalizada'),
    ]
    TIPO_CHOICES = [
        ('builtin', 'Integrada'),
        ('custom',  'Personalizada'),
    ]
    FONDO_CHOICES = [
        ('blanco', 'Blanco'),
        ('suave',  'Suave (rosado claro)'),
        ('pastel', 'Pastel (blush degradado)'),
    ]
    PADDING_CHOICES = [
        ('sm', 'Compacto'),
        ('md', 'Normal'),
        ('lg', 'Amplio'),
    ]
    ALTURA_CHOICES = [
        ('50',  '50vh — Pequeño'),
        ('70',  '70vh — Mediano'),
        ('85',  '85vh — Grande (por defecto)'),
        ('100', '100vh — Pantalla completa'),
    ]
    ICONOS = {
        'banners':   'bi-image-fill',
        'servicios': 'bi-heart-pulse-fill',
        'equipo':    'bi-people-fill',
        'galeria':   'bi-images',
        'videos':    'bi-camera-video-fill',
        'recursos':  'bi-file-earmark-fill',
        'redes':     'bi-share-fill',
        'contacto':  'bi-envelope-fill',
    }
    DESCRIPCIONES = {
        'banners':   'Slider de imágenes en el tope de la página',
        'servicios': 'Grid de servicios con cards',
        'equipo':    'Presentación del equipo profesional',
        'galeria':   'Grilla de fotos del espacio',
        'videos':    'Grid de videos de YouTube o propios',
        'recursos':  'Material descargable para pacientes',
        'redes':     'Links a redes sociales con íconos grandes',
        'contacto':  'Formulario de contacto e información',
    }

    clave   = models.CharField(max_length=20, choices=CLAVE_CHOICES)
    tipo    = models.CharField(max_length=10, choices=TIPO_CHOICES, default='builtin',
        verbose_name='Tipo de sección')
    visible = models.BooleanField(default=True, verbose_name='Visible en el sitio')
    orden   = models.PositiveSmallIntegerField(default=0)

    # ── Título y subtítulo personalizados ──
    nombre_custom    = models.CharField(max_length=100, blank=True,
        verbose_name='Nombre de la sección',
        help_text='Nombre que aparece en el panel (solo para secciones personalizadas)')
    titulo_custom    = models.CharField(max_length=200, blank=True,
        verbose_name='Título personalizado',
        help_text='Dejar vacío para usar el título por defecto')
    subtitulo_custom = models.CharField(max_length=300, blank=True,
        verbose_name='Subtítulo / descripción personalizada',
        help_text='Dejar vacío para usar el subtítulo por defecto')

    # ── Contenido (secciones personalizadas) ──
    CONTENIDO_TIPO_CHOICES = [
        ('texto',   'Texto plano'),
        ('banner',  'Banner / Carrusel'),
        ('galeria', 'Galería de fotos'),
    ]
    contenido_tipo = models.CharField(
        max_length=10,
        choices=CONTENIDO_TIPO_CHOICES,
        default='texto',
        verbose_name='Tipo de contenido',
        help_text='Define cómo se muestra el contenido de esta sección',
    )
    contenido  = models.TextField(blank=True,
        verbose_name='Contenido de la sección',
        help_text='Texto principal. Se acepta HTML básico.')
    boton_texto = models.CharField(max_length=80, blank=True,
        verbose_name='Texto del botón')
    boton_url   = models.CharField(max_length=300, blank=True,
        verbose_name='URL del botón',
        help_text='Ej: /contacto/ o https://...')

    # ── Apariencia general ──
    fondo   = models.CharField(max_length=10, choices=FONDO_CHOICES, default='blanco',
        verbose_name='Color de fondo')
    padding = models.CharField(max_length=5, choices=PADDING_CHOICES, default='md',
        verbose_name='Espaciado vertical')

    # ── Banners ──
    banner_altura      = models.CharField(max_length=5, choices=ALTURA_CHOICES, default='85',
        verbose_name='Altura del banner')
    banner_autoplay    = models.BooleanField(default=True,
        verbose_name='Avance automático')
    banner_intervalo   = models.PositiveSmallIntegerField(default=5,
        verbose_name='Intervalo entre slides (segundos)',
        help_text='Entre 2 y 15 segundos')
    banner_indicadores = models.BooleanField(default=True,
        verbose_name='Mostrar puntos indicadores de posición')
    banner_controles   = models.BooleanField(default=True,
        verbose_name='Mostrar flechas de navegación (anterior / siguiente)')
    banner_overlay     = models.BooleanField(default=True,
        verbose_name='Mostrar overlay oscuro sobre las imágenes')

    # ── Servicios ──
    servicios_columnas    = models.PositiveSmallIntegerField(
        choices=[(2, '2 columnas'), (3, '3 columnas'), (4, '4 columnas')], default=3,
        verbose_name='Número de columnas')
    servicios_max         = models.PositiveSmallIntegerField(default=6,
        verbose_name='Máximo de servicios a mostrar',
        help_text='0 = mostrar todos')
    servicios_boton_turno = models.BooleanField(default=True,
        verbose_name='Mostrar botón de turno en cada servicio')

    # ── Equipo ──
    equipo_max = models.PositiveSmallIntegerField(default=4,
        verbose_name='Máximo de profesionales a mostrar',
        help_text='0 = mostrar todos')

    # ── Galería ──
    galeria_max         = models.PositiveSmallIntegerField(default=9,
        verbose_name='Máximo de fotos a mostrar',
        help_text='0 = mostrar todas')
    galeria_tam_columna = models.PositiveSmallIntegerField(default=190,
        verbose_name='Ancho mínimo de cada foto (px)',
        help_text='Más alto = fotos más grandes y menos columnas. Rango sugerido: 150–350px')

    # ── Videos ──
    videos_max      = models.PositiveSmallIntegerField(default=6,
        verbose_name='Máximo de videos a mostrar',
        help_text='0 = mostrar todos')
    videos_columnas = models.PositiveSmallIntegerField(
        choices=[(2, '2 columnas'), (3, '3 columnas')], default=3,
        verbose_name='Número de columnas')

    # ── Recursos ──
    recursos_max      = models.PositiveSmallIntegerField(default=0,
        verbose_name='Máximo de recursos a mostrar',
        help_text='0 = mostrar todos')
    recursos_columnas = models.PositiveSmallIntegerField(
        choices=[(2, '2 columnas'), (3, '3 columnas'), (4, '4 columnas')], default=3,
        verbose_name='Número de columnas')

    class Meta:
        ordering = ['orden']
        verbose_name = 'Sección de la página principal'
        verbose_name_plural = 'Diseño de la página principal'

    def __str__(self):
        if self.tipo == 'custom':
            return self.nombre_custom or f'Sección personalizada #{self.pk}'
        return dict(self.CLAVE_CHOICES).get(self.clave, self.clave)

    # ── Métodos de clase ──

    @classmethod
    def get_visibles(cls):
        """Secciones visibles en orden. Crea defaults si es la primera vez."""
        if not cls.objects.exists():
            cls._crear_defaults()
        return cls.objects.filter(visible=True).order_by('orden')

    @classmethod
    def get_todas(cls):
        """Todas las secciones en orden. Crea defaults si es la primera vez."""
        if not cls.objects.exists():
            cls._crear_defaults()
        return cls.objects.all().order_by('orden')

    @classmethod
    def _crear_defaults(cls):
        defaults_map = {
            'banners':   {'orden': 1, 'fondo': 'blanco'},
            'servicios': {'orden': 2, 'fondo': 'blanco'},
            'equipo':    {'orden': 3, 'fondo': 'suave'},
            'galeria':   {'orden': 4, 'fondo': 'blanco'},
            'videos':    {'orden': 5, 'fondo': 'suave'},
            'recursos':  {'orden': 6, 'fondo': 'blanco'},
            'redes':     {'orden': 7, 'fondo': 'pastel'},
            'contacto':  {'orden': 8, 'fondo': 'suave'},
        }
        for clave, kwargs in defaults_map.items():
            kwargs['tipo'] = 'builtin'
            cls.objects.get_or_create(clave=clave, tipo='builtin', defaults=kwargs)

    # ── Propiedades de ayuda para templates ──

    @property
    def icono(self):
        if self.tipo == 'custom':
            return 'bi-layout-text-window'
        return self.ICONOS.get(self.clave, 'bi-grid')

    @property
    def descripcion(self):
        if self.tipo == 'custom':
            return self.subtitulo_custom or self.contenido[:80] or 'Sección de contenido personalizado'
        return self.DESCRIPCIONES.get(self.clave, '')

    @property
    def fondo_class(self):
        return {'suave': 'section-soft', 'pastel': 'section-redes'}.get(self.fondo, '')

    @property
    def padding_css(self):
        return {'sm': '3rem', 'md': '5.5rem', 'lg': '8rem'}.get(self.padding, '5.5rem')

    @property
    def banner_intervalo_ms(self):
        return self.banner_intervalo * 1000

    @property
    def servicios_col(self):
        return {2: 'col-lg-6', 3: 'col-lg-4', 4: 'col-lg-3'}.get(self.servicios_columnas, 'col-lg-4')

    @property
    def videos_col(self):
        return {2: 'col-lg-6', 3: 'col-lg-4'}.get(self.videos_columnas, 'col-lg-4')

    @property
    def recursos_col(self):
        return {2: 'col-lg-6', 3: 'col-lg-4', 4: 'col-lg-3'}.get(self.recursos_columnas, 'col-lg-4')
