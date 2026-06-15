# -*- coding: utf-8 -*-
"""Pantalla de registro para competencia local."""

import tkinter as tk
from tkinter import messagebox

from componentes_ui import encabezado, pagina, titulo, subtitulo, boton_principal, boton_secundario
from configuracion import TARJETA, BLANCO, TEXTO_SEC, NEGRO_TEXTO, BORDE

class PantallaRegistroCompetencia(tk.Frame):
    """Registra los nombres de los jugadores para competencia."""

    def __init__(self, master, estado):
        super().__init__(master)
        self.estado = estado

        self.jugador_1 = tk.StringVar()
        self.jugador_2 = tk.StringVar()

        encabezado(self, "registro_competencia")
        cont = pagina(self)

        titulo(cont, "Competencia local").pack(pady=(35, 8))
        subtitulo(
            cont,
            "Registra dos jugadores. Cada jugador recibirá preguntas diferentes."
        ).pack(pady=(0, 20))

        form = tk.Frame(
            cont,
            bg=cont.cget("bg"),
            bd=0,
            highlightthickness=0,
            padx=35,
            pady=8
        )
        form.pack(padx=300, fill="x")

        self._campo(form, "Jugador 1", self.jugador_1)
        self._campo(form, "Jugador 2", self.jugador_2)

        tk.Label(
            form,
            text=f"Categoría: {self.estado.categoria or 'sin seleccionar'} | Dificultad: {self.estado.dificultad}",
            bg=form.cget("bg"),
            fg=TEXTO_SEC,
            font=("Arial", 10, "bold")
        ).pack(pady=(0, 10))

        acciones = tk.Frame(form, bg=form.cget("bg"), bd=0, highlightthickness=0)
        acciones.pack(pady=15)

        boton_secundario(
            acciones,
            "Elegir categoría",
            master.mostrar_categorias
        ).pack(side="left", padx=8)

        boton_principal(
            acciones,
            "Iniciar competencia",
            self.iniciar
        ).pack(side="left", padx=8)

    def _campo(self, padre, etiqueta, variable):
        tk.Label(
            padre,
            text=etiqueta,
            bg=form.cget("bg"),
            fg=TEXTO_SEC,
            font=("Arial", 11, "bold"),
            anchor="w"
        ).pack(fill="x")

        entrada = tk.Entry(
            padre,
            textvariable=variable,
            bg=BLANCO,
            fg=NEGRO_TEXTO,
            relief="flat",
            font=("Arial", 12)
        )
        entrada.pack(fill="x", ipady=10, pady=(6, 14))

    def iniciar(self):
        """Inicia la competencia local."""
        j1 = self.jugador_1.get().strip()
        j2 = self.jugador_2.get().strip()

        if not j1 or not j2:
            messagebox.showwarning("Campos incompletos", "Escribe el nombre de ambos jugadores.")
            return

        if not self.estado.categoria:
            messagebox.showwarning("Sin categoría", "Primero selecciona una categoría.")
            self.master.mostrar_categorias()
            return

        self.estado.iniciar_competencia(
            j1,
            j2,
            self.estado.categoria,
            self.estado.dificultad
        )

        self.master.mostrar_turno()
