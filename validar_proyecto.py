# -*- coding: utf-8 -*-
"""Validador rápido de Ñätho Digital.

Ejecutar desde la carpeta del proyecto:
    python validar_proyecto.py
"""

from __future__ import annotations

import json
import py_compile
from pathlib import Path

BASE = Path(__file__).resolve().parent

ARCHIVOS_CLAVE = [
    "principal.py",
    "componentes_ui.py",
    "configuracion.py",
    "gestor_configuracion.py",
    "gestor_recursos.py",
    "estado_app.py",
    "almacenamiento.py",
    "logica_juego.py",
    "datos/questions.json",
    "datos/users.json",
    "datos/games.json",
    "datos/competitions.json",
    "recursos/fondos_pantallas/fondos_pantallas.json",
]

FONDOS_REQUERIDOS = [
    "inicio", "login", "dashboard", "registro_competencia", "categorias", "turno",
    "instrucciones", "pregunta", "retroalimentacion", "resultados",
    "resultados_competencia", "perfil", "historial", "creditos", "configuracion",
    "introduccion",
]


def existe_fondo(nombre: str) -> bool:
    carpeta = BASE / "recursos" / "fondos_pantallas"
    for ext in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"):
        if (carpeta / f"{nombre}{ext}").exists():
            return True
    return (BASE / "recursos" / "fondo_villa_carbon.png").exists()


def main() -> int:
    errores = []
    advertencias = []

    for archivo in ARCHIVOS_CLAVE:
        if not (BASE / archivo).exists():
            errores.append(f"Falta archivo clave: {archivo}")

    for py in BASE.rglob("*.py"):
        if "__pycache__" in py.parts:
            continue
        try:
            py_compile.compile(str(py), doraise=True)
        except Exception as exc:
            errores.append(f"Error de sintaxis en {py.relative_to(BASE)}: {exc}")

    try:
        preguntas = json.loads((BASE / "datos" / "questions.json").read_text(encoding="utf-8"))
        total = sum(len(v) for v in preguntas.values())
        if total < 1:
            errores.append("questions.json no tiene preguntas.")
    except Exception as exc:
        errores.append(f"No se pudo leer questions.json: {exc}")

    for fondo in FONDOS_REQUERIDOS:
        if not existe_fondo(fondo):
            advertencias.append(f"Falta fondo exacto o fondo base para: {fondo}")

    print("VALIDACIÓN ÑÄTHO DIGITAL")
    print("=" * 30)
    if errores:
        print("ERRORES:")
        for e in errores:
            print("-", e)
    else:
        print("Sin errores críticos de estructura o sintaxis.")

    if advertencias:
        print("\nADVERTENCIAS:")
        for a in advertencias:
            print("-", a)
    else:
        print("Fondos: OK por archivo exacto o fallback base.")

    return 1 if errores else 0


if __name__ == "__main__":
    raise SystemExit(main())
