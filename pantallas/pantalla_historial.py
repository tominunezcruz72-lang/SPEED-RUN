"""Pantalla de historial.

Este archivo contiene la clase PantallaHistorial, que representa la pantalla
donde el usuario puede consultar sus partidas anteriores dentro del sistema
Ñötho Digital.

Desde esta pantalla se muestran los registros guardados del usuario actual,
incluyendo partidas individuales y competencias locales. La información se
presenta en una tabla con fecha, modo de juego, categoría, resultado y aciertos.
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
    TARJETA,       # Color de fondo para la tabla o tarjetas.
    FONDO_PANEL,   # Color de fondo para encabezados de tabla.
    BLANCO,        # Color del texto principal.
    TEXTO_SEC,     # Color para textos secundarios o datos de la tabla.
    BORDE          # Color del borde de la tabla.
)

class PantallaHistorial(tk.Frame):
    """Pantalla donde se muestra el historial del usuario.

    Esta clase hereda de tk.Frame, por lo que funciona como un contenedor
    gráfico dentro de la ventana principal de la aplicación.

    Su función es mostrar los registros de partidas individuales y competencias
    guardadas que pertenecen al usuario que inició sesión.
    """

    def __init__(self, master, estado):
        """Constructor de la pantalla de historial.

        Parámetros:
            master: Ventana o controlador principal de la aplicación.
                    Permite cambiar de pantalla mediante métodos como
                    mostrar_dashboard().

            estado: Objeto que almacena la información del sistema, como el
                    usuario actual, las partidas individuales guardadas y las
                    competencias registradas.
        """

        # Se inicializa la clase padre tk.Frame.
        # Esto convierte a PantallaHistorial en una pantalla gráfica funcional.
        super().__init__(master)

        # Se coloca el encabezado superior de la pantalla.
        # El texto "historial" indica que el usuario está en esta sección.
        encabezado(self, "historial")

        # Se crea el contenedor principal donde se colocarán todos los elementos.
        cont = pagina(self)

        # Se muestra un ícono representativo del historial.
        # Se usa el color de fondo del contenedor para integrarlo visualmente.
        recurso_visual(
            cont,
            "icono_historial.png",
            90,
            70,
            "HISTORIAL",
            cont["bg"]
        ).pack(pady=(18, 6))

        # Se muestra el título principal de la pantalla.
        titulo(cont, "Historial").pack(pady=(0, 15))

        # Se obtiene el correo del usuario actual.
        # Este dato se usa para filtrar únicamente los registros de ese usuario.
        correo = estado.usuario_actual["correo"] if estado.usuario_actual else ""

        # Lista donde se almacenarán las filas que se mostrarán en la tabla.
        filas = []

        # Se recorren las partidas individuales guardadas en el estado.
        for partida in estado.partidas:

            # Se verifica que la partida pertenezca al usuario actual.
            if partida.get("usuario") == correo:

                # Se agrega una fila con los datos principales de la partida.
                filas.append([
                    partida.get("fecha", ""),
                    "Individual",
                    partida.get("categoria", ""),
                    partida.get("puntaje", 0),
                    f"{partida.get('aciertos', 0)}/{partida.get('total', 0)}"
                ])

        # Se recorren las competencias guardadas en el estado.
        for competencia in estado.competencias:

            # Se verifica que la competencia pertenezca al usuario actual.
            if competencia.get("usuario") == correo:

                # Se agrega una fila con los datos principales de la competencia.
                # En resultado se muestra el ganador y en aciertos se indica que
                # es un registro comparativo.
                filas.append([
                    competencia.get("fecha", ""),
                    "Competencia",
                    competencia.get("categoria", ""),
                    competencia.get("ganador", ""),
                    "Comparativo"
                ])

        # Se toman solo los últimos 8 registros y se invierte el orden.
        # Esto permite mostrar primero los registros más recientes.
        filas = list(reversed(filas[-8:]))

        # Se crea el contenedor de la tabla.
        # La tabla usa fondo de tarjeta y borde para separarse del fondo.
        tabla = tk.Frame(
            cont,
            bg="#241633",
            highlightbackground="#8E65C2",
            highlightthickness=1
        )

        # Se coloca la tabla dentro del contenedor principal.
        # fill="both" y expand=True permiten que ocupe el espacio disponible.
        tabla.pack(fill="both", expand=True, padx=60, pady=10)

        # Se crean los encabezados de la tabla.
        # Cada columna representa un dato del historial.
        for col, texto in enumerate([
            "Fecha",
            "Modo",
            "Categoría",
            "Resultado",
            "Aciertos"
        ]):

            # Se crea una etiqueta para cada encabezado.
            tk.Label(
                tabla,
                text=texto,
                bg="#1A1028",
                fg=BLANCO,
                font=("Arial", 10, "bold"),
                pady=8
            ).grid(
                row=0,
                column=col,
                sticky="nsew"
            )

        # Si no existen registros para el usuario actual, se muestra un mensaje.
        if not filas:
            tk.Label(
                tabla,
                text="Aún no hay registros guardados.",
                bg="#241633",
                fg=TEXTO_SEC,
                font=("Arial", 12),
                pady=35
            ).grid(
                row=1,
                column=0,
                columnspan=5,
                sticky="nsew"
            )

        # Si existen registros, se agregan las filas correspondientes a la tabla.
        else:
            # Se recorre cada fila de datos.
            # start=1 permite comenzar debajo de los encabezados.
            for fila_i, valores in enumerate(filas, start=1):

                # Se recorre cada valor de la fila.
                for col, valor in enumerate(valores):

                    # Se crea una etiqueta para cada celda de la tabla.
                    tk.Label(
                        tabla,
                        text=str(valor),
                        bg="#241633",
                        fg=TEXTO_SEC,
                        font=("Arial", 9),
                        pady=7
                    ).grid(
                        row=fila_i,
                        column=col,
                        sticky="nsew"
                    )

        # Se configura el peso de cada columna para que todas tengan
        # un ancho proporcional dentro de la tabla.
        for col in range(5):
            tabla.grid_columnconfigure(col, weight=1)

        # Botón para regresar al dashboard o menú principal del usuario.
        boton_secundario(
            cont,
            "Volver al Dashboard",
            master.mostrar_dashboard
        ).pack(pady=10)

