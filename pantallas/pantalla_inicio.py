"""Pantalla de inicio limpia: sólo logo, texto necesario y botones."""

import tkinter as tk

from componentes_ui import (
    encabezado,
    pagina,
    titulo,
    subtitulo,
    boton_principal,
    boton_secundario,
    recurso_visual,
)

from configuracion import FONDO


class PantallaInicio(tk.Frame):
    """Pantalla inicial del juego con interfaz mínima."""

    def __init__(self, master, estado):
        super().__init__(master)
        self.estado = estado

        encabezado(self, "inicio")
        cont = pagina(self)

        # Marco invisible sólo para acomodar elementos; no pinta contenedor morado.
        centro = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        centro.place(relx=0.5, rely=0.52, anchor="center")

        recurso_visual(
            centro,
            "logo_natho.png",
            320,
            150,
            "LOGO",
            FONDO
        ).pack(pady=(0, 8))

        titulo(centro, "Ñötho Digital").pack(pady=(0, 6))

        # Texto breve: sólo el espacio necesario para leerse.
        subtitulo(
            centro,
            "Aprende ñätho jugando"
        ).pack(pady=(0, 16))

        # Botones principales sin panel grande detrás.
        acciones = tk.Frame(centro, bg=centro.cget("bg"), bd=0, highlightthickness=0)
        acciones.pack(pady=(0, 0))

        boton_principal(
            acciones,
            "Iniciar sesión",
            master.mostrar_login
        ).pack(side="left", padx=6)

        boton_secundario(
            acciones,
            "Configuración",
            master.mostrar_configuracion
        ).pack(side="left", padx=6)

        boton_secundario(
            acciones,
            "Créditos",
            master.mostrar_creditos
        ).pack(side="left", padx=6)

        boton_secundario(
            acciones,
            "Salir",
            master.destroy
        ).pack(side="left", padx=6)
