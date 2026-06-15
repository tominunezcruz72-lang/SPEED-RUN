# -*- coding: utf-8 -*-
"""Minijuego Memorama Ñötho para integrarse con Ñötho Digital.

Este archivo se ejecuta desde Tkinter mediante la función lanzar_memorama_notho().
Usa Pygame para mostrar un memorama donde el usuario debe unir palabra en ñötho
con su significado en español.
"""

import os
import sys
import random
from pathlib import Path

import pygame


BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"


def lanzar_memorama_notho(nombre_jugador="Jugador"):
    """Abre el minijuego Memorama Ñötho en una ventana de Pygame."""

    pygame.init()
    pygame.mixer.init()

    ANCHO, ALTO = 1000, 700
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Ñötho Digital - Memorama")

    reloj = pygame.time.Clock()
    FPS = 60

    # Colores basados en el estilo del proyecto Ñötho Digital
    FONDO = (34, 21, 62)
    TARJETA = (100, 56, 151)
    MORADO = (143, 34, 255)
    MORADO_OSCURO = (81, 36, 124)
    BLANCO = (255, 255, 255)
    TEXTO_SEC = (222, 206, 238)
    AMARILLO = (242, 194, 48)
    VERDE = (3, 200, 121)
    ROJO = (234, 81, 105)
    AZUL = (40, 101, 246)
    NEGRO_TEXTO = (36, 32, 44)

    fuente_titulo = pygame.font.SysFont("Arial", 42, bold=True)
    fuente_normal = pygame.font.SysFont("Arial", 24, bold=True)
    fuente_pequena = pygame.font.SysFont("Arial", 18, bold=True)
    fuente_carta = pygame.font.SysFont("Arial", 17, bold=True)

    # Pares palabra ñötho/español. Cada par comparte ID.
    # Las imágenes se usan para reforzar visualmente la asociación.
    vocabulario = [
        (1, "Min'yo", "ñötho", "coyote.png"), (1, "Coyote", "español", "coyote.png"),
        (2, "Z'u'u", "ñötho", "colibri.png"), (2, "Colibrí", "español", "colibri.png"),
        (3, "B'ada", "ñötho", "caballo.png"), (3, "Caballo", "español", "caballo.png"),
        (4, "Sat'i", "ñötho", "raton.png"), (4, "Ratón", "español", "raton.png"),
        (5, "Xorga", "ñötho", "aguila.png"), (5, "Águila", "español", "aguila.png"),
        (6, "Yo", "ñötho", "perro.png"), (6, "Perro", "español", "perro.png"),
        (7, "Mici", "ñötho", "gato.png"), (7, "Gato", "español", "gato.png"),
        (8, "Doni", "ñötho", "flor.png"), (8, "Flor", "español", "flor.png"),
    ]

    # Música opcional
    volumen = 35
    musica = ASSETS_DIR / "musica.mp3"
    if musica.exists():
        try:
            pygame.mixer.music.load(str(musica))
            pygame.mixer.music.set_volume(volumen / 100)
            pygame.mixer.music.play(-1)
        except pygame.error:
            pass

    imagenes = {}

    def cargar_imagenes():
        for _, _, _, archivo in vocabulario:
            if archivo in imagenes:
                continue
            ruta = ASSETS_DIR / archivo
            if ruta.exists():
                try:
                    img = pygame.image.load(str(ruta)).convert_alpha()
                    imagenes[archivo] = pygame.transform.smoothscale(img, (72, 72))
                except pygame.error:
                    imagenes[archivo] = None
            else:
                imagenes[archivo] = None

    cargar_imagenes()

    def texto(txt, fuente, color, x, y, centro=True):
        sup = fuente.render(str(txt), True, color)
        rect = sup.get_rect()
        if centro:
            rect.center = (x, y)
        else:
            rect.topleft = (x, y)
        pantalla.blit(sup, rect)
        return rect

    def boton(txt, rect, base, hover, clic, pos):
        encima = rect.collidepoint(pos)
        pygame.draw.rect(pantalla, hover if encima else base, rect, border_radius=12)
        texto(txt, fuente_pequena, BLANCO, rect.centerx, rect.centery)
        return encima and clic

    class Carta:
        def __init__(self, datos, x, y):
            self.id_pareja, self.texto, self.tipo, self.archivo = datos
            self.rect = pygame.Rect(x, y, 112, 122)
            self.mostrada = False
            self.encontrada = False

        def dibujar(self):
            if self.encontrada:
                color_fondo = VERDE
            elif self.mostrada:
                color_fondo = BLANCO
            else:
                color_fondo = MORADO

            pygame.draw.rect(pantalla, color_fondo, self.rect, border_radius=12)
            pygame.draw.rect(pantalla, (128, 85, 176), self.rect, 3, border_radius=12)

            if self.mostrada or self.encontrada:
                img = imagenes.get(self.archivo)
                if img:
                    img_rect = img.get_rect(center=(self.rect.centerx, self.rect.top + 42))
                    pantalla.blit(img, img_rect)
                color_txt = AZUL if self.tipo == "ñötho" else NEGRO_TEXTO
                texto(self.texto, fuente_carta, color_txt, self.rect.centerx, self.rect.bottom - 22)
            else:
                texto("?", fuente_titulo, BLANCO, self.rect.centerx, self.rect.centery)

    cartas = []
    cartas_volteadas = []
    parejas_encontradas = []
    esperando_vuelta = False
    tiempo_espera = 0
    intentos = 0
    inicio_tiempo = pygame.time.get_ticks()
    estado = "menu"

    def iniciar_partida():
        nonlocal cartas, cartas_volteadas, parejas_encontradas, esperando_vuelta
        nonlocal tiempo_espera, intentos, inicio_tiempo, estado

        cartas_volteadas = []
        parejas_encontradas = []
        esperando_vuelta = False
        tiempo_espera = 0
        intentos = 0
        inicio_tiempo = pygame.time.get_ticks()

        lista = vocabulario.copy()
        random.shuffle(lista)
        cartas = []

        columnas = 4
        x_inicio = 210
        y_inicio = 145
        margen_x = 145
        margen_y = 135

        for i, datos in enumerate(lista):
            fila = i // columnas
            col = i % columnas
            x = x_inicio + col * margen_x
            y = y_inicio + fila * margen_y
            cartas.append(Carta(datos, x, y))

        estado = "juego"

    def segundos():
        return (pygame.time.get_ticks() - inicio_tiempo) // 1000

    ejecutar = True

    while ejecutar:
        reloj.tick(FPS)
        pantalla.fill(FONDO)

        pos = pygame.mouse.get_pos()
        clic = False

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutar = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    ejecutar = False
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                clic = True

        if esperando_vuelta and pygame.time.get_ticks() - tiempo_espera > 900:
            for idx in cartas_volteadas:
                cartas[idx].mostrada = False
            cartas_volteadas = []
            esperando_vuelta = False

        # Encabezado
        pygame.draw.rect(pantalla, MORADO, (0, 0, ANCHO, 58))
        texto("Ñötho Digital  |  /minijuegos/memorama", fuente_pequena, BLANCO, 24, 18, centro=False)
        texto("ESC = salir", fuente_pequena, BLANCO, ANCHO - 90, 30)

        if estado == "menu":
            texto("Memorama Ñötho", fuente_titulo, BLANCO, ANCHO // 2, 150)
            texto(f"Jugador: {nombre_jugador}", fuente_normal, TEXTO_SEC, ANCHO // 2, 205)
            texto("Une cada palabra en ñötho con su significado en español.", fuente_pequena, TEXTO_SEC, ANCHO // 2, 250)

            btn_jugar = pygame.Rect(ANCHO // 2 - 120, 315, 240, 55)
            btn_salir = pygame.Rect(ANCHO // 2 - 120, 390, 240, 55)

            if boton("JUGAR", btn_jugar, MORADO, AZUL, clic, pos):
                iniciar_partida()

            if boton("VOLVER", btn_salir, MORADO_OSCURO, ROJO, clic, pos):
                ejecutar = False

        elif estado == "juego":
            tiempo_actual = segundos()

            texto(f"Jugador: {nombre_jugador}", fuente_pequena, TEXTO_SEC, 60, 88, centro=False)
            texto(f"Intentos: {intentos}", fuente_pequena, AMARILLO, 60, 118, centro=False)
            texto(f"Tiempo: {tiempo_actual} s", fuente_pequena, AMARILLO, ANCHO - 180, 88, centro=False)
            texto("Encuentra las parejas: ñötho ↔ español", fuente_normal, BLANCO, ANCHO // 2, 100)

            for i, carta in enumerate(cartas):
                carta.dibujar()

                if (
                    clic
                    and carta.rect.collidepoint(pos)
                    and not carta.mostrada
                    and not carta.encontrada
                    and not esperando_vuelta
                ):
                    carta.mostrada = True
                    cartas_volteadas.append(i)

                    if len(cartas_volteadas) == 2:
                        intentos += 1
                        c1 = cartas[cartas_volteadas[0]]
                        c2 = cartas[cartas_volteadas[1]]

                        if c1.id_pareja == c2.id_pareja and c1.tipo != c2.tipo:
                            c1.encontrada = True
                            c2.encontrada = True
                            parejas_encontradas.append(c1.id_pareja)
                            cartas_volteadas = []

                            if len(parejas_encontradas) == len(vocabulario) // 2:
                                estado = "ganar"
                        else:
                            esperando_vuelta = True
                            tiempo_espera = pygame.time.get_ticks()

            btn_volver = pygame.Rect(30, ALTO - 62, 145, 42)
            if boton("VOLVER", btn_volver, MORADO_OSCURO, ROJO, clic, pos):
                ejecutar = False

        elif estado == "ganar":
            tiempo_final = segundos()
            texto("¡Felicidades!", fuente_titulo, AMARILLO, ANCHO // 2, 170)
            texto("Completaste el Memorama Ñötho", fuente_normal, BLANCO, ANCHO // 2, 235)
            texto(f"Intentos: {intentos}", fuente_normal, TEXTO_SEC, ANCHO // 2, 300)
            texto(f"Tiempo: {tiempo_final} segundos", fuente_normal, TEXTO_SEC, ANCHO // 2, 340)

            btn_reintentar = pygame.Rect(ANCHO // 2 - 250, 430, 220, 52)
            btn_volver = pygame.Rect(ANCHO // 2 + 30, 430, 220, 52)

            if boton("JUGAR OTRA VEZ", btn_reintentar, MORADO, AZUL, clic, pos):
                iniciar_partida()

            if boton("VOLVER", btn_volver, MORADO_OSCURO, ROJO, clic, pos):
                ejecutar = False

        pygame.display.flip()

    try:
        pygame.mixer.music.stop()
    except pygame.error:
        pass
    pygame.quit()
