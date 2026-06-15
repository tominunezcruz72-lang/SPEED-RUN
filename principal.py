"""Archivo principal. Ejecutar con: python principal.py"""

import tkinter as tk

from configuracion import FONDO, RECURSOS_DIR
from componentes_ui import limpiar_ventana
from estado_app import EstadoApp

from pantallas.pantalla_introduccion import PantallaIntroduccion
from pantallas.pantalla_inicio import PantallaInicio
from pantallas.pantalla_login import PantallaLogin
from pantallas.pantalla_dashboard import PantallaDashboard
from pantallas.pantalla_registro_competencia import PantallaRegistroCompetencia
from pantallas.pantalla_categorias import PantallaCategorias
from pantallas.pantalla_turno import PantallaTurno
from pantallas.pantalla_instrucciones import PantallaInstrucciones
from pantallas.pantalla_pregunta import PantallaPregunta
from pantallas.pantalla_retroalimentacion import PantallaRetroalimentacion
from pantallas.pantalla_resultados import PantallaResultados
from pantallas.pantalla_resultados_competencia import PantallaResultadosCompetencia
from pantallas.pantalla_perfil import PantallaPerfil
from pantallas.pantalla_historial import PantallaHistorial
from pantallas.pantalla_creditos import PantallaCreditos
from pantallas.pantalla_configuracion import PantallaConfiguracion

from audio_manager import iniciar_musica, detener_musica


class AplicacionNatho(tk.Tk):
    """Ventana principal que cambia entre pantallas."""

    def __init__(self):
        super().__init__()

        self.title("Ñätho Digital: Raíces y Código")

        try:
            self.iconbitmap(str(RECURSOS_DIR / "codemasters_icono.ico"))
        except tk.TclError:
            print("No se pudo cargar el archivo .ico")

        try:
            self.icono_png = tk.PhotoImage(file=str(RECURSOS_DIR / "codemasters_icono.png"))
            self.iconphoto(True, self.icono_png)
        except tk.TclError:
            print("No se pudo cargar el archivo .png")

        self.geometry("1200x720")
        self.minsize(980, 610)
        self.configure(bg=FONDO)

        self.estado = EstadoApp()
        self.intro_reproducida = False

        iniciar_musica()
        self.protocol("WM_DELETE_WINDOW", self.cerrar_app)

        self.mostrar_introduccion()

    def cerrar_app(self):
        detener_musica()
        self.destroy()

    def mostrar(self, pantalla):
        limpiar_ventana(self)
        pantalla(self, self.estado).pack(fill="both", expand=True)

    def mostrar_introduccion(self): self.mostrar(PantallaIntroduccion)
    def mostrar_inicio(self): self.mostrar(PantallaInicio)
    def mostrar_login(self): self.mostrar(PantallaLogin)
    def mostrar_dashboard(self): self.mostrar(PantallaDashboard)
    def mostrar_registro_competencia(self): self.mostrar(PantallaRegistroCompetencia)
    def mostrar_categorias(self): self.mostrar(PantallaCategorias)
    def mostrar_turno(self): self.mostrar(PantallaTurno)
    def mostrar_instrucciones(self): self.mostrar(PantallaInstrucciones)
    def mostrar_pregunta(self): self.mostrar(PantallaPregunta)
    def mostrar_retroalimentacion(self): self.mostrar(PantallaRetroalimentacion)
    def mostrar_resultados(self): self.mostrar(PantallaResultados)
    def mostrar_resultados_competencia(self): self.mostrar(PantallaResultadosCompetencia)
    def mostrar_perfil(self): self.mostrar(PantallaPerfil)
    def mostrar_historial(self): self.mostrar(PantallaHistorial)
    def mostrar_creditos(self): self.mostrar(PantallaCreditos)
    def mostrar_configuracion(self): self.mostrar(PantallaConfiguracion)


if __name__ == "__main__":
    app = AplicacionNatho()
    app.mainloop()
