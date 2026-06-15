# -*- coding: utf-8 -*-
"""Pantalla de selección de categorías y dificultad."""

import tkinter as tk
from tkinter import messagebox

from componentes_ui import (
    encabezado,
    pagina,
    titulo,
    subtitulo,
    boton_principal,
    boton_secundario,
    recurso_icono
)

from configuracion import FONDO, TARJETA, BLANCO, TEXTO_SEC, AMARILLO, VERDE, ROJO, BORDE

class PantallaCategorias(tk.Frame):
    """Permite elegir categoría y dificultad."""

    def __init__(self, master, estado):
        super().__init__(master)
        self.estado = estado

        self.categoria_seleccionada = tk.StringVar(value="")
        self.dificultad_seleccionada = tk.StringVar(value=estado.dificultad or "Fácil")

        encabezado(self, "categorias")
        cont = pagina(self)

        titulo(cont, "Seleccionar categoría").pack(pady=(20, 6))
        subtitulo(cont, "Elige una categoría y una dificultad para jugar.").pack(pady=(0, 12))

        self.lbl_categoria = tk.Label(
            cont,
            text="Categoría seleccionada: ninguna",
            bg="#1A1028",
            fg=AMARILLO,
            font=("Arial", 13, "bold")
        )
        self.lbl_categoria.pack(pady=(0, 8))

        self.lbl_dificultad = tk.Label(
            cont,
            text=f"Dificultad: {self.dificultad_seleccionada.get()}",
            bg="#1A1028",
            fg=VERDE,
            font=("Arial", 12, "bold")
        )
        self.lbl_dificultad.pack(pady=(0, 12))

        # Botones de dificultad
        dificultad_frame = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        dificultad_frame.pack(pady=(0, 14))

        for texto, color in (
            ("Fácil", VERDE),
            ("Medio", AMARILLO),
            ("Difícil", ROJO),
            ("Extremo", "#FF4DFF")
        ):
            tk.Button(
                dificultad_frame,
                text=texto,
                command=lambda d=texto: self.elegir_dificultad(d),
                bg="#241633",
                fg=BLANCO,
                activebackground=color,
                activeforeground=BLANCO,
                relief="flat",
                cursor="hand2",
                font=("Arial", 11, "bold"),
                padx=16,
                pady=8
            ).pack(side="left", padx=6)

        grid = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        grid.pack()

        imagenes = {
            "Saludos": "categoria_saludos.png",
            "Números": "categoria_numeros.png",
            "Colores": "categoria_colores.png",
            "Animales": "categoria_animales.png",
            "Vocabulario general": "categoria_general.png"
        }

        categorias = list(self.estado.preguntas.keys()) or list(imagenes.keys())

        for i, cat in enumerate(categorias):
            caja = tk.Frame(
                grid,
                bg="#241633",
                highlightbackground="#8E65C2",
                highlightthickness=1,
                padx=14,
                pady=12,
                cursor="hand2"
            )
            caja.grid(row=i // 3, column=i % 3, padx=12, pady=10)

            recurso_icono(
                caja,
                imagenes.get(cat, "categoria_general.png"),
                88,
                TARJETA
            ).pack(pady=(0, 8))

            tk.Label(
                caja,
                text=cat,
                bg="#241633",
                fg=BLANCO,
                font=("Arial", 13, "bold")
            ).pack()

            caja.bind("<Button-1>", lambda e, c=cat: self.elegir_categoria(c))

            for child in caja.winfo_children():
                child.bind("<Button-1>", lambda e, c=cat: self.elegir_categoria(c))

        acciones = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        acciones.pack(pady=22)

        boton_secundario(
            acciones,
            "Volver",
            master.mostrar_dashboard
        ).pack(side="left", padx=8)

        boton_principal(
            acciones,
            "Continuar",
            self.continuar
        ).pack(side="left", padx=8)

    def elegir_categoria(self, categoria):
        """Guarda la categoría seleccionada."""
        self.categoria_seleccionada.set(categoria)
        self.lbl_categoria.config(text=f"Categoría seleccionada: {categoria}")

    def elegir_dificultad(self, dificultad):
        """Guarda la dificultad seleccionada."""
        self.dificultad_seleccionada.set(dificultad)
        self.estado.dificultad = dificultad
        self.lbl_dificultad.config(text=f"Dificultad: {dificultad}")

    def continuar(self):
        """Continúa según el modo de juego."""
        categoria = self.categoria_seleccionada.get()
        dificultad = self.dificultad_seleccionada.get()

        if not categoria:
            messagebox.showwarning("Sin categoría", "Selecciona una categoría.")
            return

        self.estado.categoria = categoria
        self.estado.dificultad = dificultad

        if self.estado.modo == "competencia":
            self.master.mostrar_registro_competencia()
        else:
            self.estado.iniciar_individual(categoria, dificultad)
            self.master.mostrar_instrucciones()

    def _hover_boton_dificultad(self, boton, normal="#241633"):
        """Efecto hover para botones directos de dificultad."""
        def entrar(event):
            boton.configure(bg="#4B2474", fg="#F2C230", highlightbackground="#F2C230")
        def salir(event):
            boton.configure(bg=normal, fg=BLANCO, highlightbackground="#8E65C2")
        boton.bind("<Enter>", entrar)
        boton.bind("<Leave>", salir)

