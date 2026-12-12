"""Génère les diagrammes de Gantt du mémoire au format draw.io.

planning_previsionnel.drawio reprend le planning prévisionnel fait sous GanttProject.
planning_final.drawio propose le déroulement réel, d'après les dates des commits et des fichiers.
Modifier les listes TACHES_*, relancer ce script, puis exporter en PNG avec draw.io.
"""
from datetime import date
from html import escape

DEBUT, FIN = date(2026, 6, 1), date(2026, 12, 15)
PX_JOUR = 4.2
X0, Y0 = 440, 70            # origine de la zone du diagramme
H_LIGNE, H_BARRE = 34, 16
MOIS = ["Juin", "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Déc."]

TACHES_PREVISIONNEL = [
    ("Recherche des documents", date(2026, 6, 15), date(2026, 7, 1)),
    ("Collecte des documents", date(2026, 7, 2), date(2026, 11, 28)),
    ("Dépôt du thème", date(2026, 7, 16), date(2026, 7, 22)),
    ("État de l'art", date(2026, 7, 23), date(2026, 8, 15)),
    ("Conception", date(2026, 8, 17), date(2026, 9, 19)),
    ("Implémentation", date(2026, 9, 21), date(2026, 11, 28)),
    ("Rédaction du mémoire", date(2026, 7, 16), date(2026, 11, 28)),
]
LIENS_PREVISIONNEL = [(0, 1), (2, 3), (3, 4), (4, 5)]

TACHES_FINAL = [
    ("Recherche des documents", date(2026, 6, 15), date(2026, 7, 1)),
    ("Dépôt du thème", date(2026, 7, 16), date(2026, 7, 22)),
    ("État de l'art", date(2026, 7, 23), date(2026, 11, 18)),
    ("Constitution du corpus", date(2026, 10, 4), date(2026, 10, 19)),
    ("Comparaison et adaptation de l'ontologie", date(2026, 10, 10), date(2026, 11, 18)),
    ("Première extraction (gpt-6-luna)", date(2026, 10, 13), date(2026, 10, 20)),
    ("Seconde extraction (Claude Opus 5.5)", date(2026, 11, 5), date(2026, 11, 6)),
    ("Système RAG et application web", date(2026, 10, 1), date(2026, 11, 16)),
    ("Peuplement et import dans Neo4j", date(2026, 11, 5), date(2026, 11, 18)),
    ("Évaluation de la première version", date(2026, 11, 5), date(2026, 11, 6)),
    ("Corrections du système et évaluation finale", date(2026, 11, 10), date(2026, 11, 16)),
    ("Relecture et finalisation", date(2026, 11, 18), date(2026, 12, 5)),
    ("Rédaction du mémoire", date(2026, 9, 3), date(2026, 12, 5)),
]
# Pas de liens : les activites reelles se chevauchent, des fleches fin-debut seraient trompeuses.
LIENS_FINAL = []


def x(d):
    return X0 + (d - DEBUT).days * PX_JOUR


def cellule(i, valeur, style, xx, yy, w, h, parent="1"):
    return (f'<mxCell id="c{i}" value="{escape(valeur, quote=True)}" style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{xx:.1f}" y="{yy:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry"/></mxCell>')


def generer(taches, liens, fichier, titre):
    cells, n = [], [0]
    def ajoute(*a, **k):
        n[0] += 1
        cells.append(cellule(n[0], *a, **k))
        return f"c{n[0]}"
    largeur = x(FIN) - X0
    hauteur = H_LIGNE * len(taches)
    texte = "text;html=1;fontSize=13;fontColor=#1e3a5f;align=left;verticalAlign=middle;spacingLeft=6;"
    entete = "rounded=0;html=1;fillColor=#eaf2fa;strokeColor=#1e3a5f;fontColor=#1e3a5f;fontSize=13;fontStyle=1;"
    # Le titre est donne par la legende LaTeX ; il reste en commentaire du fichier.
    # en-tetes
    ajoute("Tâche", entete, 10, Y0 - 30, 270, 30)
    ajoute("Début", entete, 280, Y0 - 30, 75, 30)
    ajoute("Fin", entete, 355, Y0 - 30, 75, 30)
    m = date(2026, 6, 1)
    for nom in MOIS:
        suivant = date(m.year + (m.month == 12), m.month % 12 + 1, 1)
        fin_m = min(suivant, FIN)
        ajoute(nom, entete + "align=center;", x(m), Y0 - 30, x(fin_m) - x(m), 30)
        # separation des mois ; le quadrillage est ajoute a l'export
        ajoute("", "rounded=0;html=1;fillColor=none;strokeColor=#c8d3e3;dashed=1;", x(m), Y0, x(fin_m) - x(m), hauteur)
        m = suivant
    # lignes
    for i, (nom, d0, d1) in enumerate(taches):
        y = Y0 + i * H_LIGNE
        fond = "#fefefe" if i % 2 == 0 else "#f4f7fb"
        ligne = f"rounded=0;html=1;fillColor={fond};strokeColor=#c8d3e3;fontColor=#1e3a5f;"
        ajoute(nom, ligne + texte.replace("text;", ""), 10, y, 270, H_LIGNE)
        ajoute(d0.strftime("%d/%m/%y"), ligne + "fontSize=13;align=center;", 280, y, 75, H_LIGNE)
        ajoute(d1.strftime("%d/%m/%y"), ligne + "fontSize=13;align=center;", 355, y, 75, H_LIGNE)
    ajoute("", "rounded=0;html=1;fillColor=none;strokeColor=#1e3a5f;", X0, Y0, largeur, hauteur)
    barres = []
    for i, (nom, d0, d1) in enumerate(taches):
        y = Y0 + i * H_LIGNE + (H_LIGNE - H_BARRE) / 2
        barres.append(ajoute("", "rounded=1;arcSize=20;html=1;fillColor=#a9c4e6;strokeColor=#1e3a5f;", x(d0), y, max(x(d1) - x(d0), 6), H_BARRE))
    for a, b in liens:
        n[0] += 1
        cells.append(f'<mxCell id="c{n[0]}" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;strokeColor=#1e3a5f;strokeWidth=1.5;exitX=1;exitY=0.5;entryX=0;entryY=0.5;" edge="1" parent="1" source="{barres[a]}" target="{barres[b]}"><mxGeometry relative="1" as="geometry"/></mxCell>')
    xml = ('<mxfile host="drawio"><diagram name="Planning" id="planning"><mxGraphModel dx="1400" dy="600" grid="1" gridSize="10" guides="1" '
           'tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" pageWidth="1400" pageHeight="600" math="0" shadow="0">'
           '<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
    open(fichier, "w", encoding="utf-8").write(xml)


if __name__ == "__main__":
    import os
    ici = os.path.dirname(os.path.abspath(__file__))
    generer(TACHES_PREVISIONNEL, LIENS_PREVISIONNEL, os.path.join(ici, "planning_previsionnel.drawio"), "Planning prévisionnel")
    generer(TACHES_FINAL, LIENS_FINAL, os.path.join(ici, "planning_final.drawio"), "Déroulement réel")
    print("ok")
