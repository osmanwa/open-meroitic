"""Cut enlarged strips from a page of the Karanog scan. Usage: crop.py PAGE Y0 Y1 N [X0 X1]  (fractions of the page). Output: raw/crops/."""
import subprocess, sys, pathlib
from PIL import Image
page, y0, y1, n = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
x0, x1 = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else (0.05, 0.97)
raw = pathlib.Path("experiments/readings/raw"); (raw / "crops").mkdir(exist_ok=True)
f = raw / f"pages/h-{page:03d}.png"
if not f.exists(): subprocess.run(["pdftoppm", "-r", "300", "-f", str(page), "-l", str(page), "-gray", "-png", str(raw / "karanog.pdf"), str(raw / "pages/h")], check=True)
im = Image.open(f); W, H = im.size; step = (y1 - y0) / n
for k in range(n):
    a, b = y0 + k * step - 0.008, y0 + (k + 1) * step + 0.008
    c = im.crop((int(x0 * W), int(a * H), int(x1 * W), int(b * H)))
    h = c.width // 2; m = int(0.04 * c.width)                 # right half on top (the script runs right to left), left half below
    R, L = c.crop((h - m, 0, c.width, c.height)), c.crop((0, 0, h + m, c.height))
    s = 1900 / R.width; R, L = [z.resize((1900, int(z.height * s)), Image.LANCZOS) for z in (R, L)]
    c = Image.new("L", (1900, R.height * 2 + 10), 128); c.paste(R, (0, 0)); c.paste(L, (0, R.height + 10))
    o = raw / f"crops/p{page}_{y0:.3f}_{k}.png"; c.save(o); print(o, c.size)
