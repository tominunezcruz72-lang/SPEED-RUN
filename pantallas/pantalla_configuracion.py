# -*- coding: utf-8 -*-
"""Pantalla de configuración ampliada."""

import tkinter as tk
from tkinter import messagebox

from componentes_ui import encabezado, pagina, titulo, subtitulo, boton_principal, boton_secundario, tarjeta
from configuracion import FONDO, TARJETA, TEXTO_SEC, AMARILLO, VERDE, ROJO, BLANCO
from gestor_configuracion import cargar_configuracion, guardar_configuracion

class PantallaConfiguracion(tk.Frame):
    """Ventana de configuración general del juego."""

    def __init__(self, master, estado):
        super().__init__(master)
        self.estado = estado
        self.config = cargar_configuracion()

        encabezado(self, "configuracion")
        cont = pagina(self)

        titulo(cont, "Ajustes").pack(pady=(22, 6))
        subtitulo(cont, "Cambia música, visuales y ayuda.").pack(pady=(0, 16))

        panel = tarjeta(cont)
        panel.pack(padx=120, pady=8, fill="both", expand=False)

        self.var_musica = tk.BooleanVar(value=self.config.get("musica", self.config.get("musica_activa", True)))
        self.var_efectos = tk.BooleanVar(value=self.config.get("efectos", self.config.get("efectos_activos", True)))
        self.var_fullscreen = tk.BooleanVar(value=self.config.get("pantalla_completa", False))
        self.var_fps = tk.BooleanVar(value=self.config.get("mostrar_fps", False))
        self.var_minimapa = tk.BooleanVar(value=self.config.get("mostrar_minimapa", True))
        self.var_fondos = tk.BooleanVar(value=self.config.get("usar_fondos_personalizados", True))
        self.var_texturas = tk.BooleanVar(value=self.config.get("usar_texturas_personalizadas", True))

        self.vol_musica = tk.IntVar(value=int(self.config.get("volumen_musica", 60)))
        self.vol_efectos = tk.IntVar(value=int(self.config.get("volumen_efectos", 70)))

        self.dificultad = tk.StringVar(value=self.config.get("dificultad", "Normal"))
        self.tamano_texto = tk.StringVar(value=self.config.get("tamano_texto", "Normal"))
        self.velocidad_texto = tk.StringVar(value=self.config.get("velocidad_texto", "Normal"))
        self.modo_encabezado = tk.StringVar(value=self.config.get("modo_encabezado", "Simple"))

        grid = tk.Frame(panel, bg=panel.cget("bg"), bd=0, highlightthickness=0)
        grid.pack(padx=28, pady=22, fill="x")

        self.check(grid, "Música activada", self.var_musica, 0, 0)
        self.check(grid, "Efectos activados", self.var_efectos, 1, 0)
        self.check(grid, "Pantalla completa", self.var_fullscreen, 2, 0)
        self.check(grid, "Mostrar FPS", self.var_fps, 3, 0)

        self.check(grid, "Mostrar minimapa", self.var_minimapa, 0, 1)
        self.check(grid, "Usar fondos personalizados", self.var_fondos, 1, 1)
        self.check(grid, "Usar texturas personalizadas", self.var_texturas, 2, 1)

        self.slider(grid, "Volumen música", self.vol_musica, 4, 0)
        self.slider(grid, "Volumen efectos", self.vol_efectos, 4, 1)

        self.menu(grid, "Nivel", self.dificultad, ["Fácil", "Normal", "Difícil", "Extremo"], 5, 0)
        self.menu(grid, "Tamaño de texto", self.tamano_texto, ["Pequeño", "Normal", "Grande"], 5, 1)
        self.menu(grid, "Velocidad de texto", self.velocidad_texto, ["Lenta", "Normal", "Rápida"], 6, 0)
        self.menu(grid, "Encabezado", self.modo_encabezado, ["Simple", "Normal", "Oculto"], 6, 1)

        nota = (
            "Fondos personalizados: coloca imágenes en recursos/fondos_pantallas/.\n"
            "Texturas personalizadas: coloca imágenes en recursos/texturas/."
        )
        tk.Label(panel, text=nota, bg="#241633", fg=TEXTO_SEC, font=("Arial", 10), justify="center").pack(pady=(0, 12))

        acciones = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        acciones.pack(pady=18)

        boton_principal(acciones, "Guardar", self.guardar).pack(side="left", padx=8)
        boton_secundario(acciones, "Restablecer", self.restablecer).pack(side="left", padx=8)
        boton_secundario(acciones, "Regresar", master.mostrar_login if hasattr(master, "mostrar_login" \
        "") else master.mostrar_inicio).pack(side="left", padx=8)

    def check(self, padre, texto, variable, fila, columna):
        tk.Checkbutton(
            padre,
            text=texto,
            variable=variable,
            bg="#241633",
            fg=BLANCO,
            selectcolor="#321D56",
            activebackground="#4B2474",
            activeforeground=AMARILLO,
            font=("Arial", 11, "bold")
        ).grid(row=fila, column=columna, sticky="w", padx=22, pady=7)

    def slider(self, padre, texto, variable, fila, columna):
        caja = tk.Frame(padre, bg="#241633")
        caja.grid(row=fila, column=columna, sticky="we", padx=22, pady=8)

        tk.Label(caja, text=texto, bg="#241633", fg=BLANCO, font=("Arial", 11, "bold")).pack(anchor="w")
        tk.Scale(
            caja,
            from_=0,
            to=100,
            orient="horizontal",
            variable=variable,
            bg="#241633",
            fg=BLANCO,
            troughcolor="#321D56",
            highlightthickness=0,
            length=260
        ).pack(anchor="w")

    def menu(self, padre, texto, variable, opciones, fila, columna):
        caja = tk.Frame(padre, bg="#241633")
        caja.grid(row=fila, column=columna, sticky="w", padx=22, pady=8)

        tk.Label(caja, text=texto, bg="#241633", fg=BLANCO, font=("Arial", 11, "bold")).pack(anchor="w")
        tk.OptionMenu(caja, variable, *opciones).pack(anchor="w")

    def guardar(self):
        self.config.update({
            "musica": self.var_musica.get(),
            "efectos": self.var_efectos.get(),
            "musica_activa": self.var_musica.get(),
            "efectos_activos": self.var_efectos.get(),
            "volumen_musica": self.vol_musica.get(),
            "volumen_efectos": self.vol_efectos.get(),
            "pantalla_completa": self.var_fullscreen.get(),
            "mostrar_fps": self.var_fps.get(),
            "mostrar_minimapa": self.var_minimapa.get(),
            "dificultad": self.dificultad.get(),
            "tamano_texto": self.tamano_texto.get(),
            "usar_fondos_personalizados": self.var_fondos.get(),
            "usar_texturas_personalizadas": self.var_texturas.get(),
            "velocidad_texto": self.velocidad_texto.get(),
            "modo_encabezado": self.modo_encabezado.get()
        })

        guardar_configuracion(self.config)

        try:
            self.master.attributes("-fullscreen", self.config.get("pantalla_completa", False))
        except Exception:
            pass

        try:
            from audio_manager import activar_musica, cambiar_volumen_porcentaje
            cambiar_volumen_porcentaje(self.vol_musica.get())
            activar_musica(self.var_musica.get())
        except Exception:
            pass

        messagebox.showinfo("Ajustes guardados", "Los ajustes se guardaron correctamente. Si cambiaste el encabezado, se aplicará al abrir otra pantalla.")

    def restablecer(self):
        self.config = {
            "musica": True,
            "efectos": True,
            "musica_activa": True,
            "efectos_activos": True,
            "volumen_musica": 60,
            "volumen_efectos": 70,
            "pantalla_completa": False,
            "mostrar_fps": False,
            "mostrar_minimapa": True,
            "dificultad": "Normal",
            "tamano_texto": "Normal",
            "usar_fondos_personalizados": True,
            "usar_texturas_personalizadas": True,
            "velocidad_texto": "Normal",
            "modo_encabezado": "Simple"
        }
        guardar_configuracion(self.config)
        messagebox.showinfo("Ajustes", "Los ajustes se restablecieron. Vuelve a entrar a esta pantalla para verlos actualizados.")
