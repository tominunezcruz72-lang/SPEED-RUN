# -*- coding: utf-8 -*-
"""Lógica del juego: preguntas, respuestas, dificultad y ganador."""

import random
from configuracion import PREGUNTAS_POR_PARTIDA, PUNTOS_POR_ACIERTO


DIFICULTADES = ("Fácil", "Medio", "Difícil", "Extremo")


def _id_pregunta(pregunta, indice=0):
    """Obtiene un identificador único para evitar preguntas repetidas."""
    if isinstance(pregunta, dict):
        return pregunta.get("id") or pregunta.get("pregunta") or str(indice)
    return str(indice)


def obtener_preguntas_por_dificultad(todas_las_preguntas, categoria, dificultad="Fácil"):
    """Regresa las preguntas de una categoría filtradas por dificultad."""
    lista = list(todas_las_preguntas.get(categoria, []))

    if dificultad:
        filtradas = [
            p for p in lista
            if p.get("dificultad", "Fácil").lower() == dificultad.lower()
        ]
    else:
        filtradas = lista

    return filtradas


def seleccionar_preguntas(
    todas_las_preguntas,
    categoria,
    dificultad="Fácil",
    cantidad=PREGUNTAS_POR_PARTIDA,
    evitar_ids=None
):
    """
    Selecciona preguntas aleatorias sin repetir.

    - Filtra por categoría.
    - Filtra por dificultad.
    - Evita preguntas repetidas usando el campo id.
    - Si recibe evitar_ids, no selecciona preguntas ya usadas por otro jugador.
    """

    evitar_ids = set(evitar_ids or [])
    lista = obtener_preguntas_por_dificultad(todas_las_preguntas, categoria, dificultad)

    # Elimina duplicados internos.
    unicas = []
    vistos = set()

    for i, pregunta in enumerate(lista):
        pid = _id_pregunta(pregunta, i)

        if pid in vistos:
            continue

        if pid in evitar_ids:
            continue

        vistos.add(pid)
        unicas.append(pregunta)

    random.shuffle(unicas)

    return unicas[:cantidad]


def seleccionar_preguntas_competencia(
    todas_las_preguntas,
    categoria,
    dificultad="Fácil",
    cantidad=PREGUNTAS_POR_PARTIDA
):
    """
    Selecciona preguntas diferentes para cada jugador.

    Jugador 1 recibe un grupo.
    Jugador 2 recibe otro grupo evitando las preguntas del jugador 1.
    """

    jugador_1 = seleccionar_preguntas(
        todas_las_preguntas,
        categoria,
        dificultad,
        cantidad
    )

    ids_j1 = {_id_pregunta(p, i) for i, p in enumerate(jugador_1)}

    jugador_2 = seleccionar_preguntas(
        todas_las_preguntas,
        categoria,
        dificultad,
        cantidad,
        evitar_ids=ids_j1
    )

    # Si no alcanzan preguntas diferentes, se completa con otras no repetidas dentro del mismo jugador.
    if len(jugador_2) < cantidad:
        faltan = cantidad - len(jugador_2)
        ids_j2 = {_id_pregunta(p, i) for i, p in enumerate(jugador_2)}
        extra = seleccionar_preguntas(
            todas_las_preguntas,
            categoria,
            dificultad,
            cantidad,
            evitar_ids=ids_j2
        )
        jugador_2.extend(extra[:faltan])

    return jugador_1, jugador_2


def evaluar_respuesta(pregunta, respuesta):
    """Devuelve True si la respuesta es correcta."""
    return respuesta == pregunta.get("correcta")


def puntos_por_respuesta(es_correcta):
    """Devuelve puntos ganados."""
    return PUNTOS_POR_ACIERTO if es_correcta else 0


def calcular_ganador(jugador_1, jugador_2):
    """Calcula ganador por puntaje, aciertos y errores."""
    if jugador_1.get("puntaje", 0) > jugador_2.get("puntaje", 0):
        return jugador_1.get("nombre", "Jugador 1")

    if jugador_2.get("puntaje", 0) > jugador_1.get("puntaje", 0):
        return jugador_2.get("nombre", "Jugador 2")

    if jugador_1.get("aciertos", 0) > jugador_2.get("aciertos", 0):
        return jugador_1.get("nombre", "Jugador 1")

    if jugador_2.get("aciertos", 0) > jugador_1.get("aciertos", 0):
        return jugador_2.get("nombre", "Jugador 2")

    # Si empatan en aciertos, gana quien tuvo menos errores.
    if jugador_1.get("errores", 0) < jugador_2.get("errores", 0):
        return jugador_1.get("nombre", "Jugador 1")

    if jugador_2.get("errores", 0) < jugador_1.get("errores", 0):
        return jugador_2.get("nombre", "Jugador 2")

    return "Empate"
