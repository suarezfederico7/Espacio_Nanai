from django import forms
from .models import (
    MensajeContacto, SiteConfig, Banner, Servicio,
    Profesional, Foto, Video, Recurso, RedSocial, EmailConfig, SeccionHome, EstiloSitio
)

CSS_INPUT = 'form-control'
CSS_SELECT = 'form-select'
CSS_CHECK = 'form-check-input'
CSS_FILE = 'form-control'


def _w(cls=CSS_INPUT, **kw):
    return {'class': cls, **kw}


class ContactoForm(forms.ModelForm):
    # Campo trampa (honeypot): oculto para las personas, los bots suelen completarlo.
    sitio_web = forms.CharField(
        required=False, label='No completar este campo',
        widget=forms.TextInput(attrs={
            'autocomplete': 'off', 'tabindex': '-1',
            'style': 'position:absolute;left:-10000px;', 'aria-hidden': 'true',
        }),
    )

    def clean_sitio_web(self):
        if self.cleaned_data.get('sitio_web'):
            raise forms.ValidationError('Envío rechazado.')
        return ''

    class Meta:
        model = MensajeContacto
        fields = ['nombre', 'email', 'telefono', 'asunto', 'mensaje']
        widgets = {
            'nombre':   forms.TextInput(attrs=_w(placeholder='Tu nombre completo')),
            'email':    forms.EmailInput(attrs=_w(placeholder='tu@email.com')),
            'telefono': forms.TextInput(attrs=_w(placeholder='Tu teléfono (opcional)')),
            'asunto':   forms.TextInput(attrs=_w(placeholder='Asunto')),
            'mensaje':  forms.Textarea(attrs=_w(rows=5, placeholder='¿En qué podemos ayudarte?')),
        }
        labels = {
            'nombre': 'Nombre completo', 'email': 'Email',
            'telefono': 'Teléfono', 'asunto': 'Asunto', 'mensaje': 'Mensaje',
        }


class SiteConfigForm(forms.ModelForm):
    class Meta:
        model = SiteConfig
        fields = [
            'nombre_sitio', 'tagline', 'logo', 'favicon',
            'email_principal', 'telefono', 'direccion', 'google_maps_url',
            'solo_particular', 'texto_solo_particular', 'meta_descripcion',
        ]
        widgets = {
            'nombre_sitio':            forms.TextInput(attrs=_w()),
            'tagline':                 forms.TextInput(attrs=_w()),
            'logo':                    forms.FileInput(attrs=_w(CSS_FILE, **{'data-image-upload': 'true'})),
            'favicon':                 forms.FileInput(attrs=_w(CSS_FILE, **{'data-image-upload': 'true'})),
            'email_principal':         forms.EmailInput(attrs=_w()),
            'telefono':                forms.TextInput(attrs=_w()),
            'direccion':               forms.TextInput(attrs=_w()),
            'google_maps_url':         forms.URLInput(attrs=_w()),
            'solo_particular':         forms.CheckboxInput(attrs={'class': CSS_CHECK}),
            'texto_solo_particular':   forms.TextInput(attrs=_w()),
            'meta_descripcion':        forms.Textarea(attrs=_w(rows=3)),
        }


class BannerForm(forms.ModelForm):
    class Meta:
        model = Banner
        fields = ['titulo', 'subtitulo', 'imagen', 'imagen_movil', 'texto_boton', 'url_boton', 'orden', 'activo']
        widgets = {
            'titulo':       forms.TextInput(attrs=_w()),
            'subtitulo':    forms.Textarea(attrs=_w(rows=3)),
            'imagen':       forms.FileInput(attrs=_w(CSS_FILE, **{'data-image-upload': 'true'})),
            'imagen_movil': forms.FileInput(attrs=_w(CSS_FILE, **{'data-image-upload': 'true'})),
            'texto_boton':  forms.TextInput(attrs=_w()),
            'url_boton':    forms.TextInput(attrs=_w()),
            'orden':        forms.NumberInput(attrs=_w()),
            'activo':       forms.CheckboxInput(attrs={'class': CSS_CHECK}),
        }


class ServicioForm(forms.ModelForm):
    class Meta:
        model = Servicio
        fields = ['titulo', 'descripcion', 'icono', 'imagen', 'para_quienes', 'url_turno', 'email_turno', 'orden', 'activo']
        widgets = {
            'titulo':       forms.TextInput(attrs=_w()),
            'descripcion':  forms.Textarea(attrs=_w(rows=4)),
            'icono':        forms.Select(attrs=_w(CSS_SELECT)),
            'imagen':       forms.FileInput(attrs=_w(CSS_FILE, **{'data-image-upload': 'true'})),
            'para_quienes': forms.TextInput(attrs=_w(placeholder='Ej: Niños y Adultos')),
            'url_turno':    forms.URLInput(attrs=_w()),
            'email_turno':  forms.EmailInput(attrs=_w()),
            'orden':        forms.NumberInput(attrs=_w()),
            'activo':       forms.CheckboxInput(attrs={'class': CSS_CHECK}),
        }


class ProfesionalForm(forms.ModelForm):
    class Meta:
        model = Profesional
        fields = ['nombre', 'titulo_profesional', 'foto', 'biografia', 'email', 'instagram', 'orden', 'activo']
        widgets = {
            'nombre':              forms.TextInput(attrs=_w()),
            'titulo_profesional':  forms.TextInput(attrs=_w()),
            'foto':                forms.FileInput(attrs=_w(CSS_FILE, **{'data-image-upload': 'true'})),
            'biografia':           forms.Textarea(attrs=_w(rows=4)),
            'email':               forms.EmailInput(attrs=_w()),
            'instagram':           forms.URLInput(attrs=_w()),
            'orden':               forms.NumberInput(attrs=_w()),
            'activo':              forms.CheckboxInput(attrs={'class': CSS_CHECK}),
        }


class FotoForm(forms.ModelForm):
    class Meta:
        model = Foto
        fields = ['titulo', 'imagen', 'descripcion', 'categoria', 'orden', 'activo']
        widgets = {
            'titulo':      forms.TextInput(attrs=_w()),
            'imagen':      forms.FileInput(attrs=_w(CSS_FILE, **{'data-image-upload': 'true'})),
            'descripcion': forms.Textarea(attrs=_w(rows=3)),
            'categoria':   forms.Select(attrs=_w(CSS_SELECT)),
            'orden':       forms.NumberInput(attrs=_w()),
            'activo':      forms.CheckboxInput(attrs={'class': CSS_CHECK}),
        }


class VideoForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ['titulo', 'descripcion', 'youtube_id', 'archivo_video', 'miniatura', 'orden', 'activo']
        widgets = {
            'titulo':        forms.TextInput(attrs=_w()),
            'descripcion':   forms.Textarea(attrs=_w(rows=3)),
            'youtube_id':    forms.TextInput(attrs=_w(placeholder='Ej: dQw4w9WgXcQ')),
            'archivo_video': forms.FileInput(attrs=_w(CSS_FILE)),
            'miniatura':     forms.FileInput(attrs=_w(CSS_FILE, **{'data-image-upload': 'true'})),
            'orden':         forms.NumberInput(attrs=_w()),
            'activo':        forms.CheckboxInput(attrs={'class': CSS_CHECK}),
        }


class RecursoForm(forms.ModelForm):
    class Meta:
        model = Recurso
        fields = ['titulo', 'descripcion', 'archivo', 'url_externa', 'icono', 'gratuito', 'orden', 'activo']
        widgets = {
            'titulo':       forms.TextInput(attrs=_w()),
            'descripcion':  forms.Textarea(attrs=_w(rows=3)),
            'archivo':      forms.FileInput(attrs=_w(CSS_FILE)),
            'url_externa':  forms.URLInput(attrs=_w()),
            'icono':        forms.TextInput(attrs=_w(placeholder='Ej: bi-file-earmark-pdf')),
            'gratuito':     forms.CheckboxInput(attrs={'class': CSS_CHECK}),
            'orden':        forms.NumberInput(attrs=_w()),
            'activo':       forms.CheckboxInput(attrs={'class': CSS_CHECK}),
        }


class RedSocialForm(forms.ModelForm):
    class Meta:
        model = RedSocial
        fields = ['plataforma', 'url', 'orden', 'activo']
        widgets = {
            'plataforma': forms.Select(attrs=_w(CSS_SELECT)),
            'url':        forms.URLInput(attrs=_w()),
            'orden':      forms.NumberInput(attrs=_w()),
            'activo':     forms.CheckboxInput(attrs={'class': CSS_CHECK}),
        }


class EmailConfigForm(forms.ModelForm):
    # Mostrar contraseña como texto protegido pero con opción de verla
    email_host_password = forms.CharField(
        required=False,
        label='Contraseña / Clave de aplicación',
        widget=forms.PasswordInput(
            attrs=_w(placeholder='Dejar en blanco para no cambiarla'),
            render_value=False,
        ),
        help_text='Para Gmail: generá una "Contraseña de aplicación" en tu cuenta Google.',
    )

    class Meta:
        model = EmailConfig
        fields = [
            'email_host', 'email_port', 'email_host_user', 'email_host_password',
            'use_tls', 'use_ssl', 'nombre_remitente', 'activo',
        ]
        widgets = {
            'email_host':       forms.TextInput(attrs=_w(placeholder='smtp.gmail.com')),
            'email_port':       forms.NumberInput(attrs=_w()),
            'email_host_user':  forms.EmailInput(attrs=_w(placeholder='tucuenta@gmail.com')),
            'use_tls':          forms.CheckboxInput(attrs={'class': CSS_CHECK}),
            'use_ssl':          forms.CheckboxInput(attrs={'class': CSS_CHECK}),
            'nombre_remitente': forms.TextInput(attrs=_w(placeholder='Espacio Nanai')),
            'activo':           forms.CheckboxInput(attrs={'class': CSS_CHECK}),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        # Si el campo contraseña quedó vacío, preservar la contraseña guardada
        if not self.cleaned_data.get('email_host_password'):
            try:
                instance.email_host_password = EmailConfig.objects.get(pk=1).email_host_password
            except EmailConfig.DoesNotExist:
                pass
        if commit:
            instance.save()
        return instance


class RespuestaMensajeForm(forms.Form):
    asunto = forms.CharField(
        max_length=200,
        label='Asunto',
        widget=forms.TextInput(attrs=_w()),
    )
    cuerpo = forms.CharField(
        label='Mensaje',
        widget=forms.Textarea(attrs=_w(rows=8, placeholder='Escribí tu respuesta aquí...')),
    )


class SeccionHomeForm(forms.ModelForm):
    class Meta:
        model = SeccionHome
        exclude = ['clave', 'orden', 'tipo']
        widgets = {
            # General
            'visible':         forms.CheckboxInput(attrs={'class': CSS_CHECK}),
            'nombre_custom':   forms.TextInput(attrs=_w(placeholder='Ej: Nuestra historia')),
            'titulo_custom':   forms.TextInput(attrs=_w()),
            'subtitulo_custom':forms.TextInput(attrs=_w()),
            'fondo':           forms.Select(attrs=_w(CSS_SELECT)),
            'padding':         forms.Select(attrs=_w(CSS_SELECT)),
            # Contenido personalizado
            'contenido_tipo': forms.Select(attrs=_w(CSS_SELECT)),
            'contenido':    forms.Textarea(attrs=_w(rows=6, placeholder='Texto de la sección. Se acepta HTML básico.')),
            'boton_texto':  forms.TextInput(attrs=_w(placeholder='Ej: Conocenos')),
            'boton_url':    forms.TextInput(attrs=_w(placeholder='Ej: /nosotros/ o https://...')),
            # Banners
            'banner_altura':      forms.Select(attrs=_w(CSS_SELECT)),
            'banner_autoplay':    forms.CheckboxInput(attrs={'class': CSS_CHECK}),
            'banner_intervalo':   forms.NumberInput(attrs=_w(min='2', max='15')),
            'banner_indicadores': forms.CheckboxInput(attrs={'class': CSS_CHECK}),
            'banner_controles':   forms.CheckboxInput(attrs={'class': CSS_CHECK}),
            'banner_overlay':     forms.CheckboxInput(attrs={'class': CSS_CHECK}),
            # Servicios
            'servicios_columnas':    forms.Select(attrs=_w(CSS_SELECT)),
            'servicios_max':         forms.NumberInput(attrs=_w(min='0')),
            'servicios_boton_turno': forms.CheckboxInput(attrs={'class': CSS_CHECK}),
            # Equipo
            'equipo_max': forms.NumberInput(attrs=_w(min='0')),
            # Galería
            'galeria_max':         forms.NumberInput(attrs=_w(min='0')),
            'galeria_tam_columna': forms.NumberInput(attrs=_w(min='100', max='500')),
            # Videos
            'videos_max':      forms.NumberInput(attrs=_w(min='0')),
            'videos_columnas': forms.Select(attrs=_w(CSS_SELECT)),
            # Recursos
            'recursos_max':      forms.NumberInput(attrs=_w(min='0')),
            'recursos_columnas': forms.Select(attrs=_w(CSS_SELECT)),
        }


class EstiloSitioForm(forms.ModelForm):
    class Meta:
        model = EstiloSitio
        fields = [
            'header_logo_alto', 'header_fondo',
            'tipografia_titulo', 'tipografia_cuerpo', 'tamano_fuente_base',
            'footer_fondo',
        ]
        widgets = {
            'header_logo_alto':   forms.NumberInput(attrs=_w(min='32', max='120')),
            'header_fondo':       forms.Select(attrs=_w(CSS_SELECT)),
            'tipografia_titulo':  forms.Select(attrs=_w(CSS_SELECT)),
            'tipografia_cuerpo':  forms.Select(attrs=_w(CSS_SELECT)),
            'tamano_fuente_base': forms.Select(attrs=_w(CSS_SELECT)),
            'footer_fondo':       forms.Select(attrs=_w(CSS_SELECT)),
        }
