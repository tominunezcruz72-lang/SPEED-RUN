
"""Pantalla de retroalimentación.

Este archivo contiene la clase PantallaRetroalimentacion, que representa la
pantalla donde se informa al usuario si su respuesta fue correcta o incorrecta
dentro del sistema Ñötho Digital.

Desde esta pantalla se muestra la respuesta seleccionada por el jugador, la
respuesta correcta, una explicación de apoyo y las opciones para continuar con
la siguiente pregunta, finalizar la ronda o volver al menú principal.
"""

# Se importa tkinter, librería utilizada para crear interfaces gráficas en Python.
import tkinter as tk

# Se importan componentes personalizados de la interfaz.
# Estos permiten mantener el mismo diseño visual en todas las pantallas.
from componentes_ui import (
    encabezado,          # Crea el encabezado superior de la pantalla.
    pagina,              # Crea el contenedor principal de la pantalla.
    boton_principal,     # Crea botones principales para acciones importantes.
    boton_secundario,    # Crea botones secundarios para navegación.
    recurso_visual       # Permite mostrar imágenes o íconos dentro de la pantalla.
)

# Se importan colores y estilos definidos en el archivo de configuración.
# Esto ayuda a conservar la identidad visual del sistema.
from configuracion import (
    FONDO,        # Color de fondo principal.
    TARJETA,      # Color de fondo de las tarjetas.
    BLANCO,       # Color del texto principal.
    TEXTO_SEC,    # Color para textos secundarios o explicativos.
    VERDE,        # Color utilizado para indicar una respuesta correcta.
    ROJO,         # Color utilizado para indicar una respuesta incorrecta.
    AMARILLO,     # Color usado para resaltar la respuesta correcta.
    BORDE         # Color del borde de las tarjetas.
)

class PantallaRetroalimentacion(tk.Frame):
    """Pantalla donde se muestra la retroalimentación de una respuesta.

    Esta clase hereda de tk.Frame, por lo que funciona como un contenedor
    gráfico dentro de la ventana principal de la aplicación.

    Su función es mostrar si la respuesta del usuario fue correcta o incorrecta,
    presentar la respuesta correcta y permitir avanzar en el flujo del juego.
    """

    def __init__(self, master, estado):
        """Constructor de la pantalla de retroalimentación.

        Parámetros:
            master: Ventana o controlador principal de la aplicación.
                    Permite cambiar de pantalla mediante métodos como
                    mostrar_pregunta(), mostrar_dashboard(),
                    mostrar_turno(), mostrar_resultados() o
                    mostrar_resultados_competencia().

            estado: Objeto que almacena la información actual de la partida,
                    como la última respuesta, si fue correcta, la explicación,
                    el modo de juego, el turno actual y el historial de respuestas.
        """

        # Se inicializa la clase padre tk.Frame.
        # Esto convierte a PantallaRetroalimentacion en una pantalla gráfica funcional.
        super().__init__(master)

        # Se guarda el estado recibido para consultar y modificar datos del juego.
        self.estado = estado

        # Se coloca el encabezado superior de la pantalla.
        # El texto "retroalimentacion" indica la sección actual.
        encabezado(self, "retroalimentacion")

        # Se crea el contenedor principal donde se colocarán todos los elementos.
        cont = pagina(self)

        # Se define el texto que se mostrará dependiendo de si la respuesta
        # fue correcta o incorrecta.
        texto = (
            "¡Respuesta correcta!"
            if estado.ultima_correcta
            else "Respuesta incorrecta"
        )

        # Se define el color del mensaje.
        # Verde si la respuesta fue correcta y rojo si fue incorrecta.
        color = VERDE if estado.ultima_correcta else ROJO

        # Se define la imagen de retroalimentación.
        # Se usa una imagen diferente para respuestas correctas e incorrectas.
        archivo_retro = (
            "retro_correcto.png"
            if estado.ultima_correcta
            else "retro_incorrecto.png"
        )

        # Se muestra la imagen correspondiente al resultado de la respuesta.
        recurso_visual(
            cont,
            archivo_retro,
            110,
            90,
            "RESULTADO",
            FONDO
        ).pack(pady=(35, 10))

        # Se muestra el mensaje principal de retroalimentación.
        tk.Label(
            cont,
            text=texto,
            bg="#1A1028",
            fg=color,
            font=("Arial", 28, "bold")
        ).pack(pady=(0, 20))

        # Se crea una caja visual para mostrar los detalles de la respuesta.
        # Incluye la respuesta del usuario, la respuesta correcta y la explicación.
        caja = tk.Frame(
            cont,
            bg="#241633",
            highlightbackground="#8E65C2",
            highlightthickness=1,
            padx=30,
            pady=25
        )

        # Se coloca la caja dentro del contenedor principal.
        caja.pack(fill="x", padx=180)

        # Se obtiene la última respuesta registrada en la lista de respuestas.
        # Esta información se usa para mostrar la respuesta correcta.
        ultima = estado.respuestas[-1]

        # Se muestra la respuesta que eligió el usuario.
        tk.Label(
            caja,
            text=f"Tu respuesta: {estado.ultima_respuesta}",
            bg="#241633",
            fg=BLANCO,
            font=("Arial", 13, "bold")
        ).pack(pady=5)

        # Se muestra la respuesta correcta de la pregunta.
        tk.Label(
            caja,
            text=f"Respuesta correcta: {ultima['correcta']}",
            bg="#241633",
            fg=AMARILLO,
            font=("Arial", 13, "bold")
        ).pack(pady=5)

        # Se muestra una explicación relacionada con la pregunta respondida.
        # El texto se ajusta con wraplength para evitar que se salga de la caja.
        tk.Label(
            caja,
            text=estado.ultima_explicacion,
            bg="#241633",
            fg=TEXTO_SEC,
            font=("Arial", 11),
            wraplength=780
        ).pack(pady=10)

        # Se crea un contenedor inferior para los botones de acción.
        acciones = tk.Frame(cont, bg=cont.cget("bg"), bd=0, highlightthickness=0)
        acciones.pack(pady=25)

        # Si todavía hay preguntas disponibles, se muestra el botón
        # para continuar con la siguiente pregunta.
        if estado.hay_siguiente():
            boton_principal(
                acciones,
                "Siguiente pregunta",
                self.siguiente
            ).pack(side="left", padx=8)

        # Si ya no hay más preguntas, se muestra el botón para finalizar la ronda.
        else:
            boton_principal(
                acciones,
                "Finalizar ronda",
                self.finalizar
            ).pack(side="left", padx=8)

        # Botón para volver al menú principal sin continuar la partida.
        boton_secundario(
            acciones,
            "Volver al menú",
            master.mostrar_dashboard
        ).pack(side="left", padx=8)

    def siguiente(self):
        """Avanza a la siguiente pregunta de la ronda.

        Este método se ejecuta cuando el usuario presiona el botón
        "Siguiente pregunta". Actualiza el índice de pregunta en el estado
        del juego y muestra nuevamente la pantalla de pregunta.
        """

        # Se avanza internamente a la siguiente pregunta.
        self.estado.siguiente_pregunta()

        # Se muestra la pantalla de pregunta con el nuevo contenido.
        self.master.mostrar_pregunta()

    def finalizar(self):
        """Finaliza la ronda actual y dirige al usuario a los resultados.

        Este método se ejecuta cuando ya no hay más preguntas disponibles.
        Su comportamiento cambia dependiendo del modo de juego.

        En modo competencia:
            - Guarda el turno del jugador actual.
            - Si terminó el jugador 1, inicia el turno del jugador 2.
            - Si ya terminaron ambos jugadores, guarda la competencia y muestra
              los resultados de competencia.

        En modo individual:
            - Guarda la partida individual.
            - Muestra la pantalla de resultados.
        """

        # Si el modo de juego es competencia, se guarda el turno actual.
        if self.estado.modo == "competencia":
            self.estado.guardar_turno_competencia()

            # Si terminó el turno del jugador 1, se prepara el turno del jugador 2.
            if self.estado.turno_actual == 1:
                self.estado.iniciar_turno_2()

                # Se muestra la pantalla de turno para indicar que jugará
                # el segundo participante.
                self.master.mostrar_turno()
                return

            # Si ya terminó el turno del jugador 2, se guarda la competencia completa.
            self.estado.guardar_competencia()

            # Se muestran los resultados finales de la competencia.
            self.master.mostrar_resultados_competencia()
            return

        # Si el modo es individual, se guarda la partida del usuario.
        self.estado.guardar_partida()

        # Se muestran los resultados finales de la partida individual.
        self.master.mostrar_resultados()
