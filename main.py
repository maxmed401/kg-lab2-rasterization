"""КГ ЛР2 — алгоритми растеризації: DDA, Брезенхем, коло, еліпс (варіант 1)."""

from __future__ import annotations

import os
import time

from PIL import Image, ImageDraw, ImageFont

FONT = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 18)
W, H = 900, 700
ORIGIN = (90, 600)
SCALE = 3.6


def to_screen(x: float, y: float) -> tuple[float, float]:
    return ORIGIN[0] + x * SCALE, ORIGIN[1] - y * SCALE


def dda(x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    steps = max(abs(dx), abs(dy))
    if steps == 0:
        return [(x1, y1)]
    xinc, yinc = dx / steps, dy / steps
    x, y = float(x1), float(y1)
    pts = [(round(x), round(y))]
    for _ in range(int(steps)):
        x += xinc
        y += yinc
        pts.append((round(x), round(y)))
    return pts


def bresenham(x1, y1, x2, y2):
    pts = []
    dx, dy = abs(x2 - x1), abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    err = dx - dy
    x, y = x1, y1
    while True:
        pts.append((x, y))
        if x == x2 and y == y2:
            return pts
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy


def circle_points(xc, yc, r):
    pts = []
    x, y = 0, r
    p = 1 - r
    while x <= y:
        pts += [(xc + x, yc + y), (xc - x, yc + y), (xc + x, yc - y), (xc - x, yc - y),
                (xc + y, yc + x), (xc - y, yc + x), (xc + y, yc - x), (xc - y, yc - x)]
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1
    return pts


def ellipse_points(xc, yc, a, b):
    pts = []
    x, y = 0, b
    d1 = b * b - a * a * b + 0.25 * a * a
    dx, dy = 2 * b * b * x, 2 * a * a * y
    while dx < dy:
        for sx, sy in ((x, y), (-x, y), (x, -y), (-x, -y)):
            pts.append((xc + sx, yc + sy))
        x += 1
        dx += 2 * b * b
        if d1 < 0:
            d1 += dx + b * b
        else:
            y -= 1
            dy -= 2 * a * a
            d1 += dx - dy + b * b
    d2 = (b * b * (x + 0.5) ** 2 + a * a * (y - 1) ** 2 - a * a * b * b)
    while y >= 0:
        for sx, sy in ((x, y), (-x, y), (x, -y), (-x, -y)):
            pts.append((xc + sx, yc + sy))
        y -= 1
        dy -= 2 * a * a
        if d2 > 0:
            d2 += a * a - dy
        else:
            x += 1
            dx += 2 * b * b
            d2 += dx - dy + a * a
    return pts


def draw_points(d, pts, color, radius=2):
    for x, y in pts:
        sx, sy = to_screen(x, y)
        d.ellipse((sx - radius, sy - radius, sx + radius, sy + radius), fill=color)


def main() -> None:
    os.makedirs("results", exist_ok=True)
    img = Image.new("RGB", (W, H), (248, 250, 252))
    d = ImageDraw.Draw(img)
    for x in range(0, W, 36):
        d.line((x, 0, x, H), fill=(226, 232, 240))
    for y in range(0, H, 36):
        d.line((0, y, W, y), fill=(226, 232, 240))

    x1, y1, x2, y2 = 10, 10, 120, 40
    t0 = time.perf_counter()
    line_dda = dda(x1, y1, x2, y2)
    t_dda = (time.perf_counter() - t0) * 1e6
    t0 = time.perf_counter()
    line_b = bresenham(x1, y1, x2, y2)
    t_b = (time.perf_counter() - t0) * 1e6

    draw_points(d, line_dda, (37, 99, 235), 4)
    draw_points(d, line_b, (220, 38, 38), 2)

    circle = circle_points(60, 60, 25)
    draw_points(d, circle, (22, 163, 74), 2)

    ellipse = ellipse_points(60, 60, 40, 20)
    draw_points(d, ellipse, (234, 88, 12), 2)

    d.text((20, 20), "DDA — синій, Брезенхем — червоний, коло — зелений, еліпс — оранжевий",
           font=FONT, fill=(51, 65, 85))
    img.save("results/raster.png")

    print(f"Лінія ({x1},{y1})-({x2},{y2})")
    print(f"  DDA:        {len(line_dda)} точок, {t_dda:.0f} мкс")
    print(f"  Брезенхем:  {len(line_b)} точок, {t_b:.0f} мкс")
    print(f"Коло r=25:    {len(circle)} точок")
    print(f"Еліпс a=40,b=20: {len(ellipse)} точок")
    print("saved results/raster.png")


if __name__ == "__main__":
    main()
