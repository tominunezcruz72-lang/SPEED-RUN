# -*- coding: utf-8 -*-
"""Estado central de la aplicación."""

from datetime import datetime

from configuracion import QUESTIONS_FILE, USERS_FILE, GAMES_FILE, COMPETITIONS_FILE
from almacenamiento import leer_json, guardar_json
from logica_juego import (
    seleccionar_preguntas,
    seleccionar_preguntas_competencia,
    evaluar_respuesta,
    puntos_por_respuesta,
    calcular_ganador
)


class EstadoApp:
    """Guarda usuario, partida, competencia, dificultad y resultados."""

    def __init__(self):
        self.preguntas = leer_json(QUESTIONS_FILE, {})
        self.usuarios = leer_json(USERS_FILE, {})
        self.partidas = leer_json(GAMES_FILE, [])
        self.competencias = leer_json(COMPETITIONS_FILE, [])

        self.usuario_actual = None
        self.modo = "individual"
        self.categoria = ""
        self.dificultad = "Fácil"

        self.preguntas_ronda = []
        self.indice_pregunta = 0
        self.puntaje = 0
        self.aciertos = 0
        self.errores = 0
        self.respuestas = []
        self.extremo_fallado = False

        self.ultima_respuesta = ""
        self.ultima_correcta = False
        self.ultima_explicacion = ""

        self.jugador_1 = ""
        self.jugador_2 = ""
        self.turno_actual = 1
        self.preguntas_competencia_j1 = []
        self.preguntas_competencia_j2 = []
        self.resultados_competencia = {}

    def iniciar_sesion(self, correo):
        """Crea o carga usuario."""
        if correo not in self.usuarios:
            self.usuarios[correo] = {
                "correo": correo,
                "nombre": correo.split("@")[0],
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "partidas_jugadas": 0,
                "mejor_puntaje": 0
            }
            guardar_json(USERS_FILE, self.usuarios)

        self.usuario_actual = self.usuarios[correo]

    def iniciar_individual(self, categoria, dificultad=None):
        """Inicia partida individual con categoría y dificultad."""
        self.modo = "individual"
        self.categoria = categoria
        self.dificultad = dificultad or self.dificultad or "Fácil"

        self.preguntas_ronda = seleccionar_preguntas(
            self.preguntas,
            categoria,
            self.dificultad
        )

        self._reiniciar_ronda()

    def iniciar_competencia(self, jugador_1, jugador_2, categoria, dificultad=None):
        """Inicia competencia local con preguntas diferentes para cada jugador."""
        self.modo = "competencia"
        self.jugador_1 = jugador_1
        self.jugador_2 = jugador_2
        self.categoria = categoria
        self.dificultad = dificultad or self.dificultad or "Fácil"
        self.turno_actual = 1
        self.resultados_competencia = {}

        j1, j2 = seleccionar_preguntas_competencia(
            self.preguntas,
            categoria,
            self.dificultad
        )

        self.preguntas_competencia_j1 = j1
        self.preguntas_competencia_j2 = j2
        self.preguntas_ronda = list(self.preguntas_competencia_j1)

        self._reiniciar_ronda()

    def iniciar_turno_2(self):
        """Inicia el segundo turno con preguntas diferentes."""
        self.turno_actual = 2
        self.preguntas_ronda = list(self.preguntas_competencia_j2)
        self._reiniciar_ronda()

    def _reiniciar_ronda(self):
        """Reinicia contadores de ronda."""
        self.indice_pregunta = 0
        self.puntaje = 0
        self.aciertos = 0
        self.errores = 0
        self.respuestas = []
        self.extremo_fallado = False
        self.ultima_respuesta = ""
        self.ultima_correcta = False
        self.ultima_explicacion = ""

    def pregunta_actual(self):
        """Regresa la pregunta actual."""
        if 0 <= self.indice_pregunta < len(self.preguntas_ronda):
            return self.preguntas_ronda[self.indice_pregunta]

        return None

    def responder(self, respuesta):
        """Evalúa y guarda respuesta."""
        pregunta = self.pregunta_actual()

        if pregunta is None:
            return

        correcta = evaluar_respuesta(pregunta, respuesta)

        self.ultima_respuesta = respuesta
        self.ultima_correcta = correcta
        self.ultima_explicacion = pregunta.get("explicacion", "")

        self.puntaje += puntos_por_respuesta(correcta)

        if correcta:
            self.aciertos += 1
        else:
            self.errores += 1

            # En dificultad extremo no se permite fallar.
            if self.dificultad.lower() == "extremo":
                self.extremo_fallado = True

        self.respuestas.append({
            "pregunta": pregunta.get("pregunta", ""),
            "respuesta": respuesta,
            "correcta": pregunta.get("correcta", ""),
            "es_correcta": correcta,
            "dificultad": self.dificultad,
            "categoria": self.categoria
        })

    def hay_siguiente(self):
        """Indica si hay más preguntas."""
        if self.extremo_fallado:
            return False

        return self.indice_pregunta + 1 < len(self.preguntas_ronda)

    def siguiente_pregunta(self):
        """Avanza a la siguiente pregunta."""
        self.indice_pregunta += 1

    def guardar_partida(self):
        """Guarda partida individual."""
        if not self.usuario_actual:
            return

        registro = {
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "modo": "individual",
            "usuario": self.usuario_actual["correo"],
            "categoria": self.categoria,
            "dificultad": self.dificultad,
            "puntaje": self.puntaje,
            "aciertos": self.aciertos,
            "errores": self.errores,
            "total": len(self.preguntas_ronda),
            "extremo_fallado": self.extremo_fallado,
            "respuestas": self.respuestas
        }

        self.partidas.append(registro)
        guardar_json(GAMES_FILE, self.partidas)

        correo = self.usuario_actual["correo"]
        self.usuarios[correo]["partidas_jugadas"] = self.usuarios[correo].get("partidas_jugadas", 0) + 1
        self.usuarios[correo]["mejor_puntaje"] = max(
            self.usuarios[correo].get("mejor_puntaje", 0),
            self.puntaje
        )

        guardar_json(USERS_FILE, self.usuarios)
        self.usuario_actual = self.usuarios[correo]

    def guardar_turno_competencia(self):
        """Guarda resultado temporal del turno."""
        nombre = self.jugador_1 if self.turno_actual == 1 else self.jugador_2

        self.resultados_competencia[f"jugador_{self.turno_actual}"] = {
            "nombre": nombre,
            "puntaje": self.puntaje,
            "aciertos": self.aciertos,
            "errores": self.errores,
            "total": len(self.preguntas_ronda),
            "dificultad": self.dificultad,
            "extremo_fallado": self.extremo_fallado,
            "respuestas": self.respuestas
        }

    def guardar_competencia(self):
        """Guarda competencia completa."""
        j1 = self.resultados_competencia.get("jugador_1", {})
        j2 = self.resultados_competencia.get("jugador_2", {})

        registro = {
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "modo": "competencia_local",
            "usuario": self.usuario_actual["correo"] if self.usuario_actual else "",
            "categoria": self.categoria,
            "dificultad": self.dificultad,
            "jugador_1": j1,
            "jugador_2": j2,
            "ganador": calcular_ganador(j1, j2)
        }

        self.competencias.append(registro)
        guardar_json(COMPETITIONS_FILE, self.competencias)

    def ganador_competencia(self):
        """Regresa ganador."""
        return calcular_ganador(
            self.resultados_competencia.get("jugador_1", {}),
            self.resultados_competencia.get("jugador_2", {})
        )
