# -*- coding: utf-8 -*-
"""Gestor de configuración del usuario."""

import json
from pathlib import Path
import configuracion as cfg

DATOS_DIR = getattr(cfg, "DATOS_DIR", cfg.BASE_DIR / "datos")
CONFIG_FILE = getattr(cfg, "CONFIG_USUARIO_FILE", DATOS_DIR / "configuracion_usuario.json")

CONFIG_DEFAULT = {
    # Llaves históricas del proyecto
    "musica": True,
    "efectos": True,
    "volumen_musica": 60,
    "volumen_efectos": 70,

    # Alias nuevos para compatibilidad con audio_manager/app_settings
    "musica_activa": True,
    "efectos_activos": True,

    "pantalla_completa": False,
    "mostrar_fps": False,
    "mostrar_minimapa": True,
    "dificultad": "Normal",
    "tamano_texto": "Normal",
    "usar_fondos_personalizados": True,
    "usar_texturas_personalizadas": True,
    "velocidad_texto": "Normal",

    # Simple: textos para niños. Normal: texto más formal. Oculto: sólo botón ⚙.
    "modo_encabezado": "Simple"
}


def cargar_configuracion():
    DATOS_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_FILE.exists():
        guardar_configuracion(CONFIG_DEFAULT.copy())
        return CONFIG_DEFAULT.copy()

    try:
        datos = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except Exception:
        datos = {}

    config = CONFIG_DEFAULT.copy()
    config.update(datos)
    return config


def guardar_configuracion(config):
    DATOS_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(config, ensure_ascii=False, indent=4), encoding="utf-8")
