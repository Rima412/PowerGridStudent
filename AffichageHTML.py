"""Export graphique d'un terrain et d'un réseau dans un fichier HTML (SVG).

Amélioration proposée par le sujet : un affichage plus lisible que l'ASCII.
Le fichier généré s'ouvre dans n'importe quel navigateur, sans dépendance.
"""

from Terrain import Terrain, Case

TAILLE = 32  # taille d'une case en pixels

COULEURS = {
    Case.VIDE: "#e8f0e0",
    Case.OBSTACLE: "#d9534f",
    Case.CLIENT: "#337ab7",
    Case.ENTREE: "#5cb85c",
}


def svg_reseau(t: Terrain, reseau=None) -> str:  # pylint: disable=too-many-locals
    """Construit un dessin SVG du terrain, avec le réseau superposé s'il est donné."""
    hauteur = len(t.cases)
    largeur = max((len(l) for l in t.cases), default=0)
    morceaux = ['<svg xmlns="http://www.w3.org/2000/svg" width="{}" height="{}">'
                .format(largeur * TAILLE, hauteur * TAILLE)]
    for i, l in enumerate(t.cases):
        for j, c in enumerate(l):
            morceaux.append('<rect x="{x}" y="{y}" width="{t}" height="{t}" fill="{c}" '
                            'stroke="#ffffff"/>'.format(x=j * TAILLE, y=i * TAILLE, t=TAILLE,
                                                        c=COULEURS[c]))
    if reseau is not None:
        def centre(n):
            i, j = reseau.noeuds[n]
            return j * TAILLE + TAILLE / 2, i * TAILLE + TAILLE / 2
        for n1, n2 in reseau.arcs:
            (x1, y1), (x2, y2) = centre(n1), centre(n2)
            morceaux.append('<line x1="{}" y1="{}" x2="{}" y2="{}" stroke="#222" '
                            'stroke-width="4" stroke-linecap="round"/>'
                            .format(x1, y1, x2, y2))
        for n in reseau.noeuds:
            x, y = centre(n)
            rayon = 8 if n == reseau.noeud_entree else 5
            morceaux.append('<circle cx="{}" cy="{}" r="{}" fill="#ffcc00" stroke="#222" '
                            'stroke-width="2"><title>noeud {}</title></circle>'
                            .format(x, y, rayon, n))
    morceaux.append("</svg>")
    return "\n".join(morceaux)


def exporter_html(t: Terrain, reseau, fichier: str, titre: str = "PowerGrid") -> None:
    """Écrit un fichier HTML autonome montrant le terrain, le réseau et son coût."""
    infos = ""
    if reseau is not None:
        infos = ("<p>{} noeuds, {} arcs &mdash; coût : <b>{} M€</b> &mdash; "
                 "réseau valide : {} &mdash; tous les clients desservis : {}</p>"
                 .format(len(reseau.noeuds), len(reseau.arcs), reseau.calculer_cout(t),
                         "oui" if reseau.valider_reseau() else "non",
                         "oui" if reseau.valider_distribution(t) else "non"))
    legende = ("<p><span style='color:#5cb85c'>&#9632;</span> entrée &nbsp; "
               "<span style='color:#337ab7'>&#9632;</span> client &nbsp; "
               "<span style='color:#d9534f'>&#9632;</span> obstacle &nbsp; "
               "<span style='color:#ffcc00'>&#9679;</span> noeud du réseau</p>")
    page = ("<!DOCTYPE html>\n<html lang='fr'><head><meta charset='utf-8'>"
            "<title>{0}</title></head><body style='font-family:sans-serif'>"
            "<h1>{0}</h1>{1}{2}{3}</body></html>\n"
            .format(titre, infos, legende, svg_reseau(t, reseau)))
    with open(fichier, "w", encoding="utf-8") as f:
        f.write(page)
