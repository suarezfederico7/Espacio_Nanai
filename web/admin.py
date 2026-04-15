from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import (
    SiteConfig, Banner, Servicio, Profesional,
    Foto, Video, Recurso, RedSocial, MensajeContacto
)

admin.site.site_header = 'Espacio Nanai — Panel de Administración'
admin.site.site_title = 'Espacio Nanai Admin'
admin.site.index_title = 'Bienvenida al panel de administración'


@admin.register(SiteConfig)
class SiteConfigAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Identidad', {
            'fields': ('nombre_sitio', 'tagline', 'logo', 'favicon')
        }),
        ('Contacto', {
            'fields': ('email_principal', 'telefono', 'direccion', 'google_maps_url')
        }),
        ('Atención', {
            'fields': ('solo_particular', 'texto_solo_particular')
        }),
        ('SEO', {
            'fields': ('meta_descripcion',),
            'classes': ('collapse',)
        }),
    )

    def preview_logo(self, obj):
        if obj.logo:
            return format_html('<img src="{}" style="height:60px;border-radius:8px;" />', obj.logo.url)
        return '—'
    preview_logo.short_description = 'Logo actual'

    readonly_fields = ('preview_logo',)

    def has_add_permission(self, request):
        return not SiteConfig.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ('preview_imagen', 'titulo', 'orden', 'activo')
    list_display_links = ('titulo',)
    list_editable = ('orden', 'activo')
    list_filter = ('activo',)
    search_fields = ('titulo', 'subtitulo')
    ordering = ('orden',)

    def preview_imagen(self, obj):
        if obj.imagen:
            return format_html(
                '<img src="{}" style="height:55px;width:100px;object-fit:cover;border-radius:6px;" />',
                obj.imagen.url
            )
        return '—'
    preview_imagen.short_description = 'Vista previa'


@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'para_quienes', 'orden', 'activo')
    list_editable = ('orden', 'activo')
    list_filter = ('activo',)
    search_fields = ('titulo', 'descripcion')
    ordering = ('orden',)


@admin.register(Profesional)
class ProfesionalAdmin(admin.ModelAdmin):
    list_display = ('preview_foto', 'nombre', 'titulo_profesional', 'email', 'orden', 'activo')
    list_display_links = ('nombre',)
    list_editable = ('orden', 'activo')
    ordering = ('orden',)

    def preview_foto(self, obj):
        if obj.foto:
            return format_html(
                '<img src="{}" style="height:50px;width:50px;object-fit:cover;border-radius:50%;" />',
                obj.foto.url
            )
        return '—'
    preview_foto.short_description = 'Foto'


@admin.register(Foto)
class FotoAdmin(admin.ModelAdmin):
    list_display = ('preview_imagen', 'titulo', 'categoria', 'orden', 'activo', 'creado')
    list_display_links = ('titulo',)
    list_editable = ('orden', 'activo')
    list_filter = ('activo', 'categoria')
    search_fields = ('titulo', 'descripcion')
    ordering = ('orden', '-creado')

    def preview_imagen(self, obj):
        if obj.imagen:
            return format_html(
                '<img src="{}" style="height:55px;width:80px;object-fit:cover;border-radius:6px;" />',
                obj.imagen.url
            )
        return '—'
    preview_imagen.short_description = 'Vista previa'


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ('preview_thumb', 'titulo', 'youtube_id', 'orden', 'activo', 'creado')
    list_display_links = ('titulo',)
    list_editable = ('orden', 'activo')
    list_filter = ('activo',)
    search_fields = ('titulo', 'descripcion')
    ordering = ('orden', '-creado')

    def preview_thumb(self, obj):
        url = obj.thumbnail_url
        if url:
            return format_html(
                '<img src="{}" style="height:55px;width:80px;object-fit:cover;border-radius:6px;" />',
                url
            )
        return '—'
    preview_thumb.short_description = 'Miniatura'


@admin.register(Recurso)
class RecursoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'gratuito', 'orden', 'activo', 'creado')
    list_editable = ('orden', 'activo')
    list_filter = ('activo', 'gratuito')
    search_fields = ('titulo', 'descripcion')
    ordering = ('orden', '-creado')


@admin.register(RedSocial)
class RedSocialAdmin(admin.ModelAdmin):
    list_display = ('plataforma', 'url', 'orden', 'activo')
    list_editable = ('orden', 'activo')
    ordering = ('orden',)


@admin.register(MensajeContacto)
class MensajeContactoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'email', 'telefono', 'asunto', 'leido', 'creado')
    list_display_links = ('nombre',)
    list_editable = ('leido',)
    list_filter = ('leido', 'creado')
    search_fields = ('nombre', 'email', 'mensaje')
    readonly_fields = ('nombre', 'email', 'telefono', 'asunto', 'mensaje', 'creado')
    ordering = ('-creado',)

    def has_add_permission(self, request):
        return False

    def ver_mensaje(self, obj):
        return format_html('<div style="white-space:pre-wrap;">{}</div>', obj.mensaje)
    ver_mensaje.short_description = 'Mensaje'

    fieldsets = (
        ('Datos del contacto', {
            'fields': ('nombre', 'email', 'telefono', 'asunto', 'creado', 'leido')
        }),
        ('Mensaje', {
            'fields': ('mensaje',)
        }),
    )
