"""Pantalla de perfil.

Este archivo contiene la clase PantallaPerfil, que representa la pantalla donde
el usuario puede consultar su información personal y sus estadísticas generales
dentro del sistema Ñötho Digital.

Desde esta pantalla se muestra el nombre del usuario, correo electrónico,
partidas jugadas y mejor puntaje registrado. También permite regresar al
dashboard o menú principal.
"""

# Se importa tkinter, librería utilizada para crear interfaces gráficas en Python.
import tkinter as tk

# Se importan componentes personalizados de la interfaz.
# Estos permiten mantener el mismo diseño visual en todas las pantallas.
from componentes_ui import (
    encabezado,          # Crea el encabezado superior de la pantalla.
    pagina,              # Crea el contenedor principal de la pantalla.
    titulo,              # Crea el título principal.
    boton_secundario,    # Crea botones secundarios para navegación.
    recurso_visual       # Permite mostrar imágenes o íconos dentro de la pantalla.
)

# Se importan colores y estilos definidos en el archivo de configuración.
# Esto ayuda a conservar la identidad visual del sistema.
from configuracion import (
    TARJETA,      # Color de fondo para la caja del perfil.
    BLANCO,       # Color del texto principal.
    TEXTO_SEC,    # Color para textos secundarios.
    AMARILLO,     # Color utilizado para resaltar las partidas jugadas.
    VERDE,        # Color utilizado para resaltar el mejor puntaje.
    BORDE         # Color del borde de la caja del perfil.
)

class PantallaPerfil(tk.Frame):
    """Pantalla donde se muestra el perfil y las estadísticas del usuario.

    Esta clase hereda de tk.Frame, por lo que funciona como un contenedor
    gráfico dentro de la ventana principal de la aplicación.

    Su función es presentar la información básica del usuario actual y mostrar
    datos importantes sobre su desempeño dentro del juego.
    """

    def __init__(self, master, estado):
        """Constructor de la pantalla de perfil.

        Parámetros:
            master: Ventana o controlador principal de la aplicación.
                    Permite cambiar de pantalla mediante métodos como
                    mostrar_dashboard().

            estado: Objeto que almacena la información actual del sistema,
                    incluyendo el usuario que inició sesión y sus estadísticas.
        """

        # Se inicializa la clase padre tk.Frame.
        # Esto convierte a PantallaPerfil en una pantalla gráfica funcional.
        super().__init__(master)

        # Se coloca el encabezado superior de la pantalla.
        # El texto "perfil" indica que el usuario está en esta sección.
        encabezado(self, "perfil")

        # Se crea el contenedor principal donde se colocarán todos los elementos.
        cont = pagina(self)

        # Se muestra el título principal de la pantalla.
        titulo(cont, "Perfil y estadísticas").pack(pady=(35, 20))

        # Se obtiene la información del usuario actual desde el estado.
        # Si no hay usuario activo, se usa un diccionario vacío para evitar errores.
        usuario = estado.usuario_actual or {}

        # Se crea una caja visual para mostrar la información del perfil.
        # La caja usa fondo de tarjeta, borde y espacios internos.
        caja = tk.Frame(
            cont,
            bg="#241633",
            highlightbackground="#8E65C2",
            highlightthickness=1,
            padx=35,
            pady=28
        )

        # Se coloca la caja dentro del contenedor principal.
        caja.pack(padx=260, fill="x")

        # Se muestra una imagen o avatar representativo del perfil del usuario.
        recurso_visual(
            caja,
            "avatar_perfil.png",
            100,
            100,
            "AVATAR",
            TARJETA
        ).pack(pady=(0, 10))

        # Se muestra el nombre del usuario.
        # Si no existe un nombre registrado, se muestra "Usuario" por defecto.
        tk.Label(
            caja,
            text=f"Usuario: {usuario.get('nombre', 'Usuario')}",
            bg="#241633",
            fg=BLANCO,
            font=("Arial", 18, "bold")
        ).pack(pady=5)

        # Se muestra el correo electrónico del usuario.
        # Si no existe correo registrado, se muestra un texto vacío.
        tk.Label(
            caja,
            text=f"Correo: {usuario.get('correo', '')}",
            bg="#241633",
            fg=TEXTO_SEC,
            font=("Arial", 12)
        ).pack(pady=5)

        # Se muestra el número de partidas jugadas por el usuario.
        # Si no existe el dato, se muestra 0 por defecto.
        tk.Label(
            caja,
            text=f"Partidas jugadas: {usuario.get('partidas_jugadas', 0)}",
            bg="#241633",
            fg=AMARILLO,
            font=("Arial", 14, "bold")
        ).pack(pady=5)

        # Se muestra el mejor puntaje registrado del usuario.
        # Si no existe el dato, se muestra 0 por defecto.
        tk.Label(
            caja,
            text=f"Mejor puntaje: {usuario.get('mejor_puntaje', 0)}",
            bg="#241633",
            fg=VERDE,
            font=("Arial", 14, "bold")
        ).pack(pady=5)

        # Botón para regresar al dashboard o menú principal del usuario.
        boton_secundario(
            cont,
            "Volver al Dashboard",
            master.mostrar_dashboard
        ).pack(pady=25)
