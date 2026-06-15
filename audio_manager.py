# -*- coding: utf-8 -*-
"""Control de música de fondo para Ñötho Digital."""

try:
    import pygame
except ImportError:
    pygame = None

from configuracion import RECURSOS_DIR
from app_settings import cargar_configuracion, guardar_configuracion

try:
    from gestor_configuracion import cargar_configuracion as cargar_configuracion_usuario
    from gestor_configuracion import guardar_configuracion as guardar_configuracion_usuario
except Exception:
    cargar_configuracion_usuario = None
    guardar_configuracion_usuario = None

MUSICA_FONDO = RECURSOS_DIR / "musica.mp3"

_musica_activa = False
_volumen_actual = 0.35


def _leer_preferencias_audio():
    """Lee audio desde app_settings y configuracion_usuario sin romper compatibilidad."""
    config_app = cargar_configuracion()
    config_usuario = {}
    if cargar_configuracion_usuario:
        try:
            config_usuario = cargar_configuracion_usuario()
        except Exception:
            config_usuario = {}

    activa = config_usuario.get(
        "musica_activa",
        config_usuario.get("musica", config_app.get("musica_activa", True))
    )
    volumen = config_usuario.get("volumen_musica", config_app.get("volumen", 35))
    return bool(activa), int(volumen)


def _guardar_preferencias_audio(activa=None, volumen=None):
    """Guarda audio en ambos sistemas de configuración."""
    config_app = cargar_configuracion()
    if activa is not None:
        config_app["musica_activa"] = bool(activa)
    if volumen is not None:
        config_app["volumen"] = int(volumen)
    guardar_configuracion(config_app)

    if cargar_configuracion_usuario and guardar_configuracion_usuario:
        try:
            config_usuario = cargar_configuracion_usuario()
            if activa is not None:
                config_usuario["musica"] = bool(activa)
                config_usuario["musica_activa"] = bool(activa)
            if volumen is not None:
                config_usuario["volumen_musica"] = int(volumen)
            guardar_configuracion_usuario(config_usuario)
        except Exception:
            pass


def iniciar_musica():
    """Inicia la música usando la configuración guardada."""
    global _musica_activa, _volumen_actual

    activa, volumen = _leer_preferencias_audio()
    _volumen_actual = volumen / 100

    if pygame is None:
        print("pygame no está instalado. La música no se reproducirá.")
        return

    if not MUSICA_FONDO.exists():
        print("No se encontró musica.mp3 en la carpeta recursos.")
        return

    try:
        pygame.mixer.init()
        pygame.mixer.music.load(str(MUSICA_FONDO))
        pygame.mixer.music.set_volume(_volumen_actual)

        if activa:
            pygame.mixer.music.play(-1)
            _musica_activa = True
        else:
            _musica_activa = False

    except Exception as error:
        print("No se pudo iniciar la música:", error)


def detener_musica():
    """Detiene la música de fondo."""
    global _musica_activa

    if pygame is None:
        return

    try:
        pygame.mixer.music.stop()
        _musica_activa = False
    except Exception:
        pass


def activar_musica(activar):
    """Activa o desactiva la música."""
    global _musica_activa

    _guardar_preferencias_audio(activa=activar)

    if pygame is None:
        return False

    try:
        if activar:
            # Si no hay música sonando, intenta reproducirla.
            if not pygame.mixer.music.get_busy():
                if MUSICA_FONDO.exists():
                    pygame.mixer.music.load(str(MUSICA_FONDO))
                    pygame.mixer.music.play(-1)
            else:
                pygame.mixer.music.unpause()
            _musica_activa = True
        else:
            pygame.mixer.music.pause()
            _musica_activa = False
    except Exception:
        pass

    return _musica_activa


def cambiar_volumen_porcentaje(valor):
    """Cambia volumen usando un porcentaje de 0 a 100."""
    global _volumen_actual

    valor = int(float(valor))
    valor = max(0, min(100, valor))
    _volumen_actual = valor / 100

    _guardar_preferencias_audio(volumen=valor)

    if pygame is not None:
        try:
            pygame.mixer.music.set_volume(_volumen_actual)
        except Exception:
            pass

    return valor


def volumen_actual():
    """Devuelve el volumen actual en porcentaje."""
    _, volumen = _leer_preferencias_audio()
    return int(volumen)


def musica_activa():
    """Indica si la música está activa según la configuración."""
    activa, _ = _leer_preferencias_audio()
    return bool(activa)
