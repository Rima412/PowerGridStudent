"""Représentation d'un réseau de distribution électrique (noeuds + arcs)."""

from Terrain import Terrain, Case, SYMBOLES
from StrategieReseau import StrategieReseau, StrategieReseauAuto


class Reseau:
    """Réseau électrique : un graphe dont les noeuds sont placés sur un terrain."""

    def __init__(self):
        self.strat = StrategieReseauAuto()
        self.noeuds = {}
        self.arcs = []

        self.noeud_entree = -1

    def definir_entree(self, n: int) -> None:
        """Désigne le noeud n comme noeud d'entrée (-1 si n n'existe pas)."""
        if n in self.noeuds:
            self.noeud_entree = n
        else:
            self.noeud_entree = -1

    def ajouter_noeud(self, n: int, coords: tuple[int, int]):
        """Ajoute le noeud n aux coordonnées données.

        Le noeud n'est pas ajouté si n n'est pas un entier positif ou si
        un noeud de même identifiant existe déjà.
        """
        if isinstance(n, int) and n >= 0 and n not in self.noeuds:
            self.noeuds[n] = coords

    def ajouter_arc(self, n1: int, n2: int) -> None:
        """Relie deux noeuds existants (l'arc est stocké sous la forme (min, max))."""
        if n1 > n2:
            n1, n2 = n2, n1
        if n1 == n2 or n1 not in self.noeuds or n2 not in self.noeuds:
            return
        if (n1, n2) not in self.arcs:
            self.arcs.append((n1, n2))

    def set_strategie(self, strat: StrategieReseau):
        """Change la stratégie utilisée par configurer()."""
        self.strat = strat

    def _voisins(self) -> dict[int, list[int]]:
        """Liste d'adjacence construite à partir des arcs."""
        voisins = {n: [] for n in self.noeuds}
        for n1, n2 in self.arcs:
            if n1 in voisins and n2 in voisins:
                voisins[n1].append(n2)
                voisins[n2].append(n1)
        return voisins

    def _noeuds_connectes(self) -> set[int]:
        """Ensemble des noeuds atteignables depuis le noeud d'entrée (parcours en largeur)."""
        if self.noeud_entree not in self.noeuds:
            return set()
        voisins = self._voisins()
        vus = {self.noeud_entree}
        a_visiter = [self.noeud_entree]
        while a_visiter:
            n = a_visiter.pop()
            for v in voisins[n]:
                if v not in vus:
                    vus.add(v)
                    a_visiter.append(v)
        return vus

    def valider_reseau(self) -> bool:
        """Un réseau est valide si tous ses noeuds sont reliés au noeud d'entrée."""
        if self.noeud_entree not in self.noeuds:
            return False
        return self._noeuds_connectes() == set(self.noeuds)

    def valider_distribution(self, t: Terrain) -> bool:
        """Vérifie que chaque client du terrain est sur un noeud relié à l'entrée."""
        coords_connectees = {self.noeuds[n] for n in self._noeuds_connectes()}
        if t.get_entree() not in coords_connectees:
            return False
        return all(client in coords_connectees for client in t.get_clients())

    def configurer(self, t: Terrain):
        """Demande une nouvelle configuration à la stratégie courante."""
        self.noeud_entree, self.noeuds, self.arcs = self.strat.configurer(t)

    def afficher(self) -> None:
        """Affiche le réseau seul dans le terminal.

        Chaque noeud est représenté par 'o' (ou 'E' pour l'entrée), et les arcs
        par '-' (horizontaux) ou '|' (verticaux). Un résumé textuel suit la grille.
        """
        print(self.texte_reseau())
        print("Noeud d'entrée : {}".format(self.noeud_entree))
        print("{} noeuds, {} arcs".format(len(self.noeuds), len(self.arcs)))

    def texte_reseau(self) -> str:
        """Construit la représentation ASCII du réseau (utilisée par afficher)."""
        if not self.noeuds:
            return "(réseau vide)"
        # On ne dessine que le rectangle qui contient le réseau
        imin = min(c[0] for c in self.noeuds.values())
        jmin = min(c[1] for c in self.noeuds.values())
        hauteur = max(c[0] for c in self.noeuds.values()) - imin + 1
        largeur = max(c[1] for c in self.noeuds.values()) - jmin + 1
        # Grille 2x plus grande pour placer les arcs entre les noeuds
        grille = [[" "] * (2 * largeur - 1) for _ in range(2 * hauteur - 1)]
        for n, (i, j) in self.noeuds.items():
            grille[2 * (i - imin)][2 * (j - jmin)] = "E" if n == self.noeud_entree else "o"
        for n1, n2 in self.arcs:
            (i1, j1), (i2, j2) = self.noeuds[n1], self.noeuds[n2]
            if abs(i1 - i2) + abs(j1 - j2) != 1:
                continue  # arc entre cases non voisines : non représentable
            grille[i1 + i2 - 2 * imin][j1 + j2 - 2 * jmin] = "-" if i1 == i2 else "|"
        return "\n".join("".join(l).rstrip() for l in grille)

    def afficher_avec_terrain(self, t: Terrain) -> None:
        """Affiche le terrain avec le réseau superposé.

        '+' : noeud sur une case vide, 'T' : noeud sur un obstacle,
        'C' : client, 'E' : entrée ; les cases sans noeud gardent leur symbole.
        """
        positions = set(self.noeuds.values())
        for ligne, l in enumerate(t.cases):
            texte = ""
            for colonne, c in enumerate(l):
                if (ligne, colonne) in positions:
                    if c == Case.OBSTACLE:
                        texte += "T"
                    elif c == Case.VIDE:
                        texte += "+"
                    else:
                        texte += SYMBOLES[c]
                else:
                    texte += SYMBOLES[c]
            print(texte)

    def calculer_cout(self, t: Terrain) -> float:
        """Coût en M€ : 1,5 par arc, 2 par noeud sur obstacle, 1 par autre noeud."""
        cout = 0
        for _ in self.arcs:
            cout += 1.5
        for n in self.noeuds.values():
            if t[n[0]][n[1]] == Case.OBSTACLE:
                cout += 2
            else:
                cout += 1
        return cout
