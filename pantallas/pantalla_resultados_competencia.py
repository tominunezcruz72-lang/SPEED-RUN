# -*- coding: utf-8 -*-
"""Pantalla de resultados de competencia local."""

import tkinter as tk

from componentes_ui import encabezado, pagina, titulo, boton_principal, boton_secundario, recurso_icono
from configuracion import FONDO, TARJETA, BLANCO, TEXTO_SEC, AMARILLO, VERDE, ROJO, BORDE

class PantallaResultadosCompetencia(tk.Frame):
    """Muestra resultados finales de ambos jugadores."""

    def __init__(self, master, estado):
        super().__init__(master)

        encabezado(self, "resultados_competencia")
        cont = pagina(self)

        recurso_icono(cont, "trofeo_competencia.png", 90, FONDO).pack(pady=(28, 8))
        titulo(cont, "Resultados de competencia").pack(pady=(0, 18))

        j1 = estado.resultados_competencia.get("jugador_1", {})
        j2 = estado.resultados_competencia.get("jugador_2", {})
        ganador = estado.ganador_competencia()

        panel = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        panel.pack(fill="x", padx=120)

        for j, color in ((j1, AMARILLO), (j2, VERDE)):
            caja = tk.Frame(panel, bg="#241633", highlightbackground="#8E65C2", highlightthickness=1)
            caja.pack(side="left", expand=True, fill="x", padx=12, ipady=22)

            tk.Label(
                caja,
                text=j.get("nombre", "Jugador"),
                bg="#241633",
                fg=BLANCO,
                font=("Arial", 18, "bold")
            ).pack(pady=4)

            tk.Label(
                caja,
                text=f"Puntaje: {j.get('puntaje', 0)}",
                bg="#241633",
                fg=color,
                font=("Arial", 15, "bold")
            ).pack(pady=4)

            tk.Label(
                caja,
                text=f"Aciertos: {j.get('aciertos', 0)}/{j.get('total', 0)}",
                bg="#241633",
                fg=TEXTO_SEC,
                font=("Arial", 12, "bold")
            ).pack(pady=4)

            tk.Label(
                caja,
                text=f"Errores: {j.get('errores', 0)}",
                bg="#241633",
                fg=ROJO,
                font=("Arial", 12, "bold")
            ).pack(pady=4)

        tk.Label(
            cont,
            text=f"Ganador: {ganador}",
            bg="#1A1028",
            fg=AMARILLO,
            font=("Arial", 24, "bold")
        ).pack(pady=(28, 6))

        tk.Label(
            cont,
            text=f"Categoría: {estado.categoria} | Dificultad: {estado.dificultad}",
            bg="#1A1028",
            fg=TEXTO_SEC,
            font=("Arial", 12, "bold")
        ).pack(pady=(0, 22))

        acciones = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        acciones.pack()

        boton_principal(acciones, "Nueva competencia", master.mostrar_categorias).pack(side="left", padx=8)
        boton_secundario(acciones, "Historial", master.mostrar_historial).pack(side="left", padx=8)
        boton_secundario(acciones, "Menú", master.mostrar_dashboard).pack(side="left", padx=8)
