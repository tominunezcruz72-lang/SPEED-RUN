# -*- coding: utf-8 -*-
"""Pantalla de inicio de sesión."""

import re
import tkinter as tk
from tkinter import messagebox

from componentes_ui import encabezado, pagina, titulo, subtitulo, boton_principal, boton_secundario, recurso_visual
from configuracion import FONDO, TARJETA, BLANCO, TEXTO_SEC, NEGRO_TEXTO, BORDE

class PantallaLogin(tk.Frame):
    def __init__(self, master, estado):
        super().__init__(master)
        self.estado = estado
        self.correo = tk.StringVar()
        self.contrasena = tk.StringVar()

        encabezado(self, "login")
        cont = pagina(self)

        recurso_visual(cont, "login_ilustracion.png", 360, 135, "IMAGEN LOGIN", cont["bg"]).pack(pady=(25, 10))
        titulo(cont, "Iniciar sesión").pack(pady=(0, 8))
        subtitulo(cont, "El usuario se guarda localmente con el correo.").pack(pady=(0, 20))

        form = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0, padx=35, pady=8)
        form.pack(padx=300, fill="x")

        self._campo(form, "Correo electrónico", self.correo)
        self._campo(form, "Contraseña", self.contrasena, "•")

        acciones = tk.Frame(form, bg=form.cget("bg"), bd=0, highlightthickness=0)
        acciones.pack(pady=15)

        boton_secundario(acciones, "Volver", master.mostrar_inicio).pack(side="left", padx=8)
        boton_principal(acciones, "Entrar", self.entrar).pack(side="left", padx=8)

    def _campo(self, padre, etiqueta, variable, mostrar=""):
        tk.Label(padre, text=etiqueta, bg=padre.cget("bg"), fg=TEXTO_SEC, font=("Arial", 11, "bold"), anchor="w").pack(fill="x")
        entrada = tk.Entry(padre, textvariable=variable, show=mostrar, bg=BLANCO, fg=NEGRO_TEXTO, relief="flat", font=("Arial", 12))
        entrada.pack(fill="x", ipady=10, pady=(6, 14))

    def entrar(self):
        correo = self.correo.get().strip()
        contrasena = self.contrasena.get().strip()

        if not correo or not contrasena:
            messagebox.showwarning("Campos incompletos", "Escribe correo y contraseña.")
            return

        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", correo):
            messagebox.showwarning("Correo inválido", "Escribe un correo válido.")
            return

        if len(contrasena) < 4:
            messagebox.showwarning("Contraseña corta", "La contraseña debe tener al menos 4 caracteres.")
            return

        self.estado.iniciar_sesion(correo)
        self.master.mostrar_dashboard()
