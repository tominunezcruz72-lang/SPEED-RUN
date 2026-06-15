# -*- coding: utf-8 -*-
"""Pantalla de dashboard integrada con Speedrun, Memorama, RPG y Run & Gun."""

import tkinter as tk
from tkinter import messagebox

from componentes_ui import (
    encabezado,
    pagina,
    titulo,
    subtitulo,
    boton_principal,
    boton_secundario,
    recurso_icono,
    GLASS_BG,
    GLASS_BG_2,
    GLASS_BORDER,
)
from configuracion import TARJETA, TEXTO_SEC, AMARILLO, VERDE, BORDE, BLANCO

try:
    from memorama_notho_integrado import lanzar_memorama_notho
except Exception:
    lanzar_memorama_notho = None

try:
    from rpg.rpg_principal import lanzar_rpg
except Exception:
    lanzar_rpg = None

try:
    from run_gun.run_gun_principal import lanzar_run_gun
except Exception:
    lanzar_run_gun = None

class PantallaDashboard(tk.Frame):
    """Pantalla principal del usuario."""

    def __init__(self, master, estado):
        super().__init__(master)
        self.estado = estado

        # Debe llamarse dashboard para que cargue recursos/fondos_pantallas/dashboard.png
        encabezado(self, "dashboard")
        cont = pagina(self)

        usuario = estado.usuario_actual or {
            "nombre": "Usuario",
            "partidas_jugadas": 0,
            "mejor_puntaje": 0
        }

        titulo(cont, f"Bienvenido, {usuario['nombre']}").pack(pady=(20, 6))
        subtitulo(cont, "Elige un modo: Speedrun, competencia, memorama, RPG o Run & Gun.").pack(pady=(0, 16))

        # No usar fill='x' para no crear una franja que tape el fondo.
        stats = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        stats.pack(padx=110, pady=(0, 8))

        for icono, etiqueta, valor, color in (
            ("icono_puntaje.png", "Mejor puntaje", usuario.get("mejor_puntaje", 0), AMARILLO),
            ("icono_partidas.png", "Partidas jugadas", usuario.get("partidas_jugadas", 0), VERDE),
            ("icono_competencia.png", "Competencias", len(estado.competencias), AMARILLO)
        ):
            caja = tk.Frame(stats, bg=GLASS_BG_2, highlightbackground=GLASS_BORDER, highlightthickness=1)
            caja.pack(side="left", padx=8, pady=8, ipadx=24, ipady=10)

            recurso_icono(caja, icono, 48, GLASS_BG_2).pack(pady=(4, 4))

            tk.Label(
                caja,
                text=etiqueta,
                bg=GLASS_BG_2,
                fg=TEXTO_SEC,
                font=("Arial", 11)
            ).pack()

            tk.Label(
                caja,
                text=str(valor),
                bg=GLASS_BG_2,
                fg=color,
                font=("Arial", 21, "bold")
            ).pack(pady=4)

        acciones = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        acciones.pack(pady=16, ipadx=8, ipady=8)

        boton_principal(acciones, "Speedrun", self.individual).pack(side="left", padx=5)
        boton_principal(acciones, "Competencia", self.competencia).pack(side="left", padx=5)
        boton_principal(acciones, "Memorama", self.abrir_memorama).pack(side="left", padx=5)
        boton_principal(acciones, "RPG", self.abrir_rpg).pack(side="left", padx=5)
        boton_principal(acciones, "Run & Gun", self.abrir_run_gun).pack(side="left", padx=5)

        abajo = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        abajo.pack(pady=6, ipadx=8, ipady=8)

        boton_secundario(abajo, "Perfil", master.mostrar_perfil).pack(side="left", padx=6)
        boton_secundario(abajo, "Historial", master.mostrar_historial).pack(side="left", padx=6)
        boton_secundario(abajo, "Cerrar sesión", master.mostrar_inicio).pack(side="left", padx=6)

        # Información del proyecto, discreta en esquina inferior izquierda.
        btn_info = tk.Button(
            self,
            text="ℹ",
            command=self.mostrar_info_proyecto,
            font=("Arial", 16, "bold"),
            bg=GLASS_BG_2,
            fg=BLANCO,
            activebackground=AMARILLO,
            activeforeground="black",
            relief="flat",
            width=3,
            cursor="hand2",
            highlightbackground=GLASS_BORDER,
            highlightthickness=1
        )
        btn_info.place(relx=0.01, rely=0.98, anchor="sw")

    def individual(self):
        self.estado.modo = "individual"
        self.estado.categoria = ""
        self.master.mostrar_categorias()

    def competencia(self):
        self.estado.modo = "competencia"
        self.estado.categoria = ""
        self.master.mostrar_categorias()

    def abrir_memorama(self):
        if lanzar_memorama_notho is None:
            messagebox.showerror(
                "Memorama no disponible",
                "No se encontró la carpeta memorama_notho_integrado."
            )
            return
        usuario = self.estado.usuario_actual or {"nombre": "Jugador"}
        lanzar_memorama_notho(usuario.get("nombre", "Jugador"))

    def abrir_rpg(self):
        if lanzar_rpg is None:
            messagebox.showerror(
                "RPG no disponible",
                "No se encontró la carpeta rpg o rpg_principal.py."
            )
            return
        usuario = self.estado.usuario_actual or {"nombre": "Jugador"}
        lanzar_rpg(usuario.get("nombre", "Jugador"))

    def abrir_run_gun(self):
        if lanzar_run_gun is None:
            messagebox.showerror(
                "Run & Gun no disponible",
                "No se encontró la carpeta run_gun o run_gun_principal.py."
            )
            return
        usuario = self.estado.usuario_actual or {"nombre": "Jugador"}
        lanzar_run_gun(usuario.get("nombre", "Jugador"))

    def mostrar_info_proyecto(self):
        mensaje = (
            "Ñötho Digital: Raíces y Código\n\n"
            "Proyecto educativo para aprender palabras básicas en ñötho mediante "
            "Speedrun, competencia, memorama, RPG y un modo Run & Gun arcade con Mekune.\n\n"
            "Mekune es la mascota del proyecto y fue creado por Osvaldo."
        )
        messagebox.showinfo("Información del proyecto", mensaje)
