# -*- coding: utf-8 -*-
"""Pantalla de créditos del proyecto Ñötho Digital."""

import tkinter as tk

from componentes_ui import (
    encabezado,
    pagina,
    titulo,
    subtitulo,
    boton_principal,
    boton_secundario,
    tarjeta,
    recurso_visual
)

from configuracion import FONDO, TARJETA, BLANCO, TEXTO_SEC, AMARILLO, VERDE

class PantallaCreditos(tk.Frame):
    """Pantalla donde se explica el propósito del proyecto y se dan créditos."""

    def __init__(self, master, estado):
        super().__init__(master)
        self.estado = estado

        encabezado(self, "creditos")
        cont = pagina(self)

        titulo(cont, "Créditos del proyecto").pack(pady=(22, 6))
        subtitulo(cont, "Ñötho Digital: Raíces y Código").pack(pady=(0, 18))

        principal = tarjeta(cont)
        principal.pack(padx=90, fill="both", expand=True, pady=(0, 18))

        contenido = tk.Frame(principal, bg=principal.cget("bg"), bd=0, highlightthickness=0)
        contenido.pack(fill="both", expand=True, padx=28, pady=22)

        izquierda = tk.Frame(contenido, bg=contenido.cget("bg"), bd=0, highlightthickness=0)
        izquierda.pack(side="left", fill="y", padx=(0, 26))

        recurso_visual(
            izquierda,
            "avatar_perfil.png",
            180,
            180,
            "MEKUNE",
            TARJETA
        ).pack(pady=(0, 12))

        tk.Label(
            izquierda,
            text="Mekune",
            bg="#241633",
            fg=AMARILLO,
            font=("Arial", 24, "bold")
        ).pack()

        tk.Label(
            izquierda,
            text="Mascota oficial\nde Ñötho Digital",
            bg="#241633",
            fg=TEXTO_SEC,
            font=("Arial", 13),
            justify="center"
        ).pack(pady=(4, 0))

        derecha = tk.Frame(contenido, bg=contenido.cget("bg"), bd=0, highlightthickness=0)
        derecha.pack(side="left", fill="both", expand=True)

        self._seccion(
            derecha,
            "¿Por qué se hizo este proyecto?",
            "Este proyecto fue creado para apoyar el aprendizaje de palabras básicas "
            "en ñötho de una forma interactiva, visual y divertida. La aplicación busca "
            "que niños, jóvenes y usuarios en general practiquen vocabulario mediante "
            "preguntas, imágenes, retroalimentación y minijuegos. También pretende "
            "fortalecer el interés por la cultura, la identidad y las raíces de la comunidad."
        )

        self._seccion(
            derecha,
            "¿Quién es Mekune?",
            "Mekune es el personaje mascota del proyecto. Es un mapache aventurero, "
            "alegre y curioso que acompaña al usuario durante el aprendizaje. Su diseño "
            "combina elementos coloridos y culturales para representar la unión entre "
            "tecnología, juego y tradición."
        )

        self._seccion(
            derecha,
            "Créditos de Mekune",
            "Diseño y creación del personaje Mekune: Osvaldo."
        )

        self._seccion(
            derecha,
            "Créditos del equipo",
            "Proyecto desarrollado por el equipo Codemasters como parte de la aplicación "
            "educativa Ñötho Digital: Raíces y Código."
        )

        acciones = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        acciones.pack(pady=(0, 22))

        boton_principal(
            acciones,
            "Volver al Dashboard",
            master.mostrar_dashboard
        ).pack(side="left", padx=8)

        boton_secundario(
            acciones,
            "Volver al inicio",
            master.mostrar_inicio
        ).pack(side="left", padx=8)

    def _seccion(self, padre, encabezado_texto, cuerpo):
        """Crea una sección de texto dentro de la pantalla."""
        tk.Label(
            padre,
            text=encabezado_texto,
            bg="#241633",
            fg=VERDE,
            font=("Arial", 15, "bold"),
            anchor="w"
        ).pack(fill="x", pady=(0, 4))

        tk.Label(
            padre,
            text=cuerpo,
            bg="#241633",
            fg=BLANCO,
            font=("Arial", 12),
            justify="left",
            wraplength=760,
            anchor="w"
        ).pack(fill="x", pady=(0, 14))
