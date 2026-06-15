# -*- coding: utf-8 -*-
"""Componentes visuales reutilizables con fondos personalizados y UI limpia."""

import json
import re
import tkinter as tk
from pathlib import Path

import configuracion as cfg

try:
    from gestor_configuracion import cargar_configuracion
except Exception:
    cargar_configuracion = None


FONDO = cfg.FONDO
FONDO_PANEL = cfg.FONDO_PANEL
TARJETA = cfg.TARJETA
MORADO = cfg.MORADO
AZUL = cfg.AZUL
BLANCO = cfg.BLANCO
TEXTO_SEC = cfg.TEXTO_SEC
BORDE = cfg.BORDE
RECURSOS_DIR = cfg.RECURSOS_DIR

AMARILLO = getattr(cfg, "AMARILLO", "#F2C230")
VERDE = getattr(cfg, "VERDE", "#03C879")
ROJO = getattr(cfg, "ROJO", "#EA5169")
MORADO_CLARO = getattr(cfg, "MORADO_CLARO", "#C386FF")

FONDOS_PANTALLAS_DIR = getattr(cfg, "FONDOS_PANTALLAS_DIR", RECURSOS_DIR / "fondos_pantallas")
TEXTURAS_DIR = getattr(cfg, "TEXTURAS_DIR", RECURSOS_DIR / "texturas")

# Colores tipo vidrio. Tkinter no tiene transparencia real por widget,
# por eso se usa una apariencia oscura, delgada y elegante para no tapar tanto el fondo.
GLASS_BG = "#1A1028"
GLASS_BG_2 = "#241633"
GLASS_BG_3 = "#321D56"
GLASS_BORDER = "#8E65C2"
GLASS_BORDER_HOVER = "#F2C230"
GLASS_HOVER = "#4B2474"
GLASS_ACTIVE = "#5D2C91"

# Tkinter no ofrece transparencia real por widget. Para lograr que los
# fondos sigan visibles, los paneles se mantienen compactos, con colores
# oscuros suaves y bordes claros.
PANEL_SUAVE = GLASS_BG
PANEL_TARJETA = GLASS_BG_2
PANEL_RESALTADO = GLASS_BG_3


def fondo_limpio(padre):
    """Devuelve el fondo del padre para marcos de acomodo sin contenedor visible."""
    try:
        return padre.cget("bg")
    except Exception:
        return FONDO

def marco_limpio(padre):
    """Crea un frame de acomodo sin borde ni contenedor morado visible."""
    return tk.Frame(padre, bg=fondo_limpio(padre), bd=0, highlightthickness=0)



# =========================
# LIMPIEZA Y BÚSQUEDA
# =========================
def limpiar_ventana(ventana):
    """Borra todo lo mostrado en pantalla."""
    for widget in ventana.winfo_children():
        widget.destroy()


def _normalizar(nombre):
    nombre = Path(str(nombre)).name.lower()
    reemplazos = {
        "á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u",
        "ñ": "n", "ü": "u"
    }
    for a, b in reemplazos.items():
        nombre = nombre.replace(a, b)
    return re.sub(r"[^a-z0-9_.]+", "_", nombre).strip("_")


def _buscar_archivo_imagen(carpeta, nombre_base):
    carpeta = Path(carpeta)
    base = Path(str(nombre_base)).stem

    for ext in [".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"]:
        ruta = carpeta / f"{base}{ext}"
        if ruta.exists():
            return ruta

    ruta = carpeta / str(nombre_base)
    if ruta.exists():
        return ruta

    return None


def buscar_fondo_pantalla(ruta):
    """Busca fondo personalizado de pantalla."""
    ruta = str(ruta).strip("/").strip()
    if not ruta:
        return None

    if cargar_configuracion:
        try:
            config = cargar_configuracion()
            if not config.get("usar_fondos_personalizados", True):
                return None
        except Exception:
            pass

    encontrado = _buscar_archivo_imagen(FONDOS_PANTALLAS_DIR, ruta)
    if encontrado:
        return encontrado

    config_json = FONDOS_PANTALLAS_DIR / "fondos_pantallas.json"
    if config_json.exists():
        try:
            datos = json.loads(config_json.read_text(encoding="utf-8"))
            archivo = datos.get(ruta)
            if archivo:
                encontrado = _buscar_archivo_imagen(FONDOS_PANTALLAS_DIR, archivo)
                if encontrado:
                    return encontrado
        except Exception:
            pass

    # Fallback seguro: si faltan fondos personalizados exactos, usa el fondo base
    # del proyecto para evitar pantallas planas o negras.
    fondo_base = RECURSOS_DIR / "fondo_villa_carbon.png"
    if fondo_base.exists():
        return fondo_base

    return None


# =========================
# ESTRUCTURA DE PANTALLA
# =========================
def encabezado(padre, ruta):
    """Crea el encabezado superior con modo Simple, Normal u Oculto.

    Reglas de continuidad:
    - La ruta debe coincidir con el nombre del fondo de pantalla.
    - Modo Simple: texto corto para niños con icono.
    - Modo Normal: texto descriptivo.
    - Modo Oculto: deja sólo el botón de ajustes para no tapar fondos.
    """
    padre._ruta_pantalla = ruta
    ruta_str = str(ruta)

    iconos = {
        "inicio": "🏠",
        "login": "🔑",
        "dashboard": "🎮",
        "Menu": "🎮",
        "menu": "🎮",
        "registro_competencia": "🤝",
        "competencia": "🤝",
        "categorias": "🧩",
        "turno": "👥",
        "instrucciones": "📘",
        "pregunta": "❓",
        "partida": "❓",
        "retroalimentacion": "✅",
        "resultados": "🏆",
        "resultados_competencia": "🏅",
        "perfil": "👤",
        "historial": "📜",
        "creditos": "⭐",
        "configuracion": "⚙",
        "introduccion": "✨",
    }

    nombres_simples = {
        "inicio": "Inicio",
        "login": "Entrar",
        "dashboard": "Menú principal",
        "Menu": "Menú principal",
        "menu": "Menú principal",
        "registro_competencia": "Juego con compañero",
        "competencia": "Juego con compañero",
        "categorias": "Elige un tema",
        "turno": "Turno del jugador",
        "instrucciones": "Cómo jugar",
        "pregunta": "Pregunta",
        "partida": "Pregunta",
        "retroalimentacion": "Respuesta",
        "resultados": "Resultados",
        "resultados_competencia": "Resultados del juego",
        "perfil": "Mi perfil",
        "historial": "Mis partidas",
        "creditos": "Créditos",
        "configuracion": "Configuración",
        "introduccion": "Introducción",
    }

    nombres_normales = {
        "inicio": "Pantalla de inicio",
        "login": "Acceso de usuario",
        "dashboard": "Dashboard / menú principal",
        "Menu": "Dashboard / menú principal",
        "menu": "Dashboard / menú principal",
        "registro_competencia": "Registro de competencia local",
        "competencia": "Registro de competencia local",
        "categorias": "Selección de categoría y dificultad",
        "turno": "Cambio de turno",
        "instrucciones": "Instrucciones de juego",
        "pregunta": "Cuestionario speedrun",
        "partida": "Cuestionario speedrun",
        "retroalimentacion": "Retroalimentación de respuesta",
        "resultados": "Resultados individuales",
        "resultados_competencia": "Resultados de competencia",
        "perfil": "Perfil del usuario",
        "historial": "Historial de partidas",
        "creditos": "Créditos del proyecto",
        "configuracion": "Configuración general",
        "introduccion": "Introducción narrativa",
    }

    try:
        config = cargar_configuracion() if cargar_configuracion else {}
    except Exception:
        config = {}

    modo = str(config.get("modo_encabezado", "Simple")).strip().lower()
    if modo not in ("simple", "normal", "oculto"):
        modo = "simple"

    icono = iconos.get(ruta_str, "✨")
    texto_simple = nombres_simples.get(ruta_str, ruta_str.replace("_", " ").replace("/", "").title())
    texto_normal = nombres_normales.get(ruta_str, texto_simple)
    texto_pantalla = f"{icono} {texto_simple}" if modo == "simple" else texto_normal

    altura = 40 if modo == "oculto" else 52
    barra = tk.Frame(padre, bg="#150B24", height=altura)
    barra.pack(fill="x")
    barra.pack_propagate(False)

    def ir_configuracion():
        app = padre.winfo_toplevel()
        if hasattr(app, "mostrar_configuracion"):
            app.mostrar_configuracion()

    def ir_dashboard():
        app = padre.winfo_toplevel()
        if hasattr(app, "mostrar_dashboard"):
            app.mostrar_dashboard()

    if modo != "oculto":
        tk.Label(
            barra,
            text="Ñätho Digital" if modo == "simple" else "Ñätho Digital: Raíces y Código",
            bg="#150B24",
            fg=BLANCO,
            font=("Arial", 14 if modo == "simple" else 13, "bold")
        ).pack(side="left", padx=(20, 8))

        tk.Label(
            barra,
            text="•",
            bg="#150B24",
            fg=AMARILLO,
            font=("Arial", 15, "bold")
        ).pack(side="left", padx=4)

        tk.Label(
            barra,
            text=texto_pantalla,
            bg="#150B24",
            fg=AMARILLO,
            font=("Arial", 12, "bold")
        ).pack(side="left", padx=8)

    btn_config = tk.Button(
        barra,
        text="⚙" if modo == "oculto" else "⚙ Ajustes",
        command=ir_configuracion,
        bg=GLASS_BG_2,
        fg=BLANCO,
        activebackground=GLASS_HOVER,
        activeforeground=AMARILLO,
        relief="flat",
        bd=0,
        cursor="hand2",
        font=("Arial", 12 if modo == "oculto" else 10, "bold"),
        padx=10,
        pady=4,
        highlightbackground=GLASS_BORDER,
        highlightcolor=GLASS_BORDER,
        highlightthickness=1
    )
    btn_config.pack(side="right", padx=(6, 18))
    _aplicar_hover_boton(btn_config, GLASS_BG_2)

    # En modo simple/normal se ofrece salida rápida al menú desde pantallas internas.
    if modo != "oculto" and ruta_str not in ("dashboard", "inicio", "login", "introduccion"):
        btn_home = tk.Button(
            barra,
            text="🏠 Menú" if modo == "simple" else "Menú",
            command=ir_dashboard,
            bg=GLASS_BG_2,
            fg=BLANCO,
            activebackground=GLASS_HOVER,
            activeforeground=AMARILLO,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Arial", 10, "bold"),
            padx=10,
            pady=4,
            highlightbackground=GLASS_BORDER,
            highlightcolor=GLASS_BORDER,
            highlightthickness=1
        )
        btn_home.pack(side="right", padx=(4, 6))
        _aplicar_hover_boton(btn_home, GLASS_BG_2)

    if modo != "oculto":
        linea = tk.Frame(padre, bg=GLASS_BORDER, height=2)
        linea.pack(fill="x")


def pagina(padre):
    """Crea contenedor principal con fondo personalizado por pantalla."""
    marco = tk.Frame(padre, bg=FONDO)
    marco.pack(fill="both", expand=True)

    ruta = getattr(padre, "_ruta_pantalla", "")
    fondo_path = buscar_fondo_pantalla(ruta)

    if fondo_path:
        try:
            from PIL import Image, ImageTk

            marco._fondo_path = fondo_path
            marco._fondo_label = tk.Label(marco, bd=0)
            marco._fondo_label.place(x=0, y=0, relwidth=1, relheight=1)

            def actualizar_fondo(event=None):
                ancho = max(1, marco.winfo_width())
                alto = max(1, marco.winfo_height())
                imagen = Image.open(marco._fondo_path).convert("RGBA")
                imagen = imagen.resize((ancho, alto), Image.Resampling.LANCZOS)
                marco._fondo_tk = ImageTk.PhotoImage(imagen)
                marco._fondo_label.configure(image=marco._fondo_tk)
                marco._fondo_label.lower()

            marco.bind("<Configure>", actualizar_fondo)
            marco.after(100, actualizar_fondo)

        except Exception as error:
            print("No se pudo cargar fondo de pantalla:", fondo_path, error)

    return marco


# =========================
# TEXTOS
# =========================
def titulo(padre, texto):
    """Crea título principal compacto para no cubrir el fondo."""
    return tk.Label(
        padre,
        text=texto,
        bg=GLASS_BG,
        fg=BLANCO,
        font=("Arial", 24, "bold"),
        padx=14,
        pady=4
    )


def subtitulo(padre, texto):
    """Crea subtítulo compacto con buena lectura."""
    return tk.Label(
        padre,
        text=texto,
        bg=GLASS_BG,
        fg=TEXTO_SEC,
        font=("Arial", 12),
        padx=12,
        pady=4
    )


# =========================
# BOTONES GLASS
# =========================
def _aplicar_hover_boton(btn, normal_bg, normal_fg=BLANCO, hover_bg=GLASS_HOVER, hover_fg=AMARILLO):
    def entrar(event):
        btn.configure(
            bg=hover_bg,
            fg=hover_fg,
            highlightbackground=GLASS_BORDER_HOVER,
            highlightcolor=GLASS_BORDER_HOVER
        )

    def salir(event):
        btn.configure(
            bg=normal_bg,
            fg=normal_fg,
            highlightbackground=GLASS_BORDER,
            highlightcolor=GLASS_BORDER
        )

    btn.bind("<Enter>", entrar)
    btn.bind("<Leave>", salir)


def boton_principal(padre, texto, comando):
    """Botón principal estilo vidrio."""
    btn = tk.Button(
        padre,
        text=texto,
        command=comando,
        bg=GLASS_BG_3,
        fg=BLANCO,
        activebackground=GLASS_ACTIVE,
        activeforeground=BLANCO,
        relief="flat",
        bd=0,
        cursor="hand2",
        font=("Arial", 12, "bold"),
        padx=20,
        pady=9,
        highlightbackground=GLASS_BORDER,
        highlightcolor=GLASS_BORDER,
        highlightthickness=1
    )
    _aplicar_hover_boton(btn, GLASS_BG_3)
    return btn


def boton_secundario(padre, texto, comando):
    """Botón secundario estilo vidrio."""
    btn = tk.Button(
        padre,
        text=texto,
        command=comando,
        bg=GLASS_BG_2,
        fg=BLANCO,
        activebackground=GLASS_HOVER,
        activeforeground=BLANCO,
        relief="flat",
        bd=0,
        cursor="hand2",
        font=("Arial", 11, "bold"),
        padx=16,
        pady=7,
        highlightbackground=GLASS_BORDER,
        highlightcolor=GLASS_BORDER,
        highlightthickness=1
    )
    _aplicar_hover_boton(btn, GLASS_BG_2)
    return btn


def tarjeta(padre):
    """Marco limpio: ya no dibuja contenedor morado grande.

    Se conserva la función para no romper pantallas antiguas,
    pero ahora sólo sirve como acomodo de widgets.
    """
    return tk.Frame(
        padre,
        bg=fondo_limpio(padre),
        bd=0,
        highlightthickness=0
    )


def contenedor_vidrio(padre):
    """Frame limpio para agrupar widgets sin tapar el fondo."""
    return tk.Frame(
        padre,
        bg=fondo_limpio(padre),
        bd=0,
        highlightthickness=0
    )


# =========================
# RECURSOS VISUALES
# =========================
def _buscar_recurso(nombre):
    ruta_directa = Path(str(nombre))
    if ruta_directa.exists():
        return ruta_directa

    nombre = Path(str(nombre)).name
    nombre_limpio = _normalizar(nombre)

    rutas = [
        RECURSOS_DIR / nombre,
        RECURSOS_DIR / "iconos" / "png_64" / nombre,
        RECURSOS_DIR / "iconos" / "png_64" / nombre_limpio,
        RECURSOS_DIR / "sprites" / "mekune" / nombre,
        RECURSOS_DIR / "sprites" / "enemigos" / nombre,
        RECURSOS_DIR / "sprites" / "npcs" / nombre,
        RECURSOS_DIR / "sprites" / "animales" / nombre,
        RECURSOS_DIR / "rpg" / "sprites" / nombre,
        RECURSOS_DIR / "rpg" / "enemigos" / nombre,
        RECURSOS_DIR / "rpg" / "tiles" / nombre,
        RECURSOS_DIR / "rpg" / "animales" / nombre,
        RECURSOS_DIR / "rpg" / "comida" / nombre,
        RECURSOS_DIR / "run_gun" / "sprites" / nombre,
        RECURSOS_DIR / "run_gun" / "enemigos" / nombre,
        RECURSOS_DIR / "run_gun" / "tiles" / nombre,
        TEXTURAS_DIR / nombre,
        TEXTURAS_DIR / "ui" / nombre,
        TEXTURAS_DIR / "tiles" / nombre,
        TEXTURAS_DIR / "rpg" / nombre,
        TEXTURAS_DIR / "run_gun" / nombre,
        TEXTURAS_DIR / "personajes" / nombre,
        TEXTURAS_DIR / "enemigos" / nombre,
    ]

    for ruta in rutas:
        if ruta.exists():
            return ruta

    return None


def recurso_visual(padre, archivo, ancho, alto=None, texto="IMAGEN AQUÍ", fondo=GLASS_BG_2):
    """
    Carga una imagen desde recursos y la ajusta al tamaño indicado.

    También acepta llamadas antiguas como:
    recurso_visual(padre, archivo, 60, "TEXTO", "#color")
    para evitar errores cuando faltó indicar alto.
    """
    # Compatibilidad con llamadas antiguas donde el cuarto argumento era texto.
    if alto is None:
        alto = ancho
    elif not isinstance(alto, (int, float)):
        texto_anterior = str(alto)
        fondo_anterior = texto if isinstance(texto, str) and texto.startswith("#") else fondo
        alto = ancho
        texto = texto_anterior
        fondo = fondo_anterior

    ancho = int(ancho)
    alto = int(alto)

    ruta = _buscar_recurso(archivo)

    if ruta:
        try:
            from PIL import Image, ImageTk

            imagen_original = Image.open(ruta).convert("RGBA")
            resampling = getattr(getattr(Image, "Resampling", Image), "LANCZOS", Image.LANCZOS)
            imagen_original.thumbnail((ancho, alto), resampling)

            lienzo = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
            x = (ancho - imagen_original.width) // 2
            y = (alto - imagen_original.height) // 2
            lienzo.paste(imagen_original, (x, y), imagen_original)

            imagen_tk = ImageTk.PhotoImage(lienzo)
            etiqueta = tk.Label(padre, image=imagen_tk, bg=fondo, bd=0, highlightthickness=0)
            etiqueta.image = imagen_tk
            return etiqueta

        except Exception as error:
            print("No se pudo cargar la imagen:", archivo, error)

    marco = tk.Frame(
        padre,
        width=ancho,
        height=alto,
        bg=GLASS_BG,
        highlightbackground=GLASS_BORDER,
        highlightthickness=1
    )
    marco.pack_propagate(False)

    tk.Label(
        marco,
        text=f"{texto}\n{archivo}",
        bg=GLASS_BG,
        fg=TEXTO_SEC,
        font=("Arial", 8, "bold"),
        justify="center"
    ).place(relx=0.5, rely=0.5, anchor="center")

    return marco


def recurso_icono(padre, archivo, tamano=48, fondo=GLASS_BG_2):
    """Carga un icono, dando prioridad a recursos/iconos/png_64."""
    nombre = str(archivo)
    if not nombre.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".avif")):
        nombre = nombre + ".png"

    nombre_limpio = _normalizar(nombre)
    carpeta_iconos = RECURSOS_DIR / "iconos" / "png_64"
    for candidato in (carpeta_iconos / nombre, carpeta_iconos / nombre_limpio):
        if candidato.exists():
            return recurso_visual(padre, str(candidato), tamano, tamano, "ICONO", fondo)

    return recurso_visual(padre, nombre, tamano, tamano, "ICONO", fondo)


def boton_icono_esquina(padre, texto, comando, esquina="se", tamano=3):
    """Botón pequeño para esquinas."""
    btn = tk.Button(
        padre,
        text=texto,
        command=comando,
        bg=GLASS_BG_2,
        fg=BLANCO,
        activebackground=AMARILLO,
        activeforeground="black",
        relief="flat",
        width=tamano,
        cursor="hand2",
        font=("Arial", 15, "bold"),
        highlightbackground=GLASS_BORDER,
        highlightthickness=1
    )

    posiciones = {
        "se": {"relx": 0.985, "rely": 0.965, "anchor": "se"},
        "sw": {"relx": 0.015, "rely": 0.965, "anchor": "sw"},
        "ne": {"relx": 0.985, "rely": 0.035, "anchor": "ne"},
        "nw": {"relx": 0.015, "rely": 0.035, "anchor": "nw"},
    }

    btn.place(**posiciones.get(esquina, posiciones["se"]))
    _aplicar_hover_boton(btn, GLASS_BG_2)
    return btn


# =========================
# ICONOS DIBUJADOS CON CÓDIGO
# =========================
def icono_codigo(padre, tipo, ancho=64, alto=64, fondo=GLASS_BG_2):
    """Crea iconos dibujados con código usando Canvas."""
    canvas = tk.Canvas(padre, width=ancho, height=alto, bg=fondo, highlightthickness=0)

    w = ancho
    h = alto
    cx = w / 2
    cy = h / 2
    radio_base = min(w, h) * 0.42

    def circulo(x, y, r, color, borde=None, grosor=2):
        canvas.create_oval(x-r, y-r, x+r, y+r, fill=color, outline=borde or color, width=grosor)

    def texto_canvas(t, x, y, size, color=BLANCO):
        canvas.create_text(x, y, text=t, fill=color, font=("Arial", size, "bold"))

    def rectangulo(x1, y1, x2, y2, color, borde=None, grosor=2):
        canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=borde or color, width=grosor)

    circulo(cx, cy, radio_base, MORADO, GLASS_BORDER, 3)

    if tipo == "puntaje":
        circulo(cx, cy, min(w, h)*0.27, AMARILLO, BLANCO, 2)
        texto_canvas("★", cx, cy, int(h*0.35), BLANCO)

    elif tipo == "partidas":
        rectangulo(w*0.23, h*0.36, w*0.77, h*0.64, AZUL, BLANCO, 2)
        texto_canvas("+", w*0.36, h*0.50, int(h*0.18), BLANCO)
        circulo(w*0.62, h*0.45, h*0.045, VERDE)
        circulo(w*0.70, h*0.55, h*0.045, AMARILLO)

    elif tipo == "competencia":
        circulo(w*0.40, h*0.36, h*0.10, AMARILLO)
        circulo(w*0.62, h*0.36, h*0.10, VERDE)
        canvas.create_arc(w*0.25, h*0.42, w*0.55, h*0.82, start=0, extent=180, fill=AMARILLO, outline=AMARILLO)
        canvas.create_arc(w*0.48, h*0.42, w*0.78, h*0.82, start=0, extent=180, fill=VERDE, outline=VERDE)

    elif tipo == "tiempo":
        circulo(cx, cy, min(w, h)*0.28, BLANCO, AMARILLO, 3)
        canvas.create_line(cx, cy, cx, h*0.32, fill=MORADO, width=3)
        canvas.create_line(cx, cy, w*0.67, h*0.55, fill=MORADO, width=3)
        texto_canvas("s", cx, h*0.74, int(h*0.14), AMARILLO)

    elif tipo == "puntos":
        circulo(cx, cy, min(w, h)*0.28, AMARILLO, BLANCO, 2)
        texto_canvas("$", cx, cy, int(h*0.32), MORADO)

    elif tipo == "preguntas":
        texto_canvas("???", cx, cy, int(h*0.24), BLANCO)

    elif tipo == "pregunta":
        circulo(cx, cy, min(w, h)*0.30, MORADO_CLARO, BLANCO, 2)
        texto_canvas("?", cx, cy, int(h*0.45), BLANCO)

    elif tipo == "correcto":
        circulo(cx, cy, min(w, h)*0.30, VERDE, BLANCO, 2)
        texto_canvas("✓", cx, cy, int(h*0.42), BLANCO)

    elif tipo == "incorrecto":
        circulo(cx, cy, min(w, h)*0.30, ROJO, BLANCO, 2)
        texto_canvas("X", cx, cy, int(h*0.35), BLANCO)

    elif tipo == "trofeo":
        canvas.create_oval(w*0.30, h*0.20, w*0.70, h*0.58, fill=AMARILLO, outline=AMARILLO)
        canvas.create_rectangle(w*0.42, h*0.52, w*0.58, h*0.72, fill=AMARILLO, outline=AMARILLO)
        canvas.create_rectangle(w*0.32, h*0.72, w*0.68, h*0.80, fill=AMARILLO, outline=AMARILLO)
        texto_canvas("★", cx, h*0.42, int(h*0.22), MORADO)

    elif tipo == "historial":
        rectangulo(w*0.28, h*0.20, w*0.72, h*0.80, BLANCO, AMARILLO, 2)
        for i in range(3):
            y = h * (0.35 + i * 0.14)
            canvas.create_line(w*0.40, y, w*0.66, y, fill=MORADO, width=2)
            circulo(w*0.34, y, h*0.025, VERDE)

    elif tipo == "configuracion":
        circulo(cx, cy, min(w, h)*0.28, AZUL, BLANCO, 2)
        texto_canvas("⚙", cx, cy, int(h*0.32), BLANCO)

    elif tipo == "creditos":
        circulo(cx, cy, min(w, h)*0.28, AZUL, BLANCO, 2)
        texto_canvas("i", cx, cy, int(h*0.42), BLANCO)

    elif tipo == "musica":
        circulo(cx, cy, min(w, h)*0.28, AZUL, BLANCO, 2)
        texto_canvas("♫", cx, cy, int(h*0.38), BLANCO)

    elif tipo == "usuario":
        circulo(cx, cy - h*0.10, h*0.10, AMARILLO)
        canvas.create_arc(w*0.30, h*0.38, w*0.70, h*0.85, start=0, extent=180, fill=AMARILLO, outline=AMARILLO)

    elif tipo == "inicio":
        texto_canvas("▶", cx, cy, int(h*0.36), BLANCO)

    elif tipo == "memorama":
        rectangulo(w*0.27, h*0.25, w*0.50, h*0.62, AMARILLO, BLANCO, 2)
        rectangulo(w*0.50, h*0.38, w*0.73, h*0.75, VERDE, BLANCO, 2)
        texto_canvas("?", w*0.39, h*0.44, int(h*0.18), MORADO)
        texto_canvas("?", w*0.62, h*0.57, int(h*0.18), MORADO)

    else:
        texto_canvas("★", cx, cy, int(h*0.36), AMARILLO)

    return canvas
