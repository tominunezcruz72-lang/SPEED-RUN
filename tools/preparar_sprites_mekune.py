"""
Recorta una hoja 4x2 de Mekune y genera sprites PNG transparentes.
Uso:
    python tools/preparar_sprites_mekune.py hoja_sprite.png
"""

from pathlib import Path
from collections import deque
import sys
import json
import numpy as np
from PIL import Image

def remove_checker_background(im_rgba, neutral_thresh=42, min_val=188):
    arr = np.array(im_rgba)
    rgb = arr[:, :, :3].astype(np.int16)
    maxc = rgb.max(axis=2)
    minc = rgb.min(axis=2)
    eligible = ((maxc - minc) <= neutral_thresh) & (minc >= min_val)
    h, w = eligible.shape
    visited = np.zeros((h, w), dtype=bool)
    q = deque()

    for x in range(w):
        if eligible[0, x]:
            q.append((0, x)); visited[0, x] = True
        if eligible[h - 1, x]:
            q.append((h - 1, x)); visited[h - 1, x] = True
    for y in range(h):
        if eligible[y, 0] and not visited[y, 0]:
            q.append((y, 0)); visited[y, 0] = True
        if eligible[y, w - 1] and not visited[y, w - 1]:
            q.append((y, w - 1)); visited[y, w - 1] = True

    while q:
        y, x = q.popleft()
        for ny, nx in ((y-1,x), (y+1,x), (y,x-1), (y,x+1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and eligible[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    arr[visited, 3] = 0
    return Image.fromarray(arr, "RGBA")

def remove_small_alpha_components(im, min_area=500):
    arr = np.array(im)
    alpha = arr[:, :, 3] > 0
    h, w = alpha.shape
    visited = np.zeros_like(alpha, dtype=bool)
    keep = np.zeros_like(alpha, dtype=bool)

    for y in range(h):
        for x in range(w):
            if alpha[y, x] and not visited[y, x]:
                q = deque([(y, x)])
                visited[y, x] = True
                pts = []
                while q:
                    cy, cx = q.popleft()
                    pts.append((cy, cx))
                    for ny, nx in ((cy-1,cx), (cy+1,cx), (cy,cx-1), (cy,cx+1)):
                        if 0 <= ny < h and 0 <= nx < w and alpha[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
                if len(pts) >= min_area:
                    ys, xs = zip(*pts)
                    keep[list(ys), list(xs)] = True

    arr[:, :, 3] = np.where(keep, arr[:, :, 3], 0).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")

def trim_alpha(im, padding=8):
    bbox = im.getchannel("A").getbbox()
    if not bbox:
        return im
    x0, y0, x1, y1 = bbox
    return im.crop((max(0, x0-padding), max(0, y0-padding), min(im.size[0], x1+padding), min(im.size[1], y1+padding)))

def fit_square(im, size=128):
    im = trim_alpha(im, padding=6)
    w, h = im.size
    scale = min(size / w, size / h)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    resized = im.resize((nw, nh), Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(resized, ((size - nw)//2, (size - nh)//2))
    return canvas

def main():
    if len(sys.argv) < 2:
        print("Uso: python tools/preparar_sprites_mekune.py hoja_sprite.png")
        raise SystemExit(1)

    src = Path(sys.argv[1])
    img = Image.open(src).convert("RGBA")
    W, H = img.size
    xs = [round(i * W / 4) for i in range(5)]
    ys = [round(i * H / 2) for i in range(3)]

    out = Path("recursos/sprites")
    out.mkdir(parents=True, exist_ok=True)

    base_names = [
        "mekune_idle_front.png", "mekune_idle_back.png", "mekune_idle_left.png", "mekune_idle_right.png",
        "mekune_walk_front_02.png", "mekune_walk_back_02.png", "mekune_walk_left_02.png", "mekune_walk_right_02.png",
    ]

    crops = {}
    for r in range(2):
        for c in range(4):
            idx = r * 4 + c
            cell = img.crop((xs[c], ys[r], xs[c+1], ys[r+1]))
            clean = remove_checker_background(cell)
            clean = remove_small_alpha_components(clean)
            clean = trim_alpha(clean)
            crops[base_names[idx]] = clean

    directions = ["front", "back", "left", "right"]
    for direction in directions:
        fit_square(crops[f"mekune_idle_{direction}.png"], 128).save(out / f"mekune_idle_{direction}.png")

    for direction in directions:
        idle = crops[f"mekune_idle_{direction}.png"]
        walk = crops[f"mekune_walk_{direction}_02.png"]
        for idx, crop in [(1, idle), (2, walk), (3, idle), (4, walk)]:
            fit_square(crop, 128).save(out / f"mekune_walk_{direction}_{idx:02d}.png")

    print("Sprites generados en:", out)

if __name__ == "__main__":
    main()