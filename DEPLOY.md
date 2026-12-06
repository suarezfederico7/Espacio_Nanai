# Deploy en PythonAnywhere

En esta guía `USUARIO` es tu nombre de usuario de PythonAnywhere. El sitio queda en `https://USUARIO.pythonanywhere.com`.

> **Plan gratuito:** permite un solo sitio en `USUARIO.pythonanywhere.com`. Para un dominio propio (por ejemplo `espacionanai.com.ar`) hace falta un plan pago. El correo SMTP funciona con Gmail.

## 1. Subir el código

En tu máquina, primero hacé `git push` de los últimos cambios. Después, en PythonAnywhere abrí **Consoles → Bash** y corré:

```bash
git clone https://github.com/suarezfederico7/Espacio_Nanai.git
cd Espacio_Nanai
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

> Si el repo es privado, `git clone` te va a pedir usuario y un *Personal Access Token* de GitHub en lugar de la contraseña.

## 2. Crear el `.env`

Generá una clave secreta nueva. **No reutilices la que estuvo en el repo:**

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Creá el archivo `~/Espacio_Nanai/.env` (con `nano .env` o desde la pestaña **Files**):

```
DJANGO_SECRET_KEY=<la clave generada>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=USUARIO.pythonanywhere.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://USUARIO.pythonanywhere.com
DJANGO_ADMIN_URL=<una ruta difícil de adivinar, ej: gestion-7f3k2/>
```

> El panel propio sigue en `/entrar/`. El admin de Django queda en la ruta que pongas en `DJANGO_ADMIN_URL`; guardala, porque no aparece en ningún link público.

## 3. Base de datos y archivos subidos

**Opción A: llevar lo que ya cargaste en tu máquina**

1. Comprimí la carpeta `media/` en un zip.
2. Desde la pestaña **Files**, subí `db.sqlite3` y el zip a `~/Espacio_Nanai/`.
3. Descomprimí el zip:
   ```bash
   unzip media.zip
   ```
4. Corré las migraciones:
   ```bash
   python manage.py migrate
   ```

**Opción B: empezar de cero**

```bash
python manage.py migrate
python manage.py seed_inicial
python manage.py createsuperuser
```

En los dos casos, después juntá los estáticos:

```bash
python manage.py collectstatic --noinput
```

## 4. Configurar la Web app

En la pestaña **Web**:

1. **Add a new web app → Manual configuration → Python 3.13.** No elijas "Django": esa opción crea un proyecto nuevo.
2. **Virtualenv:** `/home/USUARIO/Espacio_Nanai/.venv`
3. **Source code:** `/home/USUARIO/Espacio_Nanai`
4. **WSGI configuration file:** abrilo, borrá todo y pegá:

   ```python
   import os
   import sys

   path = '/home/USUARIO/Espacio_Nanai'
   if path not in sys.path:
       sys.path.insert(0, path)

   os.environ['DJANGO_SETTINGS_MODULE'] = 'Desarrollo.settings'

   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```

5. **Static files:**

   | URL        | Directory                               |
   |------------|-----------------------------------------|
   | `/static/` | `/home/USUARIO/Espacio_Nanai/staticfiles` |
   | `/media/`  | `/home/USUARIO/Espacio_Nanai/media`       |

6. **Security → Force HTTPS:** activado.
7. Apretá **Reload**.

## 5. Comprobar

- Abrí `https://USUARIO.pythonanywhere.com` y revisá que carguen los estilos y las fotos.
- Entrá al panel y mandá un correo de prueba desde la configuración de correo. Con Gmail tenés que usar una **contraseña de aplicación**.
- Si algo falla, mirá el **Error log** en la pestaña Web.
- Chequeo de seguridad: `python manage.py check --deploy`.

## Si quedás bloqueado al entrar

Después de 5 claves incorrectas seguidas, el login queda bloqueado 1 hora para ese usuario desde esa IP. Para desbloquear antes, en una consola Bash:

```bash
cd ~/Espacio_Nanai && source .venv/bin/activate
python manage.py axes_reset
```

## Actualizar el sitio después de un cambio

```bash
cd ~/Espacio_Nanai
source .venv/bin/activate
git pull
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```

Después, **Reload** en la pestaña Web.

> `db.sqlite3`, `media/` y `.env` no están en git: `git pull` nunca los pisa. Hacé un backup de `db.sqlite3` y `media/` cada tanto.

## Desarrollo local

Tu `.env` local tiene `DJANGO_DEBUG=True`. Si clonás el proyecto en otra máquina, copiá `.env.example` como `.env` y poné `DJANGO_DEBUG=True`.
