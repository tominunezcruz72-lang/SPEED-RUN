"""Pantalla de pregunta.

Este archivo contiene la clase PantallaPregunta, que representa la pantalla
donde el usuario responde cada una de las preguntas de la partida dentro del
sistema Ñötho Digital.

Desde esta pantalla se muestra la categoría seleccionada, el número de pregunta,
el tiempo restante, el texto de la pregunta y las opciones de respuesta. También
permite abandonar la partida o enviar la respuesta seleccionada.
"""

# Se importa random para mezclar el orden de las opciones de respuesta.
import random

# Se importa tkinter, librería utilizada para crear interfaces gráficas en Python.
import tkinter as tk

# Se importa messagebox para mostrar advertencias al usuario.
from tkinter import messagebox

# Se importan componentes personalizados de la interfaz.
# Estos permiten mantener el mismo estilo visual en las distintas pantallas.
from componentes_ui import (
    encabezado,          # Crea el encabezado superior de la pantalla.
    pagina,              # Crea el contenedor principal de la pantalla.
    boton_principal,     # Crea botones principales para acciones importantes.
    boton_secundario,    # Crea botones secundarios para navegación.
    recurso_visual       # Permite mostrar imágenes o íconos dentro de la pantalla.
)

# Se importan colores, estilos y valores generales desde el archivo de configuración.
# Esto permite conservar la identidad visual y controlar el tiempo por pregunta.
from configuracion import (
    FONDO,                    # Color de fondo principal.
    TARJETA,                  # Color de fondo de la tarjeta de pregunta.
    FONDO_PANEL,              # Color de fondo para las opciones.
    MORADO,                   # Color usado al seleccionar una opción.
    BLANCO,                   # Color del texto principal.
    TEXTO_SEC,                # Color para textos secundarios.
    AMARILLO,                 # Color usado para resaltar el temporizador.
    TIEMPO_POR_PREGUNTA,      # Tiempo disponible para responder cada pregunta.
    BORDE                     # Color del borde de las tarjetas.
)

class PantallaPregunta(tk.Frame):
    """Pantalla donde se muestra y responde una pregunta del juego.

    Esta clase hereda de tk.Frame, por lo que funciona como un contenedor
    gráfico dentro de la ventana principal de la aplicación.

    Su función es presentar una pregunta con sus opciones, controlar el tiempo
    disponible para responder y registrar la respuesta del usuario.
    """

    def __init__(self, master, estado):
        """Constructor de la pantalla de pregunta.

        Parámetros:
            master: Ventana o controlador principal de la aplicación.
                    Permite cambiar de pantalla mediante métodos como
                    mostrar_dashboard(), mostrar_resultados() o
                    mostrar_retroalimentacion().

            estado: Objeto que almacena la información actual de la partida,
                    como categoría, modo de juego, turno, preguntas, respuestas
                    y puntaje.
        """

        # Se inicializa la clase padre tk.Frame.
        # Esto convierte a PantallaPregunta en una pantalla gráfica funcional.
        super().__init__(master)

        # Se guarda el estado recibido para consultar y modificar datos del juego.
        self.estado = estado

        # Variable que almacenará la opción seleccionada por el usuario.
        self.respuesta = tk.StringVar(value="")

        # Se inicializa el contador de tiempo usando el valor definido
        # en el archivo de configuración.
        self.segundos = TIEMPO_POR_PREGUNTA

        # Variable de control para saber si la pregunta ya fue respondida
        # o si el tiempo ya terminó.
        self.terminada = False

        # Se coloca el encabezado superior de la pantalla.
        # El texto "partida" indica que el usuario está dentro del juego.
        encabezado(self, "pregunta")

        # Se crea el contenedor principal donde se colocarán todos los elementos.
        cont = pagina(self)

        # Se obtiene la pregunta actual desde el estado del juego.
        pregunta = estado.pregunta_actual()

        # Si ya no hay preguntas disponibles, se muestra la pantalla de resultados.
        if pregunta is None:
            master.mostrar_resultados()
            return

        # Se crea una sección superior para mostrar información de la partida.
        superior = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        superior.pack(fill="x", padx=60, pady=(22, 8))

        # Variable para mostrar el turno del jugador en modo competencia.
        turno = ""

        # Si el juego está en modo competencia, se obtiene el nombre del jugador
        # correspondiente al turno actual.
        if estado.modo == "competencia":
            nombre = estado.jugador_1 if estado.turno_actual == 1 else estado.jugador_2
            turno = f" | Jugador: {nombre}"

        # Se muestra la categoría actual y, en competencia, el jugador en turno.
        tk.Label(
            superior,
            text=f"Categoría: {estado.categoria}{turno}",
            bg="#1A1028",
            fg=TEXTO_SEC,
            font=("Arial", 11, "bold")
        ).pack(side="left")

        # Se muestra el número de pregunta actual y el total de preguntas.
        tk.Label(
            superior,
            text=f"Pregunta {estado.indice_pregunta + 1}/{len(estado.preguntas_ronda)}",
            bg="#1A1028",
            fg=BLANCO,
            font=("Arial", 11, "bold")
        ).pack(side="left", padx=50)

        # Se crea la etiqueta del reloj, donde se mostrará el tiempo restante.
        self.reloj = tk.Label(
            superior,
            text="",
            bg="#1A1028",
            fg=AMARILLO,
            font=("Arial", 12, "bold")
        )

        # Se coloca el reloj en el lado derecho de la sección superior.
        self.reloj.pack(side="right")

        # Se crea una tarjeta visual que contiene la pregunta y sus opciones.
        tarjeta = tk.Frame(
            cont,
            bg="#241633",
            highlightbackground="#8E65C2",
            highlightthickness=1,
            padx=24,
            pady=20
        )

        # Se coloca la tarjeta dentro del contenedor principal.
        tarjeta.pack(fill="x", padx=80, pady=20)

        # Se muestra un ícono representativo de pregunta.
        recurso_visual(
            tarjeta,
            "icono_pregunta.png",
            55,
            55,
            "PREGUNTA",
            TARJETA
        ).pack(pady=(0, 8))

        # Se muestra el texto de la pregunta actual.
        tk.Label(
            tarjeta,
            text=pregunta["pregunta"],
            bg="#241633",
            fg=BLANCO,
            font=("Arial", 18, "bold"),
            wraplength=900
        ).pack(pady=(0, 18))

        # Se obtiene la lista de opciones de respuesta.
        opciones = list(pregunta["opciones"])

        # Se mezclan las opciones para que no siempre aparezcan en el mismo orden.
        random.shuffle(opciones)

        # Se crea un contenedor para organizar las opciones de respuesta.
        caja_opciones = tk.Frame(tarjeta, bg=tarjeta.cget("bg"), bd=0, highlightthickness=0)
        caja_opciones.pack()

        # Se crean los botones de opción para cada respuesta disponible.
        for indice, opcion in enumerate(opciones):

            # Cada opción se muestra como un Radiobutton con apariencia de botón.
            # Todas las opciones comparten la variable self.respuesta.
            tk.Radiobutton(
                caja_opciones,
                text=opcion,
                variable=self.respuesta,
                value=opcion,
                indicatoron=False,
                width=34,
                height=2,
                bg="#1A1028",
                fg=BLANCO,
                selectcolor=MORADO,
                activebackground=MORADO,
                activeforeground=BLANCO,
                relief="flat",
                cursor="hand2",
                font=("Arial", 10, "bold")
            ).grid(
                row=indice // 2,
                column=indice % 2,
                padx=10,
                pady=8
            )

        # Se crea un contenedor inferior para los botones de acción.
        acciones = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        acciones.pack(pady=12)

        # Botón para abandonar la partida y regresar al dashboard.
        boton_secundario(
            acciones,
            "Abandonar",
            master.mostrar_dashboard
        ).pack(side="left", padx=8)

        # Botón para enviar la respuesta seleccionada.
        # Ejecuta el método responder().
        boton_principal(
            acciones,
            "Responder",
            self.responder
        ).pack(side="left", padx=8)

        # Se inicia el conteo regresivo de la pregunta.
        self.contar()

    def contar(self):
        """Controla el temporizador de la pregunta.

        Este método actualiza el reloj cada segundo. Si el tiempo llega a cero,
        marca la pregunta como terminada, registra una respuesta vacía y cambia
        a la pantalla de retroalimentación.
        """

        # Si la pregunta ya terminó, se detiene el conteo.
        if self.terminada:
            return

        # Se actualiza el texto del reloj con los segundos restantes.
        self.reloj.config(text=f"Tiempo: {self.segundos} s")

        # Si el tiempo llega a cero, se registra la pregunta como no respondida.
        if self.segundos <= 0:
            self.terminada = True

            # Se registra una respuesta automática como "Sin respuesta".
            self.estado.responder("Sin respuesta")

            # Se cambia a la pantalla de retroalimentación.
            self.master.mostrar_retroalimentacion()
            return

        # Se disminuye el contador en un segundo.
        self.segundos -= 1

        # Se programa una nueva llamada a este mismo método después de 1 segundo.
        self.after(1000, self.contar)

    def responder(self):
        """Registra la respuesta seleccionada por el usuario.

        Este método se ejecuta cuando el usuario presiona el botón "Responder".
        Primero valida que la pregunta no haya terminado y que exista una opción
        seleccionada. Después guarda la respuesta y muestra la retroalimentación.
        """

        # Si la pregunta ya terminó, se evita registrar otra respuesta.
        if self.terminada:
            return

        # Si el usuario no seleccionó ninguna opción, se muestra una advertencia.
        if not self.respuesta.get():
            messagebox.showwarning(
                "Sin respuesta",
                "Selecciona una opción."
            )
            return

        # Se marca la pregunta como terminada para detener el temporizador.
        self.terminada = True

        # Se registra la respuesta seleccionada en el estado del juego.
        self.estado.responder(self.respuesta.get())

        # Se cambia a la pantalla de retroalimentación.
        self.master.mostrar_retroalimentacion()
