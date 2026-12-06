"""Utilidades de seguridad: IP del cliente, bloqueo de login y límite de envíos."""
from django.conf import settings
from django.core.cache import cache
from django.shortcuts import render


def client_ip(request):
    """IP real del visitante.

    En producción (PythonAnywhere) el sitio está detrás de un proxy que pone la IP
    real en X-Real-IP. En desarrollo se usa REMOTE_ADDR, así nadie puede falsear
    la cabecera para esquivar los límites.
    """
    if not settings.DEBUG:
        ip = request.META.get('HTTP_X_REAL_IP', '').strip()
        if ip:
            return ip
    return request.META.get('REMOTE_ADDR', '')


def login_bloqueado(request, original_response=None, credentials=None):
    """Pantalla que muestra django-axes cuando hay demasiados intentos fallidos."""
    return render(request, 'web/login.html', {
        'form': type('F', (), {'errors': False})(),
        'next': '',
        'bloqueado': True,
        'horas_bloqueo': settings.AXES_COOLOFF_TIME,
    }, status=429)


def limite_superado(request, accion, maximo, segundos):
    """Cuenta una acción por IP y devuelve True si ya pasó el máximo en la ventana de tiempo."""
    clave = f'limite:{accion}:{client_ip(request)}'
    if cache.add(clave, 1, segundos):
        return False
    try:
        cantidad = cache.incr(clave)
    except ValueError:  # la clave venció entre add() e incr()
        cache.set(clave, 1, segundos)
        return False
    return cantidad > maximo
