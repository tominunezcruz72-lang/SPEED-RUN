
"""Configuración del proyecto: rutas, colores y reglas del juego."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "datos"
ASSETS_DIR = BASE_DIR / "recursos"
RECURSOS_DIR = ASSETS_DIR

QUESTIONS_FILE = DATA_DIR / "questions.json"
USERS_FILE = DATA_DIR / "users.json"
GAMES_FILE = DATA_DIR / "games.json"
COMPETITIONS_FILE = DATA_DIR / "competitions.json"

FONDO = "#22153E"
FONDO_PANEL = "#51247C"
TARJETA = "#643897"
MORADO = "#8F22FF"
MORADO_CLARO = "#C386FF"
AZUL = "#2865F6"
VERDE = "#03C879"
AMARILLO = "#F2C230"
ROJO = "#EA5169"
BLANCO = "#FFFFFF"
TEXTO_SEC = "#DECEEE"
NEGRO_TEXTO = "#24202C"
BORDE = "#8055B0"

PREGUNTAS_POR_PARTIDA = 5
TIEMPO_POR_PREGUNTA = 30
PUNTOS_POR_ACIERTO = 100
# Carpetas para personalizar fondos y texturas.
FONDOS_PANTALLAS_DIR = RECURSOS_DIR / "fondos_pantallas"
TEXTURAS_DIR = RECURSOS_DIR / "texturas"
DATOS_DIR = BASE_DIR / "datos"
CONFIG_USUARIO_FILE = DATOS_DIR / "configuracion_usuario.json"
