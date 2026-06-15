"""Pantalla de instrucciones.

Este archivo contiene la clase PantallaInstrucciones, que representa la pantalla
donde se muestran las reglas básicas antes de iniciar una partida en el sistema
Ñötho Digital.

Desde esta pantalla el usuario puede consultar el modo de juego seleccionado,
la categoría elegida, la cantidad de preguntas de la ronda y las indicaciones
principales para responder correctamente durante la partida.
"""

# Se importa tkinter, librería utilizada para crear interfaces gráficas en Python.
import tkinter as tk

# Se importan componentes personalizados de la interfaz.
# Estos permiten mantener el mismo diseño visual en las distintas pantallas.
from componentes_ui import (
    encabezado,          # Crea el encabezado superior de la pantalla.
    pagina,              # Crea el contenedor principal de la pantalla.
    titulo,              # Crea el título principal.
    boton_principal,     # Crea botones principales para acciones importantes.
    boton_secundario,    # Crea botones secundarios para navegación.
    recurso_visual       # Permite mostrar imágenes o íconos dentro de la pantalla.
)

# Se importan colores y estilos definidos en el archivo de configuración.
# Esto ayuda a conservar la identidad visual del sistema.
from configuracion import FONDO, TARJETA, BLANCO, MORADO_CLARO, BORDE

class PantallaInstrucciones(tk.Frame):
    """Pantalla donde se muestran las instrucciones del juego.

    Esta clase hereda de tk.Frame, por lo que funciona como un contenedor
    gráfico dentro de la ventana principal de la aplicación.

    Su función es presentar al usuario las reglas básicas de la partida antes
    de comenzar a responder preguntas.
    """

    def __init__(self, master, estado):
        """Constructor de la pantalla de instrucciones.

        Parámetros:
            master: Ventana o controlador principal de la aplicación.
                    Permite cambiar de pantalla mediante métodos como
                    mostrar_categorias() o mostrar_pregunta().

            estado: Objeto que almacena la información actual del juego, como
                    el modo seleccionado, la categoría elegida y las preguntas
                    que se usarán en la ronda.
        """

        # Se inicializa la clase padre tk.Frame.
        # Esto convierte a PantallaInstrucciones en una pantalla gráfica funcional.
        super().__init__(master)

        # Se coloca el encabezado superior de la pantalla.
        # El texto "instrucciones" indica que el usuario está en esta sección.
        encabezado(self, "instrucciones")

        # Se crea el contenedor principal donde se colocarán todos los elementos.
        cont = pagina(self)

        # Se muestra el título principal de la pantalla.
        titulo(cont, "Instrucciones").pack(pady=(35, 8))

        # Se determina el nombre del modo de juego que será mostrado al usuario.
        # Si el modo guardado en el estado es competencia, se muestra
        # "Competencia local"; de lo contrario, se muestra "Individual".
        modo = (
            "Competencia local"
            if estado.modo == "competencia"
            else "Individual"
        )

        # Se muestra una etiqueta con el resumen de la partida.
        # Incluye el modo de juego, la categoría seleccionada y la cantidad
        # de preguntas disponibles para la ronda.
        tk.Label(
            cont,
            text=(
                f"Modo: {modo} | "
                f"Categoría: {estado.categoria} | "
                f"Preguntas: {len(estado.preguntas_ronda)}"
            ),
            bg="#1A1028",
            fg=MORADO_CLARO,
            font=("Arial", 13, "bold")
        ).pack(pady=(0, 20))

        # Se crea una caja visual donde se colocan los íconos y el texto de
        # instrucciones. Usa fondo de tarjeta y borde para destacarse.
        caja = tk.Frame(
            cont,
            bg=cont.cget("bg"),
            bd=0,
            highlightthickness=0,
            padx=20,
            pady=10
        )

        # Se coloca la caja dentro del contenedor principal.
        caja.pack(padx=180, fill="x")

        # Se crea un contenedor interno para colocar los íconos de instrucciones.
        iconos = tk.Frame(caja, bg=caja.cget("bg"), bd=0, highlightthickness=0)
        iconos.pack(pady=(0, 12))

        # Se muestra el ícono relacionado con el tiempo.
        # Representa que el jugador debe responder antes de que termine el tiempo.
        recurso_visual(
            iconos,
            "icono_tiempo.png",
            60,
            60,
            "TIEMPO",
            TARJETA
        ).pack(side="left", padx=10)

        # Se muestra el ícono relacionado con los puntos.
        # Representa que las respuestas correctas suman puntaje.
        recurso_visual(
            iconos,
            "icono_puntos.png",
            60,
            60,
            "PUNTOS",
            TARJETA
        ).pack(side="left", padx=10)

        # Se muestra el ícono relacionado con las preguntas.
        # Representa la dinámica principal del juego.
        recurso_visual(
            iconos,
            "icono_preguntas.png",
            60,
            60,
            "PREGUNTAS",
            TARJETA
        ).pack(side="left", padx=10)

        # Se muestra el texto con las instrucciones generales de la partida.
        # Explica el límite de tiempo, el valor de las respuestas correctas y
        # la dinámica del modo competencia.
        tk.Label(
            caja,
            text=(
                "Responde cada pregunta antes de que termine el tiempo.\n\n"
                "Cada respuesta correcta suma 100 puntos.\n\n"
                "En competencia local, ambos jugadores responden la misma "
                "categoría y la misma cantidad de preguntas."
            ),
            bg="#241633",
            fg=BLANCO,
            font=("Arial", 13),
            justify="center"
        ).pack()

        # Se crea un contenedor inferior para los botones de navegación.
        acciones = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        acciones.pack(pady=25)

        # Botón para regresar a la pantalla de selección de categorías.
        # Ejecuta el método mostrar_categorias() del controlador principal.
        boton_secundario(
            acciones,
            "Volver",
            master.mostrar_categorias
        ).pack(side="left", padx=8)

        # Botón para comenzar la partida.
        # Ejecuta el método mostrar_pregunta() del controlador principal.
        boton_principal(
            acciones,
            "Comenzar",
            master.mostrar_pregunta
        ).pack(side="left", padx=8)
