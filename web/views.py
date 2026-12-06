from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.mail import EmailMessage
from django.http import JsonResponse
from django.utils.http import url_has_allowed_host_and_scheme
from .security import limite_superado
from .models import (
    SiteConfig, Banner, Servicio, Profesional,
    Foto, Video, Recurso, RedSocial, MensajeContacto, EmailConfig, SeccionHome, EstiloSitio
)
from .forms import (
    ContactoForm, SiteConfigForm, BannerForm, ServicioForm,
    ProfesionalForm, FotoForm, VideoForm, RecursoForm, RedSocialForm,
    EmailConfigForm, RespuestaMensajeForm, SeccionHomeForm, EstiloSitioForm,
)


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def _ctx_base():
    return {
        'config': SiteConfig.get_config(),
        'estilo': EstiloSitio.get_config(),
        'redes':  RedSocial.objects.filter(activo=True),
    }


def _ctx_panel(request):
    return {
        'mensajes_nuevos': MensajeContacto.objects.filter(leido=False).count(),
    }


def _enviar_notificacion_contacto(msg_obj):
    """Envía una copia del mensaje de contacto al email_principal del sitio."""
    try:
        email_cfg = EmailConfig.get_config()
        if not email_cfg.esta_configurado():
            return
        site = SiteConfig.get_config()
        destinatario = site.email_principal
        if not destinatario:
            return
        asunto = f'[Nuevo mensaje] {msg_obj.nombre}: {msg_obj.asunto or "Sin asunto"}'
        cuerpo = (
            f'Recibiste un nuevo mensaje desde el sitio web de {site.nombre_sitio}.\n\n'
            f'━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n'
            f'De:       {msg_obj.nombre}\n'
            f'Email:    {msg_obj.email}\n'
            f'Teléfono: {msg_obj.telefono or "—"}\n'
            f'Asunto:   {msg_obj.asunto or "—"}\n'
            f'Fecha:    {msg_obj.creado.strftime("%d/%m/%Y %H:%M")}\n'
            f'━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n'
            f'{msg_obj.mensaje}\n\n'
            f'━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n'
            f'Para responder podés hacerlo desde el panel o directamente '
            f'a este email: {msg_obj.email}\n'
        )
        conn = email_cfg.get_connection()
        email = EmailMessage(
            subject=asunto,
            body=cuerpo,
            from_email=email_cfg.from_address,
            to=[destinatario],
            reply_to=[f'{msg_obj.nombre} <{msg_obj.email}>'],
            connection=conn,
        )
        email.send()
    except Exception:
        pass  # Nunca interrumpir el guardado del mensaje por fallo de email


# Máximo de mensajes de contacto por IP en una hora (anti-spam)
CONTACTO_MAX_POR_HORA = 3


def _procesar_contacto(request, url_retorno):
    """Valida y guarda el formulario de contacto. Devuelve (form, respuesta_o_None)."""
    if request.method != 'POST':
        return ContactoForm(), None
    if limite_superado(request, 'contacto', CONTACTO_MAX_POR_HORA, 3600):
        messages.error(request, 'Recibimos varios mensajes tuyos en poco tiempo. Probá de nuevo en un rato.')
        return ContactoForm(), redirect(url_retorno)
    form = ContactoForm(request.POST)
    if form.is_valid():
        msg_obj = form.save()
        _enviar_notificacion_contacto(msg_obj)
        messages.success(request, '¡Gracias! Tu mensaje fue enviado. Te responderemos pronto.')
        return form, redirect(url_retorno)
    if form.has_error('sitio_web'):
        # Bot detectado: responder como si nada para no darle pistas
        messages.success(request, '¡Gracias! Tu mensaje fue enviado. Te responderemos pronto.')
        return ContactoForm(), redirect(url_retorno)
    return form, None


# ─────────────────────────────────────────────
# Vistas públicas
# ─────────────────────────────────────────────

def home(request):
    form, respuesta = _procesar_contacto(request, 'web:home')
    if respuesta:
        return respuesta

    secciones = SeccionHome.get_visibles()
    sec_map   = {s.clave: s for s in secciones}

    def _lim(clave, attr, fallback):
        s = sec_map.get(clave)
        return getattr(s, attr, fallback) if s else fallback

    serv_max   = _lim('servicios', 'servicios_max',  6)
    equipo_max = _lim('equipo',    'equipo_max',      4)
    gal_max    = _lim('galeria',   'galeria_max',     9)
    vid_max    = _lim('videos',    'videos_max',      6)
    rec_max    = _lim('recursos',  'recursos_max',    0)

    servicios_qs     = Servicio.objects.filter(activo=True)
    profesionales_qs = Profesional.objects.filter(activo=True)
    fotos_qs         = Foto.objects.filter(activo=True)
    videos_qs        = Video.objects.filter(activo=True)
    recursos_qs      = Recurso.objects.filter(activo=True)

    if serv_max:    servicios_qs     = servicios_qs[:serv_max]
    if equipo_max:  profesionales_qs = profesionales_qs[:equipo_max]
    if gal_max:     fotos_qs         = fotos_qs[:gal_max]
    if vid_max:     videos_qs        = videos_qs[:vid_max]
    if rec_max:     recursos_qs      = recursos_qs[:rec_max]

    ctx = _ctx_base()
    ctx.update({
        'secciones_home': secciones,
        'banners':        Banner.objects.filter(activo=True),
        'servicios':      servicios_qs,
        'profesionales':  profesionales_qs,
        'fotos':          fotos_qs,
        'videos':         videos_qs,
        'recursos':       recursos_qs,
        'form':           form,
    })
    return render(request, 'web/home.html', ctx)


def galeria(request):
    categoria = request.GET.get('categoria', '')
    fotos = Foto.objects.filter(activo=True)
    if categoria:
        fotos = fotos.filter(categoria=categoria)
    ctx = _ctx_base()
    ctx.update({'fotos': fotos, 'categoria_activa': categoria, 'categorias': Foto.CATEGORIA_CHOICES})
    return render(request, 'web/galeria.html', ctx)


def videos_view(request):
    ctx = _ctx_base()
    ctx.update({'videos': Video.objects.filter(activo=True)})
    return render(request, 'web/videos.html', ctx)


def servicios(request):
    ctx = _ctx_base()
    ctx.update({'servicios': Servicio.objects.filter(activo=True)})
    return render(request, 'web/servicios.html', ctx)


def nosotros(request):
    ctx = _ctx_base()
    ctx.update({'profesionales': Profesional.objects.filter(activo=True)})
    return render(request, 'web/nosotros.html', ctx)


def contacto(request):
    form, respuesta = _procesar_contacto(request, 'web:contacto')
    if respuesta:
        return respuesta
    ctx = _ctx_base()
    ctx.update({'form': form})
    return render(request, 'web/contacto.html', ctx)


# ─────────────────────────────────────────────
# Login / Logout
# ─────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('web:panel')

    form_errors = False
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.POST.get('next') or request.GET.get('next')
            # Solo redirigir a direcciones de este mismo sitio (evita redirección abierta)
            if not next_url or not url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
            ):
                next_url = 'web:panel'
            return redirect(next_url)
        form_errors = True

    return render(request, 'web/login.html', {
        'form': type('F', (), {'errors': form_errors})(),
        'next': request.GET.get('next', ''),
    })


def logout_view(request):
    logout(request)
    messages.success(request, 'Cerraste sesión correctamente.')
    return redirect('web:home')


# ─────────────────────────────────────────────
# Panel — Dashboard
# ─────────────────────────────────────────────

@login_required(login_url='web:login')
def panel(request):
    ctx = _ctx_panel(request)
    ctx['stats'] = {
        'banners':         Banner.objects.count(),
        'fotos':           Foto.objects.count(),
        'videos':          Video.objects.count(),
        'mensajes_nuevos': MensajeContacto.objects.filter(leido=False).count(),
    }
    return render(request, 'web/panel/inicio.html', ctx)


# ─────────────────────────────────────────────
# Panel — Configuración
# ─────────────────────────────────────────────

@login_required(login_url='web:login')
def panel_config(request):
    config = SiteConfig.get_config()
    if request.method == 'POST':
        form = SiteConfigForm(request.POST, request.FILES, instance=config)
        if form.is_valid():
            form.save()
            messages.success(request, 'Configuración guardada correctamente.')
            return redirect('web:panel_config')
    else:
        form = SiteConfigForm(instance=config)
    ctx = _ctx_panel(request)
    ctx.update({'form': form, 'config': config})
    return render(request, 'web/panel/config.html', ctx)


# ─────────────────────────────────────────────
# Helpers CRUD genérico
# ─────────────────────────────────────────────

def _crud_list(request, modelo, template, ctx_extra=None):
    ctx = _ctx_panel(request)
    ctx['objetos'] = modelo.objects.all()
    if ctx_extra:
        ctx.update(ctx_extra)
    return render(request, template, ctx)


def _crud_form(request, modelo, form_cls, url_lista, template, instance=None, ctx_extra=None):
    if request.method == 'POST':
        form = form_cls(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, 'Guardado correctamente.')
            return redirect(url_lista)
    else:
        form = form_cls(instance=instance)
    ctx = _ctx_panel(request)
    ctx['form'] = form
    ctx['url_lista'] = url_lista
    if ctx_extra:
        ctx.update(ctx_extra)
    return render(request, template, ctx)


def _crud_delete(request, modelo, pk, url_lista):
    obj = get_object_or_404(modelo, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Eliminado correctamente.')
    return redirect(url_lista)


# ─────────────────────────────────────────────
# Panel — Banners
# ─────────────────────────────────────────────

@login_required(login_url='web:login')
def panel_banners(request):
    ctx = _ctx_panel(request)
    ctx.update({
        'objetos': Banner.objects.all(),
        'titulo_pagina': 'Banners',
        'url_nuevo': 'web:panel_banner_nuevo',
        'url_editar_base': 'web:panel_banner_editar',
        'url_eliminar_base': 'web:panel_banner_eliminar',
    })
    return render(request, 'web/panel/banners.html', ctx)


@login_required(login_url='web:login')
def panel_banner_nuevo(request):
    return _crud_form(request, Banner, BannerForm, 'web:panel_banners',
                      'web/panel/form_generico.html',
                      ctx_extra={'titulo_pagina': 'Nuevo banner', 'titulo_seccion': 'Banners',
                                 'url_lista': '/panel/banners/'})


@login_required(login_url='web:login')
def panel_banner_editar(request, pk):
    obj = get_object_or_404(Banner, pk=pk)
    return _crud_form(request, Banner, BannerForm, 'web:panel_banners',
                      'web/panel/form_generico.html', instance=obj,
                      ctx_extra={'titulo_pagina': f'Editar banner: {obj.titulo}',
                                 'titulo_seccion': 'Banners', 'url_lista': '/panel/banners/'})


@login_required(login_url='web:login')
def panel_banner_eliminar(request, pk):
    return _crud_delete(request, Banner, pk, 'web:panel_banners')


# ─────────────────────────────────────────────
# Panel — Servicios
# ─────────────────────────────────────────────

@login_required(login_url='web:login')
def panel_servicios(request):
    ctx = _ctx_panel(request)
    ctx.update({'objetos': Servicio.objects.all(), 'titulo_pagina': 'Servicios'})
    return render(request, 'web/panel/servicios.html', ctx)


@login_required(login_url='web:login')
def panel_servicio_nuevo(request):
    return _crud_form(request, Servicio, ServicioForm, 'web:panel_servicios',
                      'web/panel/form_generico.html',
                      ctx_extra={'titulo_pagina': 'Nuevo servicio', 'titulo_seccion': 'Servicios',
                                 'url_lista': '/panel/servicios/'})


@login_required(login_url='web:login')
def panel_servicio_editar(request, pk):
    obj = get_object_or_404(Servicio, pk=pk)
    return _crud_form(request, Servicio, ServicioForm, 'web:panel_servicios',
                      'web/panel/form_generico.html', instance=obj,
                      ctx_extra={'titulo_pagina': f'Editar: {obj.titulo}',
                                 'titulo_seccion': 'Servicios', 'url_lista': '/panel/servicios/'})


@login_required(login_url='web:login')
def panel_servicio_eliminar(request, pk):
    return _crud_delete(request, Servicio, pk, 'web:panel_servicios')


# ─────────────────────────────────────────────
# Panel — Equipo
# ─────────────────────────────────────────────

@login_required(login_url='web:login')
def panel_equipo(request):
    ctx = _ctx_panel(request)
    ctx.update({'objetos': Profesional.objects.all(), 'titulo_pagina': 'Equipo profesional'})
    return render(request, 'web/panel/equipo.html', ctx)


@login_required(login_url='web:login')
def panel_profesional_nuevo(request):
    return _crud_form(request, Profesional, ProfesionalForm, 'web:panel_equipo',
                      'web/panel/form_generico.html',
                      ctx_extra={'titulo_pagina': 'Nuevo profesional', 'titulo_seccion': 'Equipo',
                                 'url_lista': '/panel/equipo/'})


@login_required(login_url='web:login')
def panel_profesional_editar(request, pk):
    obj = get_object_or_404(Profesional, pk=pk)
    return _crud_form(request, Profesional, ProfesionalForm, 'web:panel_equipo',
                      'web/panel/form_generico.html', instance=obj,
                      ctx_extra={'titulo_pagina': f'Editar: {obj.nombre}',
                                 'titulo_seccion': 'Equipo', 'url_lista': '/panel/equipo/'})


@login_required(login_url='web:login')
def panel_profesional_eliminar(request, pk):
    return _crud_delete(request, Profesional, pk, 'web:panel_equipo')


# ─────────────────────────────────────────────
# Panel — Galería
# ─────────────────────────────────────────────

@login_required(login_url='web:login')
def panel_galeria(request):
    ctx = _ctx_panel(request)
    ctx.update({'objetos': Foto.objects.all(), 'titulo_pagina': 'Galería de fotos'})
    return render(request, 'web/panel/galeria.html', ctx)


@login_required(login_url='web:login')
def panel_foto_nueva(request):
    return _crud_form(request, Foto, FotoForm, 'web:panel_galeria',
                      'web/panel/form_generico.html',
                      ctx_extra={'titulo_pagina': 'Nueva foto', 'titulo_seccion': 'Galería',
                                 'url_lista': '/panel/galeria/'})


@login_required(login_url='web:login')
def panel_foto_editar(request, pk):
    obj = get_object_or_404(Foto, pk=pk)
    return _crud_form(request, Foto, FotoForm, 'web:panel_galeria',
                      'web/panel/form_generico.html', instance=obj,
                      ctx_extra={'titulo_pagina': f'Editar: {obj.titulo or "Foto"}',
                                 'titulo_seccion': 'Galería', 'url_lista': '/panel/galeria/'})


@login_required(login_url='web:login')
def panel_foto_eliminar(request, pk):
    return _crud_delete(request, Foto, pk, 'web:panel_galeria')


# ─────────────────────────────────────────────
# Panel — Videos
# ─────────────────────────────────────────────

@login_required(login_url='web:login')
def panel_videos(request):
    ctx = _ctx_panel(request)
    ctx.update({'objetos': Video.objects.all(), 'titulo_pagina': 'Videos'})
    return render(request, 'web/panel/videos.html', ctx)


@login_required(login_url='web:login')
def panel_video_nuevo(request):
    return _crud_form(request, Video, VideoForm, 'web:panel_videos',
                      'web/panel/form_generico.html',
                      ctx_extra={'titulo_pagina': 'Nuevo video', 'titulo_seccion': 'Videos',
                                 'url_lista': '/panel/videos/'})


@login_required(login_url='web:login')
def panel_video_editar(request, pk):
    obj = get_object_or_404(Video, pk=pk)
    return _crud_form(request, Video, VideoForm, 'web:panel_videos',
                      'web/panel/form_generico.html', instance=obj,
                      ctx_extra={'titulo_pagina': f'Editar: {obj.titulo}',
                                 'titulo_seccion': 'Videos', 'url_lista': '/panel/videos/'})


@login_required(login_url='web:login')
def panel_video_eliminar(request, pk):
    return _crud_delete(request, Video, pk, 'web:panel_videos')


# ─────────────────────────────────────────────
# Panel — Recursos
# ─────────────────────────────────────────────

@login_required(login_url='web:login')
def panel_recursos(request):
    ctx = _ctx_panel(request)
    ctx.update({'objetos': Recurso.objects.all(), 'titulo_pagina': 'Recursos descargables'})
    return render(request, 'web/panel/recursos.html', ctx)


@login_required(login_url='web:login')
def panel_recurso_nuevo(request):
    return _crud_form(request, Recurso, RecursoForm, 'web:panel_recursos',
                      'web/panel/form_generico.html',
                      ctx_extra={'titulo_pagina': 'Nuevo recurso', 'titulo_seccion': 'Recursos',
                                 'url_lista': '/panel/recursos/'})


@login_required(login_url='web:login')
def panel_recurso_editar(request, pk):
    obj = get_object_or_404(Recurso, pk=pk)
    return _crud_form(request, Recurso, RecursoForm, 'web:panel_recursos',
                      'web/panel/form_generico.html', instance=obj,
                      ctx_extra={'titulo_pagina': f'Editar: {obj.titulo}',
                                 'titulo_seccion': 'Recursos', 'url_lista': '/panel/recursos/'})


@login_required(login_url='web:login')
def panel_recurso_eliminar(request, pk):
    return _crud_delete(request, Recurso, pk, 'web:panel_recursos')


# ─────────────────────────────────────────────
# Panel — Redes sociales
# ─────────────────────────────────────────────

@login_required(login_url='web:login')
def panel_redes(request):
    ctx = _ctx_panel(request)
    ctx.update({'objetos': RedSocial.objects.all(), 'titulo_pagina': 'Redes sociales'})
    return render(request, 'web/panel/redes.html', ctx)


@login_required(login_url='web:login')
def panel_red_nueva(request):
    return _crud_form(request, RedSocial, RedSocialForm, 'web:panel_redes',
                      'web/panel/form_generico.html',
                      ctx_extra={'titulo_pagina': 'Nueva red social', 'titulo_seccion': 'Redes',
                                 'url_lista': '/panel/redes/'})


@login_required(login_url='web:login')
def panel_red_editar(request, pk):
    obj = get_object_or_404(RedSocial, pk=pk)
    return _crud_form(request, RedSocial, RedSocialForm, 'web:panel_redes',
                      'web/panel/form_generico.html', instance=obj,
                      ctx_extra={'titulo_pagina': f'Editar: {obj.get_plataforma_display()}',
                                 'titulo_seccion': 'Redes', 'url_lista': '/panel/redes/'})


@login_required(login_url='web:login')
def panel_red_eliminar(request, pk):
    return _crud_delete(request, RedSocial, pk, 'web:panel_redes')


# ─────────────────────────────────────────────
# Panel — Mensajes
# ─────────────────────────────────────────────

@login_required(login_url='web:login')
def panel_mensajes(request):
    ctx = _ctx_panel(request)
    ctx['mensajes'] = MensajeContacto.objects.all()
    ctx['email_cfg'] = EmailConfig.get_config()
    return render(request, 'web/panel/mensajes.html', ctx)


@login_required(login_url='web:login')
def panel_marcar_leido(request, pk):
    msg = get_object_or_404(MensajeContacto, pk=pk)
    if request.method == 'POST':
        msg.leido = True
        msg.save()
    return redirect('web:panel_mensajes')


@login_required(login_url='web:login')
def panel_eliminar_mensaje(request, pk):
    return _crud_delete(request, MensajeContacto, pk, 'web:panel_mensajes')


@login_required(login_url='web:login')
def panel_responder_mensaje(request, pk):
    msg_obj = get_object_or_404(MensajeContacto, pk=pk)
    email_cfg = EmailConfig.get_config()

    if request.method == 'POST':
        form = RespuestaMensajeForm(request.POST)
        if form.is_valid():
            if not email_cfg.esta_configurado():
                messages.error(request, 'El correo no está configurado. Configuralo en Ajustes → Correo.')
                return redirect('web:panel_mensajes')
            try:
                conn = email_cfg.get_connection()
                email = EmailMessage(
                    subject=form.cleaned_data['asunto'],
                    body=form.cleaned_data['cuerpo'],
                    from_email=email_cfg.from_address,
                    to=[msg_obj.email],
                    reply_to=[email_cfg.from_address],
                    connection=conn,
                )
                email.send()
                # Marcar como leído al responder
                msg_obj.leido = True
                msg_obj.save()
                messages.success(request, f'Respuesta enviada a {msg_obj.email} correctamente.')
            except Exception as e:
                messages.error(request, f'Error al enviar el correo: {e}')
        else:
            messages.error(request, 'Revisá los datos del formulario.')
    return redirect('web:panel_mensajes')


# ─────────────────────────────────────────────
# Panel — Configuración de correo
# ─────────────────────────────────────────────

@login_required(login_url='web:login')
def panel_correo(request):
    config = EmailConfig.get_config()
    if request.method == 'POST':
        form = EmailConfigForm(request.POST, instance=config)
        if form.is_valid():
            form.save()
            messages.success(request, 'Configuración de correo guardada.')
            return redirect('web:panel_correo')
    else:
        form = EmailConfigForm(instance=config)
    ctx = _ctx_panel(request)
    ctx.update({'form': form, 'config': config})
    return render(request, 'web/panel/correo.html', ctx)


# ─────────────────────────────────────────────
# Panel — Diseño / Layout de la página principal
# ─────────────────────────────────────────────

@login_required(login_url='web:login')
def panel_layout(request):
    secciones = SeccionHome.get_todas()
    ctx = _ctx_panel(request)
    ctx.update({'secciones': secciones, 'titulo_pagina': 'Diseño de la página principal'})
    return render(request, 'web/panel/layout.html', ctx)


@login_required(login_url='web:login')
def panel_layout_editar(request, pk):
    sec = get_object_or_404(SeccionHome, pk=pk)
    if request.method == 'POST':
        form = SeccionHomeForm(request.POST, instance=sec)
        if form.is_valid():
            form.save()
            messages.success(request, f'Configuración de "{sec}" guardada.')
            return redirect('web:panel_layout')
    else:
        form = SeccionHomeForm(instance=sec)
    ctx = _ctx_panel(request)
    ctx.update({'form': form, 'seccion': sec, 'titulo_pagina': f'Configurar: {sec}'})
    return render(request, 'web/panel/layout_editar.html', ctx)


@login_required(login_url='web:login')
def panel_layout_orden(request):
    """AJAX: recibe lista de PKs y guarda el nuevo orden."""
    if request.method != 'POST':
        return JsonResponse({'ok': False}, status=405)
    import json
    try:
        data = json.loads(request.body)
        for i, pk in enumerate(data.get('orden', [])):
            SeccionHome.objects.filter(pk=int(pk)).update(orden=i + 1)
        return JsonResponse({'ok': True})
    except Exception as e:
        return JsonResponse({'ok': False, 'error': str(e)}, status=400)


@login_required(login_url='web:login')
def panel_layout_toggle(request, pk):
    """AJAX: alterna la visibilidad de una sección."""
    if request.method != 'POST':
        return JsonResponse({'ok': False}, status=405)
    sec = get_object_or_404(SeccionHome, pk=pk)
    sec.visible = not sec.visible
    sec.save()
    return JsonResponse({'ok': True, 'visible': sec.visible})


@login_required(login_url='web:login')
def panel_layout_nuevo(request):
    """Crea una nueva sección personalizada y redirige a su edición."""
    from django.db.models import Max
    max_orden = SeccionHome.objects.aggregate(m=Max('orden'))['m'] or 0
    sec = SeccionHome.objects.create(
        clave='custom',
        tipo='custom',
        nombre_custom='Nueva sección',
        orden=max_orden + 1,
        visible=False,
    )
    messages.success(request, 'Sección personalizada creada. Configurala antes de publicarla.')
    return redirect('web:panel_layout_editar', pk=sec.pk)


@login_required(login_url='web:login')
def panel_layout_eliminar(request, pk):
    """Elimina una sección personalizada (solo tipo=custom)."""
    sec = get_object_or_404(SeccionHome, pk=pk)
    if sec.tipo != 'custom':
        messages.error(request, 'Solo se pueden eliminar secciones personalizadas.')
        return redirect('web:panel_layout')
    if request.method == 'POST':
        nombre = str(sec)
        sec.delete()
        messages.success(request, f'Sección "{nombre}" eliminada.')
    return redirect('web:panel_layout')


# ─────────────────────────────────────────────
# Panel — Estilo visual (tipografía / header / footer)
# ─────────────────────────────────────────────

@login_required(login_url='web:login')
def panel_estilo(request):
    estilo = EstiloSitio.get_config()
    if request.method == 'POST':
        form = EstiloSitioForm(request.POST, instance=estilo)
        if form.is_valid():
            form.save()
            messages.success(request, 'Estilo visual guardado correctamente.')
            return redirect('web:panel_estilo')
    else:
        form = EstiloSitioForm(instance=estilo)
    ctx = _ctx_panel(request)
    ctx.update({'form': form, 'estilo': estilo})
    return render(request, 'web/panel/estilo.html', ctx)


@login_required(login_url='web:login')
def panel_correo_probar(request):
    """Envía un email de prueba y devuelve JSON con el resultado."""
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Método no permitido'}, status=405)
    email_cfg = EmailConfig.get_config()
    if not email_cfg.esta_configurado():
        return JsonResponse({'ok': False, 'error': 'La configuración está incompleta o inactiva.'})
    site = SiteConfig.get_config()
    destinatario = site.email_principal or email_cfg.email_host_user
    try:
        conn = email_cfg.get_connection()
        email = EmailMessage(
            subject=f'✓ Prueba de correo — {site.nombre_sitio}',
            body=(
                f'Este es un correo de prueba enviado desde el panel de {site.nombre_sitio}.\n\n'
                f'Si lo recibiste, la configuración SMTP es correcta.\n\n'
                f'Servidor: {email_cfg.email_host}:{email_cfg.email_port}\n'
                f'Usuario:  {email_cfg.email_host_user}\n'
            ),
            from_email=email_cfg.from_address,
            to=[destinatario],
            connection=conn,
        )
        email.send()
        return JsonResponse({'ok': True, 'destinatario': destinatario})
    except Exception as e:
        return JsonResponse({'ok': False, 'error': str(e)})
