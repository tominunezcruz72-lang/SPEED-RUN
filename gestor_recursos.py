# -*- coding: utf-8 -*-
"""Gestor simple de recursos visuales."""

from pathlib import Path
import configuracion as cfg

RECURSOS_DIR = cfg.RECURSOS_DIR
FONDOS_PANTALLAS_DIR = getattr(cfg, "FONDOS_PANTALLAS_DIR", RECURSOS_DIR / "fondos_pantallas")
TEXTURAS_DIR = getattr(cfg, "TEXTURAS_DIR", RECURSOS_DIR / "texturas")


def buscar_con_extensiones(carpeta, nombre):
    carpeta = Path(carpeta)
    base = Path(str(nombre)).stem

    for ext in [".png", ".jpg", ".jpeg", ".webp", ".gif"]:
        ruta = carpeta / f"{base}{ext}"
        if ruta.exists():
            return ruta

    ruta = carpeta / str(nombre)
    if ruta.exists():
        return ruta

    return None


def buscar_fondo_pantalla(nombre_pantalla):
    return buscar_con_extensiones(FONDOS_PANTALLAS_DIR, nombre_pantalla)


def buscar_textura(nombre):
    for carpeta in [
        TEXTURAS_DIR,
        TEXTURAS_DIR / "rpg",
        TEXTURAS_DIR / "run_gun",
        TEXTURAS_DIR / "tiles",
        TEXTURAS_DIR / "ui",
        TEXTURAS_DIR / "personajes",
        TEXTURAS_DIR / "enemigos",
    ]:
        encontrado = buscar_con_extensiones(carpeta, nombre)
        if encontrado:
            return encontrado
    return None
