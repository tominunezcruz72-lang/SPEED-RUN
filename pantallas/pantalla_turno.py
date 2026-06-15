# -*- coding: utf-8 -*-
"""Pantalla de turno de competencia."""

import tkinter as tk

from componentes_ui import encabezado, pagina, titulo, subtitulo, boton_principal
from configuracion import FONDO

class PantallaTurno(tk.Frame):
    def __init__(self, master, estado):
        super().__init__(master)

        encabezado(self, "turno")
        cont = pagina(self)

        nombre = estado.jugador_1 if estado.turno_actual == 1 else estado.jugador_2

        titulo(cont, f"Turno de {nombre}").pack(pady=(120, 10))
        subtitulo(cont, "Cuando esté listo, inicia su ronda.").pack(pady=(0, 25))
        boton_principal(cont, "Comenzar turno", master.mostrar_pregunta).pack()
