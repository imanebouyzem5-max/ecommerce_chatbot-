"""
Generates simple, clean placeholder product graphics (SVG) for each item in
data/products.json, since real product photography isn't available in this
environment. Swap these out any time by dropping real photos into
static/images/products/ with matching filenames (jpg/png also work, just
update the "image" field in products.json).
"""
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_PATH = os.path.join(BASE_DIR, "data", "products.json")
OUT_DIR = os.path.join(BASE_DIR, "static", "images", "products")

SVG_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{light}"/>
      <stop offset="100%" stop-color="{color}"/>
    </linearGradient>
  </defs>
  <rect width="400" height="400" fill="url(#bg)"/>
  <!-- stylised folded scarf shape -->
  <path d="M 80 140
           Q 200 60 320 140
           Q 260 180 200 160
           Q 140 180 80 140 Z"
        fill="white" opacity="0.85"/>
  <path d="M 100 165
           Q 200 200 300 165
           L 300 260
           Q 200 300 100 260 Z"
        fill="white" opacity="0.7"/>
  <path d="M 120 250
           Q 200 285 280 250
           L 280 320
           Q 200 345 120 320 Z"
        fill="white" opacity="0.55"/>
  <text x="200" y="380" font-family="Georgia, serif" font-size="22"
        fill="white" text-anchor="middle" opacity="0.9">{label}</text>
</svg>"""


def lighten(hex_color, amount=60):
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    r = min(255, r + amount)
    g = min(255, g + amount)
    b = min(255, b + amount)
    return f"#{r:02x}{g:02x}{b:02x}"


def main():
    with open(PRODUCTS_PATH) as f:
        products = json.load(f)

    os.makedirs(OUT_DIR, exist_ok=True)
    for p in products:
        svg = SVG_TEMPLATE.format(
            color=p["color"],
            light=lighten(p["color"]),
            label=p["category"],
        )
        out_path = os.path.join(OUT_DIR, p["image"])
        with open(out_path, "w") as f:
            f.write(svg)
        print("wrote", out_path)


if __name__ == "__main__":
    main()
