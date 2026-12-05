"""Exporte un fichier draw.io en PNG et ajoute le quadrillage de fond des autres figures.

L'export en ligne de commande de draw.io n'inclut pas la grille. Elle est ajoutée ici
sur les pixels blancs, avec le pas des autres figures : une ligne tous les 20 pixels,
plus foncée tous les 80. Les formes doivent donc être remplies d'une couleur qui n'est
pas le blanc pur (par exemple #FEFEFE) pour ne pas recevoir la grille.

Usage : python exporter_drawio.py fichier.drawio [autres.drawio ...]
"""
import os, subprocess, sys
from PIL import Image

DRAWIO = r"C:\Program Files\draw.io\draw.io.exe"
FIN, FORTE, PAS, PAS_FORT = (235, 235, 235), (215, 215, 215), 20, 80


def exporter(source):
    png = os.path.splitext(source)[0] + ".png"
    subprocess.run([DRAWIO, "-x", "-f", "png", "-s", "2", "-b", "20", "-o", png, source],
                   check=True, capture_output=True)
    im = Image.open(png).convert("RGB")
    w, h = im.size
    px = im.load()
    for y in range(h):
        for x in range(w):
            if px[x, y] == (255, 255, 255) and (x % PAS == 0 or y % PAS == 0):
                px[x, y] = FORTE if (x % PAS_FORT == 0 or y % PAS_FORT == 0) else FIN
    im.save(png, optimize=True)
    print(source, "->", png, im.size)


if __name__ == "__main__":
    for f in sys.argv[1:]:
        exporter(f)
