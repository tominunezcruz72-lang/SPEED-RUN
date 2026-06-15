import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk

BASE = Path(__file__).resolve().parent.parent
SPRITES = BASE / "recursos" / "sprites"

class MekuneDemo(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mekune - prueba de sprites")
        self.geometry("600x420")
        self.configure(bg="#1b1028")

        self.x = 260
        self.y = 170
        self.direccion = "front"
        self.frame = 0

        self.canvas = tk.Canvas(self, width=600, height=420, bg="#1b1028", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.animaciones = {
            "front": self.cargar_frames("front"),
            "back": self.cargar_frames("back"),
            "left": self.cargar_frames("left"),
            "right": self.cargar_frames("right"),
        }

        self.sprite_id = self.canvas.create_image(self.x, self.y, image=self.animaciones[self.direccion][0])
        self.texto = self.canvas.create_text(
            300, 30,
            text="Usa las flechas para mover a Mekune",
            fill="white",
            font=("Arial", 16, "bold")
        )

        self.bind("<Up>", lambda e: self.mover("back", 0, -8))
        self.bind("<Down>", lambda e: self.mover("front", 0, 8))
        self.bind("<Left>", lambda e: self.mover("left", -8, 0))
        self.bind("<Right>", lambda e: self.mover("right", 8, 0))

        self.after(160, self.animar)

    def cargar_frames(self, direccion):
        frames = []
        for i in range(1, 5):
            ruta = SPRITES / f"mekune_walk_{direccion}_{i:02d}.png"
            img = Image.open(ruta).convert("RGBA")
            frames.append(ImageTk.PhotoImage(img))
        return frames

    def mover(self, direccion, dx, dy):
        self.direccion = direccion
        self.x += dx
        self.y += dy
        self.canvas.coords(self.sprite_id, self.x, self.y)

    def animar(self):
        self.frame = (self.frame + 1) % 4
        imagen = self.animaciones[self.direccion][self.frame]
        self.canvas.itemconfig(self.sprite_id, image=imagen)
        self.after(160, self.animar)

if __name__ == "__main__":
    MekuneDemo().mainloop()