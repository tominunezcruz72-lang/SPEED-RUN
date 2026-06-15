# -*- coding: utf-8 -*-
"""Pantalla de resultados finales."""

import tkinter as tk

from componentes_ui import (
    encabezado,
    pagina,
    titulo,
    boton_principal,
    boton_secundario,
    recurso_icono
)

from configuracion import FONDO, TARJETA, BLANCO, TEXTO_SEC, AMARILLO, VERDE, ROJO, BORDE

class PantallaResultados(tk.Frame):
    """Muestra resultados finales de partida individual."""

    def __init__(self, master, estado):
        super().__init__(master)

        encabezado(self, "resultados")
        cont = pagina(self)

        recurso_icono(
            cont,
            "resultado_trofeo.png",
            95,
            FONDO
        ).pack(pady=(24, 8))

        titulo(cont, "Resultados finales").pack(pady=(0, 18))

        if estado.dificultad.lower() == "extremo" and estado.extremo_fallado:
            tk.Label(
                cont,
                text="Modo extremo: fallaste una pregunta, la ronda terminó.",
                bg="#1A1028",
                fg=ROJO,
                font=("Arial", 13, "bold")
            ).pack(pady=(0, 12))

        panel = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        panel.pack(fill="x", padx=100)

        datos = (
            ("Puntaje", estado.puntaje, AMARILLO),
            ("Aciertos", f"{estado.aciertos}/{len(estado.preguntas_ronda)}", VERDE),
            ("Errores", estado.errores, ROJO),
            ("Dificultad", estado.dificultad, AMARILLO),
            ("Categoría", estado.categoria, AMARILLO),
        )

        for etiqueta, valor, color in datos:
            caja = tk.Frame(
                panel,
                bg="#241633",
                highlightbackground="#8E65C2",
                highlightthickness=1
            )
            caja.pack(side="left", expand=True, fill="x", padx=6, ipady=18)

            tk.Label(
                caja,
                text=etiqueta,
                bg="#241633",
                fg=TEXTO_SEC,
                font=("Arial", 11, "bold")
            ).pack(pady=(6, 4))

            tk.Label(
                caja,
                text=str(valor),
                bg="#241633",
                fg=color,
                font=("Arial", 16, "bold")
            ).pack(pady=(0, 6))

        acciones = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        acciones.pack(pady=32)

        boton_principal(acciones, "Jugar otra vez", master.mostrar_categorias).pack(side="left", padx=8)
        boton_secundario(acciones, "Perfil", master.mostrar_perfil).pack(side="left", padx=8)
        boton_secundario(acciones, "Historial", master.mostrar_historial).pack(side="left", padx=8)
        boton_secundario(acciones, "Menú", master.mostrar_dashboard).pack(side="left", padx=8)
