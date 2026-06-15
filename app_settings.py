# -*- coding: utf-8 -*-
"""Configuración guardada de la aplicación Ñötho Digital.

Guarda opciones del usuario en datos/app_settings.json para que la aplicación
recuerde el volumen, música, dificultad visual y otras preferencias.
"""

from almacenamiento import leer_json, guardar_json
from configuracion import DATA_DIR

SETTINGS_FILE = DATA_DIR / "app_settings.json"

CONFIG_DEFAULT = {
    "musica_activa": True,
    "volumen": 35,
    "sonidos_ui": True,
    "alto_contraste": False,
    "tamano_texto": "Normal",
    "mostrar_ayuda_inicio": True,
    "confirmar_salidas": True
}


def cargar_configuracion():
    """Carga la configuración guardada."""
    datos = leer_json(SETTINGS_FILE, CONFIG_DEFAULT.copy())

    # Asegura que existan todas las llaves aunque el JSON sea viejo.
    for clave, valor in CONFIG_DEFAULT.items():
        datos.setdefault(clave, valor)

    return datos


def guardar_configuracion(datos):
    """Guarda la configuración."""
    guardar_json(SETTINGS_FILE, datos)


def reiniciar_configuracion():
    """Restaura la configuración inicial."""
    guardar_configuracion(CONFIG_DEFAULT.copy())
    return CONFIG_DEFAULT.copy()
