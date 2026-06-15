# -*- coding: utf-8 -*-
"""Pantalla de introducción.

Muestra una introducción breve una sola vez. Puede usar:
- recursos/intro_mekune.mp4 si existe y OpenCV está instalado.
- recursos/intro_mekune.gif si existe.
- recursos/intro_mekune.png como respaldo.
"""

import tkinter as tk
from configuracion import RECURSOS_DIR, FONDO, MORADO, BLANCO, TEXTO_SEC, AMARILLO

try:
    from PIL import Image, ImageTk, ImageSequence
except ImportError:
    Image = None
    ImageTk = None
    ImageSequence = None

class PantallaIntroduccion(tk.Frame):
    """Intro breve antes del menú principal."""

    def __init__(self, master, estado):
        super().__init__(master, bg="#1A1028")
        self.master = master
        self.estado = estado

        if getattr(master, "intro_reproducida", False):
            self.after(100, master.mostrar_inicio)
            return

        master.intro_reproducida = True

        self.ruta_video = RECURSOS_DIR / "intro_mekune.mp4"
        self.ruta_gif = RECURSOS_DIR / "intro_mekune.gif"
        self.ruta_imagen = RECURSOS_DIR / "intro_mekune.png"

        self.frames = []
        self.indice_frame = 0
        self.cap = None
        self.imagen_actual = None

        self.contenedor = tk.Frame(self, bg=self.cget("bg"), bd=0, highlightthickness=0)
        self.contenedor.pack(fill="both", expand=True)

        self.lbl_video = tk.Label(self.contenedor, bg=self.contenedor.cget("bg"), bd=0, highlightthickness=0)
        self.lbl_video.pack(expand=True)

        self.lbl_titulo = tk.Label(
            self.contenedor,
            text="Ñötho Digital: Raíces y Código",
            bg="#1A1028",
            fg=BLANCO,
            font=("Arial", 24, "bold")
        )
        self.lbl_titulo.pack(pady=(0, 4))

        self.lbl_subtitulo = tk.Label(
            self.contenedor,
            text="Aventura de Mekune",
            bg="#1A1028",
            fg=TEXTO_SEC,
            font=("Arial", 13, "bold")
        )
        self.lbl_subtitulo.pack(pady=(0, 12))

        self.barra_fondo = tk.Frame(self.contenedor, bg="#FFFFFF", width=420, height=14)
        self.barra_fondo.pack(pady=(0, 12))
        self.barra_fondo.pack_propagate(False)

        self.barra = tk.Frame(self.barra_fondo, bg=MORADO, width=0, height=14)
        self.barra.place(x=0, y=0)

        self.btn_saltar = tk.Button(
            self.contenedor,
            text="Saltar",
            command=self.terminar_intro,
            bg=MORADO,
            fg=BLANCO,
            activebackground=AMARILLO,
            activeforeground="black",
            relief="flat",
            cursor="hand2",
            font=("Arial", 11, "bold"),
            padx=18,
            pady=6
        )
        self.btn_saltar.pack(pady=(0, 18))

        self.iniciar()

    def iniciar(self):
        if self.ruta_video.exists():
            self.reproducir_mp4()
        elif self.ruta_gif.exists():
            self.reproducir_gif()
        elif self.ruta_imagen.exists():
            self.reproducir_imagen()
        else:
            self.intro_texto()

    def ajustar_imagen(self, imagen, max_ancho=1000, max_alto=500):
        if Image is None:
            return None

        imagen = imagen.convert("RGB")
        ancho, alto = imagen.size
        escala = min(max_ancho / ancho, max_alto / alto)
        nuevo_ancho = max(1, int(ancho * escala))
        nuevo_alto = max(1, int(alto * escala))

        try:
            return imagen.resize((nuevo_ancho, nuevo_alto), Image.Resampling.LANCZOS)
        except AttributeError:
            return imagen.resize((nuevo_ancho, nuevo_alto), Image.LANCZOS)

    def reproducir_mp4(self):
        try:
            import cv2
        except ImportError:
            self.reproducir_imagen()
            return

        if Image is None:
            self.intro_texto()
            return

        self.cv2 = cv2
        self.cap = cv2.VideoCapture(str(self.ruta_video))

        if not self.cap.isOpened():
            self.reproducir_imagen()
            return

        fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.delay_video = int(1000 / fps) if fps and fps > 0 else 33
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
        self.frame_actual = 0
        self.mostrar_frame_video()

    def mostrar_frame_video(self):
        ret, frame = self.cap.read()

        if not ret:
            self.terminar_intro()
            return

        frame = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2RGB)
        imagen = Image.fromarray(frame)
        imagen = self.ajustar_imagen(imagen)
        self.imagen_actual = ImageTk.PhotoImage(imagen)

        self.lbl_video.config(image=self.imagen_actual)

        self.frame_actual += 1
        progreso = int((self.frame_actual / max(1, self.total_frames)) * 420)
        self.barra.config(width=progreso)

        self.after(self.delay_video, self.mostrar_frame_video)

    def reproducir_gif(self):
        if Image is None:
            self.intro_texto()
            return

        try:
            gif = Image.open(self.ruta_gif)
            for frame in ImageSequence.Iterator(gif):
                duracion = frame.info.get("duration", 80)
                frame_ajustado = self.ajustar_imagen(frame)
                self.frames.append((ImageTk.PhotoImage(frame_ajustado), duracion))
        except Exception:
            self.reproducir_imagen()
            return

        if not self.frames:
            self.reproducir_imagen()
            return

        self.mostrar_frame_gif()

    def mostrar_frame_gif(self):
        if self.indice_frame >= len(self.frames):
            self.terminar_intro()
            return

        frame, duracion = self.frames[self.indice_frame]
        self.lbl_video.config(image=frame)
        self.lbl_video.image = frame

        progreso = int((self.indice_frame / max(1, len(self.frames))) * 420)
        self.barra.config(width=progreso)

        self.indice_frame += 1
        self.after(duracion, self.mostrar_frame_gif)

    def reproducir_imagen(self):
        if Image is None:
            self.intro_texto()
            return

        try:
            imagen = Image.open(self.ruta_imagen)
            imagen = self.ajustar_imagen(imagen)
            self.imagen_actual = ImageTk.PhotoImage(imagen)
            self.lbl_video.config(image=self.imagen_actual)
        except Exception:
            self.intro_texto()
            return

        self.progreso = 0
        self.animar_barra()

    def intro_texto(self):
        self.lbl_video.config(
            text="Mekune cae del cielo...\nÑötho Digital aparece...\nCodeMasters presenta",
            fg=BLANCO,
            bg="#1A1028",
            font=("Arial", 30, "bold")
        )
        self.progreso = 0
        self.animar_barra()

    def animar_barra(self):
        if self.progreso >= 420:
            self.terminar_intro()
            return

        self.progreso += 14
        self.barra.config(width=self.progreso)
        self.after(70, self.animar_barra)

    def terminar_intro(self):
        try:
            if self.cap:
                self.cap.release()
        except Exception:
            pass

        self.master.mostrar_inicio()
