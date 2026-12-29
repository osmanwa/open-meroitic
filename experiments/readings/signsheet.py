"""Reference sheet of the Meroitic cursive signs from the system font (Noto Sans Meroitic, OFL). Output goes to raw/."""
import unicodedata
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype("/System/Library/Fonts/Supplemental/NotoSansMeroitic-Regular.ttf", 90)
L = ImageFont.load_default()
cs = [c for c in range(0x109A0, 0x10A00) if unicodedata.name(chr(c), "").startswith("MEROITIC CURSIVE LETTER")]
S = Image.new("L", (12 * 150, 2 * 170), 255); d = ImageDraw.Draw(S)
for k, c in enumerate(cs):
    x, y = (k % 12) * 150, (k // 12) * 170
    d.text((x + 30, y + 5), chr(c), font=F, fill=0)
    d.text((x + 10, y + 150), unicodedata.name(chr(c)).replace("MEROITIC CURSIVE LETTER ", ""), font=L, fill=0)
S.save("experiments/readings/raw/signs.png")
