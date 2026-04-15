from django.urls import path
from . import views

app_name = 'web'

urlpatterns = [
    # ── Sitio público ──
    path('', views.home, name='home'),
    path('galeria/', views.galeria, name='galeria'),
    path('videos/', views.videos_view, name='videos'),
    path('servicios/', views.servicios, name='servicios'),
    path('nosotros/', views.nosotros, name='nosotros'),
    path('contacto/', views.contacto, name='contacto'),

    # ── Auth ──
    path('entrar/', views.login_view, name='login'),
    path('salir/', views.logout_view, name='logout'),

    # ── Panel principal ──
    path('panel/', views.panel, name='panel'),
    path('panel/configuracion/', views.panel_config, name='panel_config'),

    # ── Panel Banners ──
    path('panel/banners/', views.panel_banners, name='panel_banners'),
    path('panel/banners/nuevo/', views.panel_banner_nuevo, name='panel_banner_nuevo'),
    path('panel/banners/<int:pk>/', views.panel_banner_editar, name='panel_banner_editar'),
    path('panel/banners/<int:pk>/eliminar/', views.panel_banner_eliminar, name='panel_banner_eliminar'),

    # ── Panel Servicios ──
    path('panel/servicios/', views.panel_servicios, name='panel_servicios'),
    path('panel/servicios/nuevo/', views.panel_servicio_nuevo, name='panel_servicio_nuevo'),
    path('panel/servicios/<int:pk>/', views.panel_servicio_editar, name='panel_servicio_editar'),
    path('panel/servicios/<int:pk>/eliminar/', views.panel_servicio_eliminar, name='panel_servicio_eliminar'),

    # ── Panel Equipo ──
    path('panel/equipo/', views.panel_equipo, name='panel_equipo'),
    path('panel/equipo/nuevo/', views.panel_profesional_nuevo, name='panel_profesional_nuevo'),
    path('panel/equipo/<int:pk>/', views.panel_profesional_editar, name='panel_profesional_editar'),
    path('panel/equipo/<int:pk>/eliminar/', views.panel_profesional_eliminar, name='panel_profesional_eliminar'),

    # ── Panel Galería ──
    path('panel/galeria/', views.panel_galeria, name='panel_galeria'),
    path('panel/galeria/nueva/', views.panel_foto_nueva, name='panel_foto_nueva'),
    path('panel/galeria/<int:pk>/', views.panel_foto_editar, name='panel_foto_editar'),
    path('panel/galeria/<int:pk>/eliminar/', views.panel_foto_eliminar, name='panel_foto_eliminar'),

    # ── Panel Videos ──
    path('panel/videos/', views.panel_videos, name='panel_videos'),
    path('panel/videos/nuevo/', views.panel_video_nuevo, name='panel_video_nuevo'),
    path('panel/videos/<int:pk>/', views.panel_video_editar, name='panel_video_editar'),
    path('panel/videos/<int:pk>/eliminar/', views.panel_video_eliminar, name='panel_video_eliminar'),

    # ── Panel Recursos ──
    path('panel/recursos/', views.panel_recursos, name='panel_recursos'),
    path('panel/recursos/nuevo/', views.panel_recurso_nuevo, name='panel_recurso_nuevo'),
    path('panel/recursos/<int:pk>/', views.panel_recurso_editar, name='panel_recurso_editar'),
    path('panel/recursos/<int:pk>/eliminar/', views.panel_recurso_eliminar, name='panel_recurso_eliminar'),

    # ── Panel Redes ──
    path('panel/redes/', views.panel_redes, name='panel_redes'),
    path('panel/redes/nueva/', views.panel_red_nueva, name='panel_red_nueva'),
    path('panel/redes/<int:pk>/', views.panel_red_editar, name='panel_red_editar'),
    path('panel/redes/<int:pk>/eliminar/', views.panel_red_eliminar, name='panel_red_eliminar'),

    # ── Panel Mensajes ──
    path('panel/mensajes/', views.panel_mensajes, name='panel_mensajes'),
    path('panel/mensajes/<int:pk>/leido/', views.panel_marcar_leido, name='panel_marcar_leido'),
    path('panel/mensajes/<int:pk>/eliminar/', views.panel_eliminar_mensaje, name='panel_eliminar_mensaje'),
    path('panel/mensajes/<int:pk>/responder/', views.panel_responder_mensaje, name='panel_responder_mensaje'),

    # ── Panel Correo ──
    path('panel/correo/', views.panel_correo, name='panel_correo'),
    path('panel/correo/probar/', views.panel_correo_probar, name='panel_correo_probar'),

    # ── Panel Layout / Diseño ──
    path('panel/layout/', views.panel_layout, name='panel_layout'),
    path('panel/layout/nuevo/', views.panel_layout_nuevo, name='panel_layout_nuevo'),
    path('panel/layout/orden/', views.panel_layout_orden, name='panel_layout_orden'),
    path('panel/layout/<int:pk>/', views.panel_layout_editar, name='panel_layout_editar'),
    path('panel/layout/<int:pk>/toggle/', views.panel_layout_toggle, name='panel_layout_toggle'),
    path('panel/layout/<int:pk>/eliminar/', views.panel_layout_eliminar, name='panel_layout_eliminar'),

    # ── Panel Estilo visual ──
    path('panel/estilo/', views.panel_estilo, name='panel_estilo'),
]
