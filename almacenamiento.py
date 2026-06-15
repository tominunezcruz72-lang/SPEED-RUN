# -*- coding: utf-8 -*-
"""Lectura y escritura de archivos JSON."""
import json
from configuracion import DATA_DIR

def asegurar_carpeta_datos():
    """Crea la carpeta datos si no existe."""
    DATA_DIR.mkdir(exist_ok=True)

def leer_json(ruta, valor_inicial):
    """Lee un archivo JSON; si no existe o falla, crea uno nuevo."""
    asegurar_carpeta_datos()
    if not ruta.exists():
        guardar_json(ruta, valor_inicial)
        return valor_inicial
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        guardar_json(ruta, valor_inicial)
        return valor_inicial

def guardar_json(ruta, datos):
    """Guarda datos en formato JSON legible."""
    asegurar_carpeta_datos()
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=4), encoding="utf-8")
