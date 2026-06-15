# -*- coding: utf-8 -*-
"""Ñötho Digital - Aventura de Mekune: Mundo abierto.

Versión mundo abierto:
- Mapa extenso con Villa del Carbón, caminos, bosque, lago, montaña y templo.
- Misiones con NPC.
- Cuevas explorables.
- Enemigos en el mundo.
- Batallas con preguntas de ñötho.
- Jefes con diálogos filosóficos.
- Mini mapa.
- Guardado de progreso.

Ejecutar:
    python -m rpg.rpg_principal

Desde Tkinter:
    from rpg.rpg_principal import lanzar_rpg
    lanzar_rpg("Jugador")
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path

import pygame


# =========================
# RUTAS
# =========================
BASE_DIR = Path(__file__).resolve().parent.parent
RECURSOS_DIR = BASE_DIR / "recursos"
DATOS_DIR = BASE_DIR / "datos"

RPG_DIR = RECURSOS_DIR / "rpg"
TILES_DIR = RPG_DIR / "tiles"
SPRITES_DIR = RPG_DIR / "sprites"
ENEMIGOS_DIR = RPG_DIR / "enemigos"
FONDOS_DIR = RPG_DIR / "fondos"
CUEVAS_DIR = RPG_DIR / "cuevas"
MUSICA_DIR = RPG_DIR / "musica"

QUESTIONS_FILE = DATOS_DIR / "questions.json"
SAVE_FILE = DATOS_DIR / "rpg_open_world_save.json"


# =========================
# CONFIGURACIÓN
# =========================
ANCHO = 1200
ALTO = 720
FPS = 60
TILE = 32

MAPA_W = 220
MAPA_H = 140
MUNDO_W = MAPA_W * TILE
MUNDO_H = MAPA_H * TILE

CUEVA_W = 90
CUEVA_H = 56

VELOCIDAD = 4

BLANCO = (255, 255, 255)
NEGRO = (18, 15, 22)
FONDO = (34, 21, 62)
MORADO = (143, 34, 255)
MORADO_OSCURO = (81, 36, 124)
TARJETA = (100, 56, 151)
TEXTO_SEC = (222, 206, 238)
AMARILLO = (242, 194, 48)
VERDE = (3, 200, 121)
ROJO = (234, 81, 105)
AZUL = (40, 101, 246)
CAFE = (126, 83, 48)
AGUA = (38, 120, 170)
PASTO = (56, 116, 63)
BOSQUE = (29, 92, 48)
PIEDRA = (95, 95, 110)
ARENA = (230, 202, 120)
CUEVA = (53, 43, 55)

SOLIDOS_MUNDO = {"~", "^", "M", "#"}
SOLIDOS_CUEVA = {"#", "~"}


# =========================
# UTILIDADES
# =========================
def cargar_json(ruta: Path, inicial):
    """Carga JSON seguro."""
    if not ruta.exists():
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps(inicial, ensure_ascii=False, indent=4), encoding="utf-8")
        return inicial

    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except Exception:
        return inicial


def guardar_json(ruta: Path, datos):
    """Guarda JSON."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=4), encoding="utf-8")


def _buscar_recurso_imagen(nombre):
    """Busca imágenes en carpetas nuevas y anteriores del proyecto."""
    nombre = Path(nombre).name
    rutas = [
        BASE_DIR / nombre,
        RECURSOS_DIR / nombre,
        RECURSOS_DIR / "iconos" / "png_64" / nombre,
        RECURSOS_DIR / "rpg" / "sprites" / nombre,
        RECURSOS_DIR / "rpg" / "enemigos" / nombre,
        RECURSOS_DIR / "rpg" / "tiles" / nombre,
        RECURSOS_DIR / "rpg" / "animales" / nombre,
        RECURSOS_DIR / "rpg" / "comida" / nombre,
        RECURSOS_DIR / "run_gun" / "sprites" / nombre,
        RECURSOS_DIR / "run_gun" / "enemigos" / nombre,
        RECURSOS_DIR / "run_gun" / "tiles" / nombre,
    ]
    for ruta in rutas:
        if ruta.exists():
            return ruta
    return None


def cargar_imagen(ruta: Path, size, color):
    """Carga imagen desde ruta nueva o desde los recursos antiguos."""
    ruta_real = ruta if ruta.exists() else _buscar_recurso_imagen(ruta.name)

    if ruta_real and ruta_real.exists():
        try:
            img = pygame.image.load(str(ruta_real)).convert_alpha()
            return pygame.transform.smoothscale(img, size)
        except Exception:
            pass

    surf = pygame.Surface(size, pygame.SRCALPHA)
    surf.fill(color)
    return surf

def dibujar_texto(surface, texto, fuente, color, x, y, centro=False):
    """Dibuja texto."""
    render = fuente.render(str(texto), True, color)
    rect = render.get_rect()
    if centro:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(render, rect)
    return rect


def ajustar_texto(texto, fuente, ancho):
    """Corta texto en líneas."""
    palabras = str(texto).split()
    lineas = []
    actual = ""

    for palabra in palabras:
        prueba = (actual + " " + palabra).strip()
        if fuente.size(prueba)[0] <= ancho:
            actual = prueba
        else:
            if actual:
                lineas.append(actual)
            actual = palabra

    if actual:
        lineas.append(actual)

    return lineas


def slug(texto):
    """Crea nombre de archivo."""
    texto = texto.lower()
    cambios = {"á":"a", "é":"e", "í":"i", "ó":"o", "ú":"u", "ñ":"n", "ü":"u"}
    for a, b in cambios.items():
        texto = texto.replace(a, b)
    return "".join(c if c.isalnum() else "_" for c in texto).strip("_")


# =========================
# DATOS
# =========================
@dataclass
class Pregunta:
    id: str
    pregunta: str
    opciones: list[str]
    correcta: str
    explicacion: str
    categoria: str
    dificultad: str


@dataclass
class Quest:
    id: str
    nombre: str
    descripcion: str
    categoria: str
    dificultad: str
    tipo: str
    objetivo: int
    progreso: int = 0
    aceptada: bool = False
    completada: bool = False
    recompensa: int = 100


class Jugador:
    """Mekune en mundo abierto."""

    def __init__(self, nombre):
        self.nombre = nombre
        self.x = 22 * TILE
        self.y = 70 * TILE
        self.w = 36
        self.h = 46
        self.hp_max = 140
        self.hp = self.hp_max
        self.energia_max = 100
        self.energia = 60
        self.nivel = 1
        self.xp = 0
        self.aciertos = 0
        self.errores = 0
        self.puntos = 0
        self.dir = "abajo"

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def ganar_xp(self, cantidad):
        self.xp += cantidad
        self.puntos += cantidad * 3
        if self.xp >= self.nivel * 120:
            self.xp = 0
            self.nivel += 1
            self.hp_max += 15
            self.hp = self.hp_max
            self.energia_max += 10
            self.energia = self.energia_max


class NPC:
    """Personaje que entrega misión."""

    def __init__(self, nombre, x, y, quest_id, dialogo):
        self.nombre = nombre
        self.x = x
        self.y = y
        self.quest_id = quest_id
        self.dialogo = dialogo
        self.w = 36
        self.h = 46

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)


class Enemigo:
    """Enemigo de mundo abierto o cueva."""

    def __init__(self, nombre, x, y, categoria, dificultad, hp, danio, color, textura, quest_tag="", jefe=False):
        self.nombre = nombre
        self.x = float(x)
        self.y = float(y)
        self.w = 52 if not jefe else 82
        self.h = 52 if not jefe else 82
        self.categoria = categoria
        self.dificultad = dificultad
        self.hp_max = hp
        self.hp = hp
        self.danio = danio
        self.color = color
        self.textura = textura
        self.quest_tag = quest_tag
        self.jefe = jefe
        self.vivo = True
        self.base_x = float(x)
        self.base_y = float(y)
        self.t = random.randint(0, 100)

        self.dialogo_intro = (
            f"Te dices guardián de estas tierras, Mekune... "
            f"pero el territorio no se protege sólo con fuerza. "
            f"Se protege recordando su lengua."
        )

        self.dialogo_derrota = (
            "Me has derrotado esta vez, guardián. "
            "Pero volveré cuando la memoria se vuelva silencio."
        )

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def actualizar(self):
        """Movimiento leve de patrulla."""
        self.t += 1
        if not self.jefe:
            self.x = self.base_x + 18 * random.choice([-1, 1]) * 0 + 28 * __import__("math").sin(self.t / 60)


class CuevaEntrada:
    """Entrada a cueva."""

    def __init__(self, nombre, x, y, cueva_id, requerida_quest=None):
        self.nombre = nombre
        self.x = x
        self.y = y
        self.cueva_id = cueva_id
        self.requerida_quest = requerida_quest
        self.w = 58
        self.h = 60

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)


class ObjetoRecolectable:
    """Objeto de misión."""
    def __init__(self, nombre, x, y, quest_tag):
        self.nombre = nombre
        self.x = x
        self.y = y
        self.quest_tag = quest_tag
        self.tomado = False
        self.rect = pygame.Rect(x, y, 28, 28)


class ComidaRecolectable:
    """Comida o recurso que recupera vida/energía."""

    def __init__(self, nombre, x, y, cura=15, energia=5, textura="comida.png"):
        self.nombre = nombre
        self.x = x
        self.y = y
        self.cura = cura
        self.energia = energia
        self.textura = textura
        self.tomada = False
        self.rect = pygame.Rect(x, y, 28, 28)


class AnimalDomestico:
    """Animal característico que puede acompañar a Mekune."""

    def __init__(self, nombre, especie, x, y, habilidad, textura, color):
        self.nombre = nombre
        self.especie = especie
        self.x = float(x)
        self.y = float(y)
        self.w = 34
        self.h = 30
        self.habilidad = habilidad
        self.textura = textura
        self.color = color
        self.domesticado = False
        self.siguiendo = False
        self.dialogo = self._crear_dialogo()

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def _crear_dialogo(self):
        if self.especie == "perro":
            return "El perro mueve la cola. Si lo cuidas, puede detectar peligros cercanos."
        if self.especie == "conejo":
            return "El conejo del monte te observa. Su compañía ayuda a recuperar energía."
        if self.especie == "gallina":
            return "La gallina picotea tranquila. Puede dejar alimento durante el camino."
        if self.especie == "caballo":
            return "El caballo reconoce al guardián. Su fuerza mejora el recorrido."
        return "El animal parece entender la intención de Mekune."

    def actualizar(self, jugador):
        if not self.siguiendo:
            return

        objetivo_x = jugador.x - 44
        objetivo_y = jugador.y + 12
        dx = objetivo_x - self.x
        dy = objetivo_y - self.y

        if abs(dx) > 3:
            self.x += 2.2 if dx > 0 else -2.2
        if abs(dy) > 3:
            self.y += 2.0 if dy > 0 else -2.0


# =========================
# JUEGO
# =========================
class RPGMekuneMundoAbierto:
    """RPG mundo abierto con misiones y cuevas."""

    def __init__(self, nombre_jugador="Jugador"):
        pygame.init()

        try:
            pygame.mixer.init()
        except Exception:
            pass

        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Ñötho Digital - Mundo Abierto de Mekune")

        self.reloj = pygame.time.Clock()
        self.ejecutando = True

        self.fuente_titulo = pygame.font.SysFont("Arial", 34, bold=True)
        self.fuente = pygame.font.SysFont("Arial", 22, bold=True)
        self.fuente_mediana = pygame.font.SysFont("Arial", 18, bold=True)
        self.fuente_chica = pygame.font.SysFont("Arial", 14, bold=True)
        self.fuente_mini = pygame.font.SysFont("Arial", 11, bold=True)

        self.jugador = Jugador(nombre_jugador)
        self.estado = "mundo"  # mundo, cueva, batalla, dialogo, mapa_grande, quest_log, derrota, victoria
        self.area = "mundo"
        self.cueva_actual = ""
        self.cueva_salida = (0, 0)

        self.mensaje = "Explora Villa del Carbón. Habla con los guardianes y entra a cuevas."
        self.dialogo_actual = ""
        self.dialogo_titulo = ""

        self.cam_x = 0
        self.cam_y = 0

        self.mundo = self.generar_mundo()
        self.cuevas = {}
        self.npcs = []
        self.enemigos_mundo = []
        self.enemigos_cueva = []
        self.cuevas_entradas = []
        self.objetos = []
        self.comidas = []
        self.animales = []
        self.companeros = []
        self.inventario = {"Tamal": 0, "Agua": 0, "Maíz": 0, "Nopal": 0}
        self.quests = {}
        self.preguntas = self.cargar_preguntas()
        self.preguntas_usadas = set()
        self.pregunta_actual = None
        self.enemigo_actual = None
        self.anim_golpe = 0
        self.anim_objetivo = ""

        self.texturas = {}
        self.cargar_texturas()
        self.crear_quests()
        self.crear_entidades()
        self.cargar_guardado()

    # -------------------------
    # Recursos
    # -------------------------
    def cargar_texturas(self):
        self.texturas["mekune"] = cargar_imagen(SPRITES_DIR / "mekune_rpg.png", (44, 54), AMARILLO)
        self.texturas["mekune_batalla"] = cargar_imagen(SPRITES_DIR / "mekune_batalla.png", (150, 190), AMARILLO)
        self.texturas["npc"] = cargar_imagen(SPRITES_DIR / "npc_guardian.png", (40, 50), AZUL)
        self.texturas["enemigo"] = cargar_imagen(ENEMIGOS_DIR / "enemigo_mundo.png", (54, 54), ROJO)
        self.texturas["jefe"] = cargar_imagen(ENEMIGOS_DIR / "jefe_mundo.png", (92, 92), MORADO)
        self.texturas["cueva"] = cargar_imagen(TILES_DIR / "entrada_cueva.png", (64, 64), CUEVA)
        self.texturas["comida"] = cargar_imagen(RPG_DIR / "comida" / "comida.png", (28, 28), AMARILLO)
        self.texturas["tamal"] = cargar_imagen(RPG_DIR / "comida" / "tamal.png", (28, 28), (190, 140, 60))
        self.texturas["agua"] = cargar_imagen(RPG_DIR / "comida" / "agua.png", (28, 28), AGUA)
        self.texturas["maiz"] = cargar_imagen(RPG_DIR / "comida" / "maiz.png", (28, 28), AMARILLO)
        self.texturas["nopal"] = cargar_imagen(RPG_DIR / "comida" / "nopal.png", (28, 28), VERDE)
        self.texturas["perro"] = cargar_imagen(RPG_DIR / "animales" / "perro.png", (38, 32), (150, 100, 55))
        self.texturas["conejo"] = cargar_imagen(RPG_DIR / "animales" / "conejo.png", (34, 30), BLANCO)
        self.texturas["gallina"] = cargar_imagen(RPG_DIR / "animales" / "gallina.png", (34, 30), (240, 230, 200))
        self.texturas["caballo"] = cargar_imagen(RPG_DIR / "animales" / "caballo.png", (46, 38), CAFE)

    def cargar_preguntas(self):
        datos = cargar_json(QUESTIONS_FILE, {})
        preguntas = []
        for categoria, lista in datos.items():
            for p in lista:
                preguntas.append(
                    Pregunta(
                        id=p.get("id", p.get("pregunta", "")),
                        pregunta=p.get("pregunta", ""),
                        opciones=list(p.get("opciones", [])),
                        correcta=p.get("correcta", ""),
                        explicacion=p.get("explicacion", ""),
                        categoria=p.get("categoria", categoria),
                        dificultad=p.get("dificultad", "Fácil")
                    )
                )
        return preguntas

    # -------------------------
    # Mundo
    # -------------------------
    def generar_mundo(self):
        """Genera mapa extenso tipo mundo abierto."""
        mapa = [["." for _ in range(MAPA_W)] for _ in range(MAPA_H)]

        # Bordes montaña.
        for y in range(MAPA_H):
            for x in range(MAPA_W):
                if x < 3 or y < 3 or x > MAPA_W - 4 or y > MAPA_H - 4:
                    mapa[y][x] = "M"

        # Lago / presa Taxhimay.
        cx, cy = 135, 42
        for y in range(MAPA_H):
            for x in range(MAPA_W):
                dx = (x - cx) / 1.8
                dy = y - cy
                if dx * dx + dy * dy < 300:
                    mapa[y][x] = "~"

        # Bosques.
        random.seed(22)
        for _ in range(1800):
            x = random.randint(5, MAPA_W - 6)
            y = random.randint(5, MAPA_H - 6)
            if mapa[y][x] == "." and random.random() < 0.65:
                if (x < 70 and y < 45) or (x > 150 and y > 75) or (80 < x < 125 and 85 < y < 125):
                    mapa[y][x] = "^"

        # Montañas interiores.
        for _ in range(550):
            x = random.randint(5, MAPA_W - 6)
            y = random.randint(5, MAPA_H - 6)
            if (x > 35 and y > 95) or (x > 165 and y < 45):
                if mapa[y][x] == ".":
                    mapa[y][x] = "M"

        # Villa del Carbón centro.
        for y in range(64, 78):
            for x in range(15, 32):
                mapa[y][x] = "S"

        # Caminos principales.
        self.trazar_camino(mapa, (23, 71), (65, 72))
        self.trazar_camino(mapa, (65, 72), (110, 68))
        self.trazar_camino(mapa, (110, 68), (145, 52))
        self.trazar_camino(mapa, (110, 68), (158, 96))
        self.trazar_camino(mapa, (65, 72), (73, 32))
        self.trazar_camino(mapa, (158, 96), (190, 112))
        self.trazar_camino(mapa, (73, 32), (138, 42))

        # Templo final.
        for y in range(108, 120):
            for x in range(184, 199):
                mapa[y][x] = "T"

        return ["".join(fila) for fila in mapa]

    def trazar_camino(self, mapa, a, b):
        """Dibuja camino grueso entre dos puntos tile."""
        x1, y1 = a
        x2, y2 = b
        pasos = max(abs(x2 - x1), abs(y2 - y1)) + 1
        for i in range(pasos):
            t = i / pasos
            x = int(x1 + (x2 - x1) * t)
            y = int(y1 + (y2 - y1) * t)
            for dy in range(-1, 2):
                for dx in range(-1, 2):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < MAPA_W and 0 <= yy < MAPA_H:
                        mapa[yy][xx] = "="

    def generar_cueva(self, cueva_id):
        """Genera mapa de cueva."""
        mapa = [["." for _ in range(CUEVA_W)] for _ in range(CUEVA_H)]

        for y in range(CUEVA_H):
            for x in range(CUEVA_W):
                if x < 2 or y < 2 or x > CUEVA_W - 3 or y > CUEVA_H - 3:
                    mapa[y][x] = "#"

        random.seed(hash(cueva_id) & 99999)
        for _ in range(400):
            x = random.randint(5, CUEVA_W - 6)
            y = random.randint(5, CUEVA_H - 6)
            if random.random() < 0.58:
                mapa[y][x] = "#"

        # Sala de entrada y sala central.
        for y in range(25, 32):
            for x in range(5, 15):
                mapa[y][x] = "."
        for y in range(18, 38):
            for x in range(35, 58):
                mapa[y][x] = "."

        # Pasillo.
        for x in range(10, 48):
            for dy in range(-1, 2):
                mapa[28 + dy][x] = "."

        # Salida.
        mapa[28][6] = "X"

        return ["".join(f) for f in mapa]

    # -------------------------
    # Misiones
    # -------------------------
    def crear_quests(self):
        self.quests = {
            "q_saludos": Quest(
                "q_saludos",
                "La primera palabra",
                "Derrota a 3 sombras del bosque respondiendo preguntas de saludos.",
                "Saludos",
                "Fácil",
                "derrotar_saludos",
                3,
                recompensa=150
            ),
            "q_taxhimay": Quest(
                "q_taxhimay",
                "La cueva de Taxhimay",
                "Entra a la cueva de Taxhimay y derrota al guardián numérico.",
                "Números",
                "Medio",
                "cueva_taxhimay",
                1,
                recompensa=250
            ),
            "q_glifos": Quest(
                "q_glifos",
                "Los glifos del color",
                "Encuentra 5 glifos de color alrededor del lago.",
                "Colores",
                "Medio",
                "recolectar_glifos",
                5,
                recompensa=220
            ),
            "q_monte": Quest(
                "q_monte",
                "Bestias del monte",
                "Derrota 4 guardianes animales en la zona de montaña.",
                "Animales",
                "Difícil",
                "derrotar_animales",
                4,
                recompensa=320
            ),
            "q_templo": Quest(
                "q_templo",
                "El templo de la memoria",
                "Derrota al Guardián del Olvido en el templo. En extremo no puedes fallar.",
                "Vocabulario general",
                "Extremo",
                "jefe_final",
                1,
                recompensa=500
            ),
        }

        # Misiones secundarias de supervivencia y domesticación.
        self.quests["q_alimento"] = Quest(
            "q_alimento",
            "Alimento para el camino",
            "Recolecta 6 alimentos tradicionales para preparar el recorrido.",
            "Vocabulario general",
            "Fácil",
            "recolectar_comida",
            6,
            recompensa=180
        )
        self.quests["q_animales"] = Quest(
            "q_animales",
            "Compañeros del monte",
            "Domestica 3 animales característicos para que acompañen a Mekune.",
            "Animales",
            "Medio",
            "domesticar_animal",
            3,
            recompensa=260
        )

    def crear_entidades(self):
        """Crea NPC, enemigos, cuevas y objetos."""
        self.npcs = [
            NPC("Anciana del Centro", 23*TILE, 68*TILE, "q_saludos",
                "Mekune, no basta proteger caminos. Primero protege el saludo; ahí empieza la comunidad."),
            NPC("Pescador de Taxhimay", 140*TILE, 50*TILE, "q_taxhimay",
                "Bajo el agua vieja hay números que aún cuentan la memoria de este lugar."),
            NPC("Pintora del Lago", 127*TILE, 62*TILE, "q_glifos",
                "Los colores también hablan. Busca los glifos alrededor del lago."),
            NPC("Arriero del Monte", 165*TILE, 102*TILE, "q_monte",
                "El monte escucha a los animales. Si sabes nombrarlos, no te perderás."),
            NPC("Voz del Templo", 190*TILE, 110*TILE, "q_templo",
                "El último guardián no teme a tu fuerza. Teme a tu memoria."),
            NPC("Cocinera del Camino", 28*TILE, 76*TILE, "q_alimento",
                "Un guardián también necesita alimento. Reúne comida para resistir el viaje."),
            NPC("Cuidador del Monte", 155*TILE, 90*TILE, "q_animales",
                "Los animales no son herramientas: son compañeros. Si los respetas, caminarán contigo."),
        ]

        self.cuevas_entradas = [
            CuevaEntrada("Cueva de Taxhimay", 142*TILE, 44*TILE, "taxhimay", "q_taxhimay"),
            CuevaEntrada("Cueva del Monte", 173*TILE, 106*TILE, "monte", "q_monte"),
            CuevaEntrada("Cueva del Templo", 190*TILE, 116*TILE, "templo", "q_templo"),
        ]

        # Enemigos del mundo.
        self.enemigos_mundo = []
        for i, (x, y) in enumerate([(58,60), (62,74), (78,68)]):
            self.enemigos_mundo.append(Enemigo("Sombra del Saludo", x*TILE, y*TILE, "Saludos", "Fácil", 70, 10, MORADO, "sombra_saludo.png", "derrotar_saludos"))

        for i, (x, y) in enumerate([(158,96), (170,98), (174,111), (183,104)]):
            self.enemigos_mundo.append(Enemigo("Bestia del Monte", x*TILE, y*TILE, "Animales", "Difícil", 110, 18, CAFE, "bestia_monte.png", "derrotar_animales"))

        self.enemigos_mundo.append(Enemigo("Guardián del Olvido", 193*TILE, 113*TILE, "Vocabulario general", "Extremo", 220, 34, MORADO, "guardian_olvido.png", "jefe_final", jefe=True))

        # Objetos de misión.
        self.objetos = []
        for i, (x, y) in enumerate([(122,45), (150,39), (130,55), (145,62), (118,58)]):
            self.objetos.append(ObjetoRecolectable("Glifo de color", x*TILE, y*TILE, "recolectar_glifos"))

        # Comida tradicional / recursos de supervivencia.
        self.comidas = []
        comidas_base = [
            ("Tamal", 30, 73, 25, 8, "tamal.png"),
            ("Agua", 133, 48, 18, 18, "agua.png"),
            ("Maíz", 68, 74, 20, 10, "maiz.png"),
            ("Nopal", 161, 101, 18, 12, "nopal.png"),
            ("Tamal", 116, 69, 25, 8, "tamal.png"),
            ("Agua", 145, 57, 18, 18, "agua.png"),
            ("Maíz", 186, 110, 20, 10, "maiz.png"),
            ("Nopal", 84, 31, 18, 12, "nopal.png"),
        ]
        for nombre, x, y, cura, energia, textura in comidas_base:
            self.comidas.append(ComidaRecolectable(nombre, x*TILE, y*TILE, cura, energia, textura))

        # Animales característicos domesticables.
        self.animales = [
            AnimalDomestico("Tsu", "perro", 34*TILE, 70*TILE, "detecta enemigos", "perro.png", (150, 100, 55)),
            AnimalDomestico("Zänä", "conejo", 94*TILE, 88*TILE, "recupera energía", "conejo.png", BLANCO),
            AnimalDomestico("K'äni", "gallina", 50*TILE, 78*TILE, "encuentra comida", "gallina.png", (240, 230, 200)),
            AnimalDomestico("B'ada", "caballo", 170*TILE, 100*TILE, "resistencia", "caballo.png", CAFE),
        ]

    # -------------------------
    # Guardado
    # -------------------------
    def cargar_guardado(self):
        data = cargar_json(SAVE_FILE, {})
        s = data.get(self.jugador.nombre)
        if not s:
            return

        self.jugador.x = s.get("x", self.jugador.x)
        self.jugador.y = s.get("y", self.jugador.y)
        self.jugador.hp = s.get("hp", self.jugador.hp)
        self.jugador.nivel = s.get("nivel", self.jugador.nivel)
        self.jugador.xp = s.get("xp", self.jugador.xp)
        self.jugador.aciertos = s.get("aciertos", self.jugador.aciertos)
        self.jugador.errores = s.get("errores", self.jugador.errores)
        self.jugador.puntos = s.get("puntos", self.jugador.puntos)
        self.inventario.update(s.get("inventario", {}))

        animales_save = set(s.get("animales_domesticados", []))
        for animal in self.animales:
            if animal.nombre in animales_save:
                animal.domesticado = True
                animal.siguiendo = True
                if animal not in self.companeros:
                    self.companeros.append(animal)

        comidas_tomadas = set(s.get("comidas_tomadas", []))
        for comida in self.comidas:
            key = f"{comida.nombre}:{comida.x}:{comida.y}"
            if key in comidas_tomadas:
                comida.tomada = True

        quests = s.get("quests", {})
        for qid, qdata in quests.items():
            if qid in self.quests:
                self.quests[qid].aceptada = qdata.get("aceptada", False)
                self.quests[qid].completada = qdata.get("completada", False)
                self.quests[qid].progreso = qdata.get("progreso", 0)

    def guardar(self):
        data = cargar_json(SAVE_FILE, {})
        data[self.jugador.nombre] = {
            "x": self.jugador.x,
            "y": self.jugador.y,
            "hp": self.jugador.hp,
            "nivel": self.jugador.nivel,
            "xp": self.jugador.xp,
            "aciertos": self.jugador.aciertos,
            "errores": self.jugador.errores,
            "puntos": self.jugador.puntos,
            "inventario": self.inventario,
            "animales_domesticados": [a.nombre for a in self.animales if a.domesticado],
            "comidas_tomadas": [f"{c.nombre}:{c.x}:{c.y}" for c in self.comidas if c.tomada],
            "quests": {
                qid: {
                    "aceptada": q.aceptada,
                    "completada": q.completada,
                    "progreso": q.progreso
                }
                for qid, q in self.quests.items()
            }
        }
        guardar_json(SAVE_FILE, data)

    # -------------------------
    # Colisiones
    # -------------------------
    def tile_actual(self, px, py):
        col = int(px // TILE)
        fila = int(py // TILE)

        if self.area == "mundo":
            if fila < 0 or fila >= MAPA_H or col < 0 or col >= MAPA_W:
                return "M"
            return self.mundo[fila][col]

        mapa = self.cuevas.get(self.cueva_actual)
        if mapa is None:
            return "#"
        if fila < 0 or fila >= CUEVA_H or col < 0 or col >= CUEVA_W:
            return "#"
        return mapa[fila][col]

    def rects_solidos_cercanos(self, rect):
        rects = []
        col_ini = max(0, rect.left // TILE - 2)
        col_fin = rect.right // TILE + 3
        fila_ini = max(0, rect.top // TILE - 2)
        fila_fin = rect.bottom // TILE + 3

        solidos = SOLIDOS_MUNDO if self.area == "mundo" else SOLIDOS_CUEVA
        max_w = MAPA_W if self.area == "mundo" else CUEVA_W
        max_h = MAPA_H if self.area == "mundo" else CUEVA_H

        for f in range(fila_ini, min(max_h, fila_fin)):
            for c in range(col_ini, min(max_w, col_fin)):
                ch = self.tile_actual(c*TILE, f*TILE)
                if ch in solidos:
                    rects.append(pygame.Rect(c*TILE, f*TILE, TILE, TILE))
        return rects

    def mover_jugador(self, dx, dy):
        if dx != 0:
            self.jugador.x += dx
            r = self.jugador.rect
            for s in self.rects_solidos_cercanos(r):
                if r.colliderect(s):
                    if dx > 0:
                        self.jugador.x = s.left - self.jugador.w
                    else:
                        self.jugador.x = s.right
                    r = self.jugador.rect

        if dy != 0:
            self.jugador.y += dy
            r = self.jugador.rect
            for s in self.rects_solidos_cercanos(r):
                if r.colliderect(s):
                    if dy > 0:
                        self.jugador.y = s.top - self.jugador.h
                    else:
                        self.jugador.y = s.bottom
                    r = self.jugador.rect

    # -------------------------
    # Interacción
    # -------------------------
    def interactuar(self):
        r = self.jugador.rect

        if self.area == "mundo":
            # NPC.
            for npc in self.npcs:
                if r.colliderect(npc.rect.inflate(45, 45)):
                    self.hablar_npc(npc)
                    return

            # Cuevas.
            for cueva in self.cuevas_entradas:
                if r.colliderect(cueva.rect.inflate(35, 35)):
                    self.entrar_cueva(cueva)
                    return

            # Objetos.
            for obj in self.objetos:
                if not obj.tomado and r.colliderect(obj.rect.inflate(28, 28)):
                    obj.tomado = True
                    self.avanzar_quest_por_tag(obj.quest_tag)
                    self.mensaje = "Recogiste un glifo de color."
                    self.guardar()
                    return

            # Comidas.
            for comida in self.comidas:
                if not comida.tomada and r.colliderect(comida.rect.inflate(35, 35)):
                    self.recoger_comida(comida)
                    return

            # Animales domesticables.
            for animal in self.animales:
                if r.colliderect(animal.rect.inflate(55, 55)):
                    self.domesticar_animal(animal)
                    return

            # Enemigos.
            for e in self.enemigos_mundo:
                if e.vivo and r.colliderect(e.rect.inflate(55, 55)):
                    self.iniciar_batalla(e)
                    return

        else:
            # Salida de cueva.
            if self.tile_actual(self.jugador.x + self.jugador.w/2, self.jugador.y + self.jugador.h/2) == "X":
                self.salir_cueva()
                return

            for e in self.enemigos_cueva:
                if e.vivo and r.colliderect(e.rect.inflate(55, 55)):
                    self.iniciar_batalla(e)
                    return

        self.mensaje = "No hay nada cerca para interactuar."

    def hablar_npc(self, npc):
        q = self.quests.get(npc.quest_id)
        if not q:
            return

        if not q.aceptada:
            q.aceptada = True
            self.dialogo_titulo = npc.nombre
            self.dialogo_actual = npc.dialogo + "\n\nMisión aceptada: " + q.nombre
        elif q.completada:
            self.dialogo_titulo = npc.nombre
            self.dialogo_actual = "Ya cumpliste esta misión. La memoria de la comunidad se fortalece."
        elif q.progreso >= q.objetivo:
            q.completada = True
            self.jugador.ganar_xp(q.recompensa)
            self.dialogo_titulo = npc.nombre
            self.dialogo_actual = f"Has completado: {q.nombre}. Recibes {q.recompensa} de experiencia."
        else:
            self.dialogo_titulo = npc.nombre
            self.dialogo_actual = f"{npc.dialogo}\n\nProgreso: {q.progreso}/{q.objetivo}"

        self.guardar()
        self.estado = "dialogo"

    def avanzar_quest_por_tag(self, tag):
        for q in self.quests.values():
            if q.tipo == tag and q.aceptada and not q.completada:
                q.progreso = min(q.objetivo, q.progreso + 1)

    def recoger_comida(self, comida):
        """Recolecta comida y recupera vida/energía."""
        comida.tomada = True
        self.inventario[comida.nombre] = self.inventario.get(comida.nombre, 0) + 1
        self.jugador.hp = min(self.jugador.hp_max, self.jugador.hp + comida.cura)
        self.jugador.energia = min(self.jugador.energia_max, self.jugador.energia + comida.energia)
        self.avanzar_quest_por_tag("recolectar_comida")
        self.mensaje = f"Recogiste {comida.nombre}: +{comida.cura} vida, +{comida.energia} energía."
        self.guardar()

    def domesticar_animal(self, animal):
        """Domestica un animal si el jugador interactúa cerca."""
        if not animal.domesticado:
            animal.domesticado = True
            animal.siguiendo = True
            self.companeros.append(animal)
            self.avanzar_quest_por_tag("domesticar_animal")
            self.dialogo_titulo = animal.nombre
            self.dialogo_actual = (
                f"{animal.dialogo}\n\n"
                f"{animal.nombre} ahora acompaña a Mekune. Habilidad: {animal.habilidad}."
            )
            self.guardar()
            self.estado = "dialogo"
        else:
            animal.siguiendo = not animal.siguiendo
            estado = "te sigue" if animal.siguiendo else "espera en el lugar"
            self.mensaje = f"{animal.nombre} {estado}."

    def aplicar_efectos_animales(self):
        """Efectos pasivos de animales domesticados."""
        for animal in self.animales:
            if animal.domesticado:
                animal.actualizar(self.jugador)

        # Conejo: recuperación lenta de energía.
        if any(a.domesticado and a.especie == "conejo" for a in self.animales):
            if random.random() < 0.01:
                self.jugador.energia = min(self.jugador.energia_max, self.jugador.energia + 1)

        # Gallina: pequeña probabilidad de encontrar alimento.
        if any(a.domesticado and a.especie == "gallina" for a in self.animales):
            if random.random() < 0.002:
                self.inventario["Maíz"] = self.inventario.get("Maíz", 0) + 1
                self.mensaje = "K'äni encontró un poco de maíz."

    def entrar_cueva(self, entrada):
        q = self.quests.get(entrada.requerida_quest) if entrada.requerida_quest else None
        if q and not q.aceptada:
            self.mensaje = "Una fuerza antigua bloquea la entrada. Primero acepta la misión correspondiente."
            return

        self.area = "cueva"
        self.cueva_actual = entrada.cueva_id
        self.cueva_salida = (entrada.x, entrada.y + 60)

        if entrada.cueva_id not in self.cuevas:
            self.cuevas[entrada.cueva_id] = self.generar_cueva(entrada.cueva_id)

        self.jugador.x = 8 * TILE
        self.jugador.y = 28 * TILE

        self.enemigos_cueva = [
            Enemigo(
                f"Guardián de {entrada.nombre}",
                46*TILE,
                28*TILE,
                "Números" if entrada.cueva_id == "taxhimay" else "Animales" if entrada.cueva_id == "monte" else "Vocabulario general",
                "Medio" if entrada.cueva_id == "taxhimay" else "Difícil" if entrada.cueva_id == "monte" else "Extremo",
                140 if entrada.cueva_id != "templo" else 240,
                20 if entrada.cueva_id != "templo" else 36,
                MORADO,
                f"guardian_cueva_{entrada.cueva_id}.png",
                "cueva_taxhimay" if entrada.cueva_id == "taxhimay" else "derrotar_animales" if entrada.cueva_id == "monte" else "jefe_final",
                jefe=True
            )
        ]

        self.mensaje = f"Entraste a {entrada.nombre}."
        self.estado = "cueva"

    def salir_cueva(self):
        self.area = "mundo"
        self.jugador.x, self.jugador.y = self.cueva_salida
        self.estado = "mundo"
        self.mensaje = "Saliste de la cueva."

    # -------------------------
    # Batalla
    # -------------------------
    def seleccionar_pregunta(self, categoria, dificultad):
        candidatas = [
            p for p in self.preguntas
            if p.categoria == categoria and p.dificultad == dificultad and p.id not in self.preguntas_usadas
        ]
        if not candidatas:
            candidatas = [p for p in self.preguntas if p.categoria == categoria and p.dificultad == dificultad]

        if not candidatas:
            return Pregunta("demo", "¿Qué significa “dehe” en español?", ["agua","casa","fuego","sol"], "agua", "dehe significa agua.", categoria, dificultad)

        p = random.choice(candidatas)
        self.preguntas_usadas.add(p.id)
        p.opciones = list(p.opciones)
        random.shuffle(p.opciones)
        return p

    def iniciar_batalla(self, enemigo):
        self.enemigo_actual = enemigo
        self.pregunta_actual = self.seleccionar_pregunta(enemigo.categoria, enemigo.dificultad)
        self.dialogo_actual = enemigo.dialogo_intro
        self.anim_golpe = 0
        self.anim_objetivo = ""
        self.estado = "batalla"

    def responder_batalla(self, opcion):
        e = self.enemigo_actual
        if not e or not self.pregunta_actual:
            return

        correcta = opcion == self.pregunta_actual.correcta

        if correcta:
            self.jugador.aciertos += 1
            dano = 35 + self.jugador.nivel * 5
            if any(a.domesticado and a.especie == "perro" for a in self.animales):
                dano += 8
            e.hp -= dano
            self.anim_golpe = 20
            self.anim_objetivo = "enemigo"
            self.dialogo_actual = f"La palabra abre camino. Correcto: {self.pregunta_actual.correcta}."

            if e.hp <= 0:
                e.vivo = False
                self.jugador.ganar_xp(80 if not e.jefe else 180)
                self.avanzar_quest_por_tag(e.quest_tag)
                if e.quest_tag == "jefe_final":
                    self.avanzar_quest_por_tag("jefe_final")
                if e.quest_tag == "cueva_taxhimay":
                    self.avanzar_quest_por_tag("cueva_taxhimay")
                self.dialogo_titulo = e.nombre
                self.dialogo_actual = e.dialogo_derrota
                self.guardar()
                self.estado = "dialogo"
                return
        else:
            self.jugador.errores += 1
            danio_recibido = e.danio
            if any(a.domesticado and a.especie == "caballo" for a in self.animales):
                danio_recibido = max(1, danio_recibido - 5)
            self.jugador.hp -= danio_recibido
            self.anim_golpe = 20
            self.anim_objetivo = "mekune"
            self.dialogo_actual = f"Una palabra olvidada duele. La respuesta era: {self.pregunta_actual.correcta}."
            if e.dificultad.lower() == "extremo":
                self.jugador.hp = 0

            if self.jugador.hp <= 0:
                self.guardar()
                self.estado = "derrota"
                return

        self.pregunta_actual = self.seleccionar_pregunta(e.categoria, e.dificultad)

    # -------------------------
    # Eventos
    # -------------------------
    def manejar_eventos(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.guardar()
                self.ejecutando = False

            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    if self.estado in ("mundo", "mapa_grande"):
                        self.guardar()
                        self.ejecutando = False
                    elif self.estado in ("cueva", "quest_log"):
                        self.estado = "mundo" if self.area == "mundo" else "cueva"
                    elif self.estado in ("batalla", "dialogo", "derrota"):
                        self.estado = "mundo" if self.area == "mundo" else "cueva"

                if self.estado in ("mundo", "cueva"):
                    if ev.key == pygame.K_e:
                        self.interactuar()
                    elif ev.key == pygame.K_m:
                        self.estado = "mapa_grande"
                    elif ev.key == pygame.K_q:
                        self.estado = "quest_log"

                elif self.estado == "batalla":
                    if ev.key in (pygame.K_1, pygame.K_KP1):
                        self.responder_indice(0)
                    elif ev.key in (pygame.K_2, pygame.K_KP2):
                        self.responder_indice(1)
                    elif ev.key in (pygame.K_3, pygame.K_KP3):
                        self.responder_indice(2)
                    elif ev.key in (pygame.K_4, pygame.K_KP4):
                        self.responder_indice(3)

                elif self.estado == "dialogo":
                    if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                        # Si completó jefe final, revisa victoria.
                        if self.quests["q_templo"].completada:
                            self.estado = "victoria"
                        else:
                            self.estado = "mundo" if self.area == "mundo" else "cueva"

                elif self.estado == "victoria":
                    if ev.key == pygame.K_RETURN:
                        self.estado = "mundo"

            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if self.estado == "batalla":
                    mx, my = pygame.mouse.get_pos()
                    for i, rect in enumerate(self.rects_opciones):
                        if rect.collidepoint(mx, my):
                            self.responder_indice(i)

    def responder_indice(self, i):
        if self.pregunta_actual and 0 <= i < len(self.pregunta_actual.opciones):
            self.responder_batalla(self.pregunta_actual.opciones[i])

    # -------------------------
    # Actualización
    # -------------------------
    def actualizar(self):
        if self.estado in ("mundo", "cueva"):
            teclas = pygame.key.get_pressed()
            dx = dy = 0

            if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
                dx -= VELOCIDAD
                self.jugador.dir = "izquierda"
            if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
                dx += VELOCIDAD
                self.jugador.dir = "derecha"
            if teclas[pygame.K_w] or teclas[pygame.K_UP]:
                dy -= VELOCIDAD
                self.jugador.dir = "arriba"
            if teclas[pygame.K_s] or teclas[pygame.K_DOWN]:
                dy += VELOCIDAD
                self.jugador.dir = "abajo"

            self.mover_jugador(dx, 0)
            self.mover_jugador(0, dy)
            self.aplicar_efectos_animales()
            self.actualizar_camara()

            # Auto batalla si toca enemigo.
            enemigos = self.enemigos_mundo if self.area == "mundo" else self.enemigos_cueva
            for e in enemigos:
                if e.vivo:
                    e.actualizar()
                    if self.jugador.rect.colliderect(e.rect):
                        self.iniciar_batalla(e)
                        break

        if self.anim_golpe > 0:
            self.anim_golpe -= 1

    def actualizar_camara(self):
        max_w = MUNDO_W if self.area == "mundo" else CUEVA_W * TILE
        max_h = MUNDO_H if self.area == "mundo" else CUEVA_H * TILE

        self.cam_x = max(0, min(int(self.jugador.x - ANCHO/2), max_w - ANCHO))
        self.cam_y = max(0, min(int(self.jugador.y - ALTO/2), max_h - ALTO))

    # -------------------------
    # Dibujo
    # -------------------------
    def dibujar(self):
        if self.estado in ("mundo", "cueva"):
            self.dibujar_area()
        elif self.estado == "batalla":
            self.dibujar_batalla()
        elif self.estado == "dialogo":
            self.dibujar_area()
            self.dibujar_dialogo()
        elif self.estado == "mapa_grande":
            self.dibujar_mapa_grande()
        elif self.estado == "quest_log":
            self.dibujar_area()
            self.dibujar_quest_log()
        elif self.estado == "derrota":
            self.dibujar_derrota()
        elif self.estado == "victoria":
            self.dibujar_victoria()

        pygame.display.flip()

    def dibujar_area(self):
        if self.area == "mundo":
            self.dibujar_mundo()
        else:
            self.dibujar_cueva()

        self.dibujar_entidades()
        self.dibujar_hud()

    def color_tile(self, ch):
        return {
            ".": PASTO,
            "=": (158, 111, 61),
            "S": ARENA,
            "~": AGUA,
            "^": BOSQUE,
            "M": PIEDRA,
            "T": MORADO_OSCURO,
            "#": (70, 60, 70),
            "X": VERDE,
        }.get(ch, PASTO)

    def dibujar_mundo(self):
        self.pantalla.fill((20, 45, 60))
        col_ini = max(0, self.cam_x // TILE - 1)
        col_fin = min(MAPA_W, (self.cam_x + ANCHO) // TILE + 2)
        fila_ini = max(0, self.cam_y // TILE - 1)
        fila_fin = min(MAPA_H, (self.cam_y + ALTO) // TILE + 2)

        for f in range(fila_ini, fila_fin):
            linea = self.mundo[f]
            for c in range(col_ini, col_fin):
                ch = linea[c]
                x = c*TILE - self.cam_x
                y = f*TILE - self.cam_y
                pygame.draw.rect(self.pantalla, self.color_tile(ch), (x, y, TILE, TILE))
                if ch in ("^", "M", "T"):
                    pygame.draw.rect(self.pantalla, NEGRO, (x, y, TILE, TILE), 1)

    def dibujar_cueva(self):
        self.pantalla.fill((20, 16, 25))
        mapa = self.cuevas.get(self.cueva_actual, [])
        col_ini = max(0, self.cam_x // TILE - 1)
        col_fin = min(CUEVA_W, (self.cam_x + ANCHO) // TILE + 2)
        fila_ini = max(0, self.cam_y // TILE - 1)
        fila_fin = min(CUEVA_H, (self.cam_y + ALTO) // TILE + 2)

        for f in range(fila_ini, fila_fin):
            for c in range(col_ini, col_fin):
                ch = mapa[f][c]
                x = c*TILE - self.cam_x
                y = f*TILE - self.cam_y
                color = CUEVA if ch == "." else PIEDRA if ch == "#" else VERDE
                pygame.draw.rect(self.pantalla, color, (x, y, TILE, TILE))
                pygame.draw.rect(self.pantalla, NEGRO, (x, y, TILE, TILE), 1)

    def dibujar_entidades(self):
        # Cuevas y objetos/NPC sólo en mundo.
        if self.area == "mundo":
            for cueva in self.cuevas_entradas:
                r = pygame.Rect(cueva.x - self.cam_x, cueva.y - self.cam_y, cueva.w, cueva.h)
                self.pantalla.blit(self.texturas["cueva"], r)
                dibujar_texto(self.pantalla, "Cueva", self.fuente_mini, BLANCO, r.centerx, r.top - 14, centro=True)

            for obj in self.objetos:
                if not obj.tomado:
                    pygame.draw.circle(self.pantalla, AMARILLO, (obj.rect.centerx - self.cam_x, obj.rect.centery - self.cam_y), 12)
                    pygame.draw.circle(self.pantalla, BLANCO, (obj.rect.centerx - self.cam_x, obj.rect.centery - self.cam_y), 12, 2)

            for comida in self.comidas:
                if not comida.tomada:
                    r = pygame.Rect(comida.rect.x - self.cam_x, comida.rect.y - self.cam_y, comida.rect.w, comida.rect.h)
                    clave = comida.nombre.lower().replace("í", "i")
                    tex = self.texturas.get(clave, self.texturas["comida"])
                    self.pantalla.blit(tex, r)
                    pygame.draw.circle(self.pantalla, BLANCO, r.center, 15, 2)

            for animal in self.animales:
                r = pygame.Rect(animal.rect.x - self.cam_x, animal.rect.y - self.cam_y, animal.rect.w, animal.rect.h)
                tex = self.texturas.get(animal.especie, self.texturas["perro"])
                self.pantalla.blit(tex, r)
                pygame.draw.rect(self.pantalla, VERDE if animal.domesticado else animal.color, r, 2)
                if animal.domesticado:
                    dibujar_texto(self.pantalla, "♥", self.fuente_chica, VERDE, r.centerx, r.top - 10, centro=True)

            for npc in self.npcs:
                r = pygame.Rect(npc.x - self.cam_x, npc.y - self.cam_y, npc.w, npc.h)
                self.pantalla.blit(self.texturas["npc"], r)
                dibujar_texto(self.pantalla, "!", self.fuente, AMARILLO, r.centerx, r.top - 12, centro=True)

        enemigos = self.enemigos_mundo if self.area == "mundo" else self.enemigos_cueva
        for e in enemigos:
            if e.vivo:
                r = pygame.Rect(e.x - self.cam_x, e.y - self.cam_y, e.w, e.h)
                tex = self.texturas["jefe"] if e.jefe else self.texturas["enemigo"]
                self.pantalla.blit(tex, r)
                pygame.draw.rect(self.pantalla, e.color, r, 2)
                pygame.draw.rect(self.pantalla, ROJO, (r.x, r.y - 8, r.w, 5))
                pygame.draw.rect(self.pantalla, VERDE, (r.x, r.y - 8, int(r.w * e.hp / e.hp_max), 5))

        jr = pygame.Rect(self.jugador.x - self.cam_x, self.jugador.y - self.cam_y, self.jugador.w, self.jugador.h)
        self.pantalla.blit(self.texturas["mekune"], (jr.x - 4, jr.y - 5))
        pygame.draw.rect(self.pantalla, AMARILLO, jr, 2)

    def dibujar_hud(self):
        panel = pygame.Rect(18, 16, 1164, 92)
        pygame.draw.rect(self.pantalla, (36,25,55), panel, border_radius=14)
        pygame.draw.rect(self.pantalla, MORADO, panel, 2, border_radius=14)

        lugar = "Mundo abierto de Villa del Carbón" if self.area == "mundo" else f"Cueva: {self.cueva_actual}"
        dibujar_texto(self.pantalla, lugar, self.fuente, BLANCO, 36, 28)
        dibujar_texto(self.pantalla, self.mensaje, self.fuente_chica, TEXTO_SEC, 36, 58)
        dibujar_texto(self.pantalla, "WASD/Flechas mover | E interactuar | M mapa | Q misiones | ESC salir", self.fuente_chica, AMARILLO, 36, 82)

        pygame.draw.rect(self.pantalla, ROJO, (835, 34, 230, 16), border_radius=8)
        hp_w = int(230 * max(0, self.jugador.hp) / self.jugador.hp_max)
        pygame.draw.rect(self.pantalla, VERDE, (835, 34, hp_w, 16), border_radius=8)
        dibujar_texto(self.pantalla, f"HP {self.jugador.hp}/{self.jugador.hp_max}", self.fuente_chica, BLANCO, 1075, 30)

        dibujar_texto(self.pantalla, f"Nivel {self.jugador.nivel} | XP {self.jugador.xp} | Aciertos {self.jugador.aciertos} | Errores {self.jugador.errores}", self.fuente_chica, BLANCO, 835, 62)
        comp = ", ".join(a.nombre for a in self.animales if a.domesticado) or "sin compañeros"
        comidas = sum(self.inventario.values())
        dibujar_texto(self.pantalla, f"Comida: {comidas} | Compañeros: {comp[:26]}", self.fuente_mini, TEXTO_SEC, 835, 84)
        self.dibujar_minimapa()

    def dibujar_minimapa(self):
        x0, y0, w, h = 1010, 120, 160, 105
        pygame.draw.rect(self.pantalla, (20,20,30), (x0, y0, w, h))
        pygame.draw.rect(self.pantalla, MORADO, (x0, y0, w, h), 2)

        if self.area == "mundo":
            px = x0 + int((self.jugador.x / MUNDO_W) * w)
            py = y0 + int((self.jugador.y / MUNDO_H) * h)
        else:
            px = x0 + int((self.jugador.x / (CUEVA_W*TILE)) * w)
            py = y0 + int((self.jugador.y / (CUEVA_H*TILE)) * h)

        pygame.draw.circle(self.pantalla, AMARILLO, (px, py), 4)

    def dibujar_batalla(self):
        self.pantalla.fill((28, 20, 50))
        pygame.draw.rect(self.pantalla, (45, 80, 70), (0, 380, ANCHO, 340))

        e = self.enemigo_actual
        if not e:
            return

        mx = 240 + (18 if self.anim_objetivo == "mekune" and self.anim_golpe % 4 < 2 else 0)
        ex = 860 + (18 if self.anim_objetivo == "enemigo" and self.anim_golpe % 4 < 2 else 0)

        self.pantalla.blit(self.texturas["mekune_batalla"], (mx, 270))
        etex = self.texturas["jefe"] if e.jefe else self.texturas["enemigo"]
        etex = pygame.transform.smoothscale(etex, (180 if e.jefe else 140, 180 if e.jefe else 140))
        self.pantalla.blit(etex, (ex, 300))

        if self.anim_golpe > 0:
            if self.anim_objetivo == "enemigo":
                pygame.draw.circle(self.pantalla, AMARILLO, (ex + 70, 360), 45, 5)
                dibujar_texto(self.pantalla, "¡GOLPE!", self.fuente_titulo, AMARILLO, ex + 70, 245, centro=True)
            elif self.anim_objetivo == "mekune":
                pygame.draw.circle(self.pantalla, ROJO, (mx + 70, 360), 45, 5)
                dibujar_texto(self.pantalla, "¡DAÑO!", self.fuente_titulo, ROJO, mx + 70, 245, centro=True)

        panel = pygame.Rect(60, 25, 1080, 135)
        pygame.draw.rect(self.pantalla, (36,25,55), panel, border_radius=16)
        pygame.draw.rect(self.pantalla, MORADO, panel, 2, border_radius=16)
        dibujar_texto(self.pantalla, e.nombre, self.fuente_titulo, AMARILLO, 85, 42)

        for i, linea in enumerate(ajustar_texto(self.dialogo_actual or e.dialogo_intro, self.fuente_chica, 930)):
            dibujar_texto(self.pantalla, linea, self.fuente_chica, TEXTO_SEC, 85, 86 + i*19)

        pygame.draw.rect(self.pantalla, ROJO, (820, 48, 250, 14), border_radius=7)
        pygame.draw.rect(self.pantalla, VERDE, (820, 48, int(250 * max(0,e.hp)/e.hp_max), 14), border_radius=7)
        dibujar_texto(self.pantalla, f"Enemigo {max(0,e.hp)}/{e.hp_max}", self.fuente_mini, BLANCO, 820, 66)

        pygame.draw.rect(self.pantalla, ROJO, (820, 92, 250, 14), border_radius=7)
        pygame.draw.rect(self.pantalla, VERDE, (820, 92, int(250 * max(0,self.jugador.hp)/self.jugador.hp_max), 14), border_radius=7)
        dibujar_texto(self.pantalla, f"Mekune {max(0,self.jugador.hp)}/{self.jugador.hp_max}", self.fuente_mini, BLANCO, 820, 110)

        # Pregunta
        ppanel = pygame.Rect(85, 500, 1030, 185)
        pygame.draw.rect(self.pantalla, (45,30,70), ppanel, border_radius=18)
        pygame.draw.rect(self.pantalla, MORADO, ppanel, 2, border_radius=18)

        y = 515
        for linea in ajustar_texto(self.pregunta_actual.pregunta, self.fuente_mediana, 960):
            dibujar_texto(self.pantalla, linea, self.fuente_mediana, BLANCO, 105, y)
            y += 26

        self.rects_opciones = []
        mxp, myp = pygame.mouse.get_pos()
        for i, opcion in enumerate(self.pregunta_actual.opciones[:4]):
            x = 105 + (i % 2) * 500
            y = 575 + (i // 2) * 50
            rect = pygame.Rect(x, y, 455, 40)
            self.rects_opciones.append(rect)
            color = MORADO if rect.collidepoint(mxp, myp) else TARJETA
            pygame.draw.rect(self.pantalla, color, rect, border_radius=10)
            pygame.draw.rect(self.pantalla, BLANCO, rect, 2, border_radius=10)
            dibujar_texto(self.pantalla, f"{i+1}) {opcion}", self.fuente_chica, BLANCO, x+12, y+11)

    def dibujar_dialogo(self):
        panel = pygame.Rect(120, 500, 960, 170)
        pygame.draw.rect(self.pantalla, BLANCO, panel, border_radius=18)
        pygame.draw.rect(self.pantalla, MORADO, panel, 3, border_radius=18)

        titulo = self.dialogo_titulo or "Diálogo"
        dibujar_texto(self.pantalla, titulo, self.fuente_mediana, MORADO, 150, 520)

        y = 550
        for linea in ajustar_texto(self.dialogo_actual, self.fuente_chica, 870):
            dibujar_texto(self.pantalla, linea, self.fuente_chica, NEGRO, 150, y)
            y += 20

        dibujar_texto(self.pantalla, "ENTER / ESPACIO para continuar", self.fuente_mini, MORADO, 150, 642)

    def dibujar_quest_log(self):
        overlay = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        overlay.fill((0,0,0,165))
        self.pantalla.blit(overlay, (0,0))

        panel = pygame.Rect(120, 80, 960, 560)
        pygame.draw.rect(self.pantalla, (36,25,55), panel, border_radius=18)
        pygame.draw.rect(self.pantalla, MORADO, panel, 3, border_radius=18)

        dibujar_texto(self.pantalla, "Misiones", self.fuente_titulo, AMARILLO, ANCHO//2, 120, centro=True)

        y = 170
        for q in self.quests.values():
            estado = "Completada" if q.completada else "Activa" if q.aceptada else "No aceptada"
            color = VERDE if q.completada else AMARILLO if q.aceptada else TEXTO_SEC
            dibujar_texto(self.pantalla, f"{q.nombre} [{estado}]", self.fuente_mediana, color, 160, y)
            dibujar_texto(self.pantalla, f"{q.descripcion}  Progreso: {q.progreso}/{q.objetivo}", self.fuente_chica, TEXTO_SEC, 175, y+26)
            y += 72

        dibujar_texto(self.pantalla, "ESC para volver", self.fuente_chica, BLANCO, ANCHO//2, 610, centro=True)

    def dibujar_mapa_grande(self):
        self.pantalla.fill((20,20,30))
        dibujar_texto(self.pantalla, "Mapa general de Villa del Carbón", self.fuente_titulo, AMARILLO, ANCHO//2, 40, centro=True)

        x0, y0, w, h = 80, 90, 1040, 560
        pygame.draw.rect(self.pantalla, (30,45,40), (x0,y0,w,h))
        pygame.draw.rect(self.pantalla, MORADO, (x0,y0,w,h), 3)

        # Mini render del mundo por muestreo.
        paso_x = max(1, MAPA_W // 120)
        paso_y = max(1, MAPA_H // 70)
        for yy in range(0, MAPA_H, paso_y):
            for xx in range(0, MAPA_W, paso_x):
                ch = self.mundo[yy][xx]
                color = self.color_tile(ch)
                px = x0 + int(xx / MAPA_W * w)
                py = y0 + int(yy / MAPA_H * h)
                pygame.draw.rect(self.pantalla, color, (px, py, 5, 5))

        px = x0 + int(self.jugador.x / MUNDO_W * w)
        py = y0 + int(self.jugador.y / MUNDO_H * h)
        pygame.draw.circle(self.pantalla, AMARILLO, (px, py), 8)

        dibujar_texto(self.pantalla, "ESC para volver", self.fuente_chica, BLANCO, ANCHO//2, 670, centro=True)

    def dibujar_derrota(self):
        self.pantalla.fill(FONDO)
        dibujar_texto(self.pantalla, "Mekune cayó en combate", self.fuente_titulo, ROJO, ANCHO//2, 240, centro=True)
        dibujar_texto(self.pantalla, "La memoria puede volver a intentarse.", self.fuente, BLANCO, ANCHO//2, 300, centro=True)
        dibujar_texto(self.pantalla, "ESC para volver", self.fuente_mediana, TEXTO_SEC, ANCHO//2, 360, centro=True)

    def dibujar_victoria(self):
        self.pantalla.fill(FONDO)
        dibujar_texto(self.pantalla, "¡Mundo abierto completado!", self.fuente_titulo, AMARILLO, ANCHO//2, 220, centro=True)
        dibujar_texto(self.pantalla, "Mekune defendió la memoria, el territorio y la palabra.", self.fuente, BLANCO, ANCHO//2, 285, centro=True)
        dibujar_texto(self.pantalla, f"Aciertos: {self.jugador.aciertos} | Errores: {self.jugador.errores} | Puntos: {self.jugador.puntos}", self.fuente_mediana, VERDE, ANCHO//2, 340, centro=True)
        dibujar_texto(self.pantalla, "ENTER para continuar", self.fuente_chica, TEXTO_SEC, ANCHO//2, 400, centro=True)

    # -------------------------
    # Loop
    # -------------------------
    def ejecutar(self):
        while self.ejecutando:
            self.reloj.tick(FPS)
            self.manejar_eventos()
            self.actualizar()
            self.dibujar()

        pygame.display.quit()
        pygame.quit()


def lanzar_rpg(nombre_jugador="Jugador"):
    juego = RPGMekuneMundoAbierto(nombre_jugador)
    juego.ejecutar()


if __name__ == "__main__":
    lanzar_rpg("Jugador")
