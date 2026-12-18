"""Stratégies de configuration d'un réseau électrique (patron de conception Stratégie)."""

import heapq

from Terrain import Terrain, Case

# Coûts utilisés par Reseau.calculer_cout (en M€)
COUT_ARC = 1.5
COUT_NOEUD = 1
COUT_NOEUD_OBSTACLE = 2

TypeConfig = tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]


def voisins_case(t: Terrain, i: int, j: int) -> list[tuple[int, int]]:
    """Cases voisines (haut, bas, gauche, droite) à l'intérieur du terrain."""
    res = []
    for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        ni, nj = i + di, j + dj
        if 0 <= ni < len(t.cases) and 0 <= nj < len(t.cases[ni]):
            res.append((ni, nj))
    return res


def cout_case(t: Terrain, case: tuple[int, int]) -> float:
    """Coût pour prolonger le réseau jusqu'à une case : un arc + un noeud."""
    if t[case[0]][case[1]] == Case.OBSTACLE:
        return COUT_ARC + COUT_NOEUD_OBSTACLE
    return COUT_ARC + COUT_NOEUD


def construire_config(entree: tuple[int, int], cases: list[tuple[int, int]],
                      liaisons: list[tuple[tuple[int, int], tuple[int, int]]]) -> TypeConfig:
    """Transforme des cases et des liaisons (en coordonnées) en (noeud_entree, noeuds, arcs)."""
    noeuds = {}
    ids = {}
    for case in cases:
        if case not in ids:
            ids[case] = len(noeuds)
            noeuds[ids[case]] = case
    arcs = []
    for a, b in liaisons:
        n1, n2 = sorted((ids[a], ids[b]))
        if (n1, n2) not in arcs:
            arcs.append((n1, n2))
    return ids.get(entree, -1), noeuds, arcs


class StrategieReseau:
    """Interface commune à toutes les stratégies."""

    def configurer(self, t: Terrain) -> TypeConfig:  # pylint: disable=unused-argument
        """Retourne (noeud_entree, noeuds, arcs) pour le terrain t."""
        return -1, {}, []


class StrategieReseauManuelle(StrategieReseau):
    """L'utilisateur construit le réseau case par case dans le terminal.

    À chaque tour, le terrain et le réseau sont affichés ; l'utilisateur donne
    les coordonnées d'un nouveau noeud, puis choisit à quels noeuds voisins
    existants il est relié. Le premier noeud est placé automatiquement sur
    l'entrée. Taper 'fin' termine la saisie.

    La fonction de saisie est injectable (paramètre `saisie`) pour pouvoir
    tester la stratégie sans clavier.
    """

    def __init__(self, saisie=input):
        self.saisie = saisie

    @staticmethod
    def _afficher(t: Terrain, positions: dict[tuple[int, int], int]) -> None:
        largeur = max((len(l) for l in t.cases), default=0)
        print("    " + "".join(str(j % 10) for j in range(largeur)))
        for i, l in enumerate(t.cases):
            texte = ""
            for j, c in enumerate(l):
                if (i, j) in positions:
                    texte += "T" if c == Case.OBSTACLE else ("E" if c == Case.ENTREE else "+")
                else:
                    texte += {Case.VIDE: "~", Case.OBSTACLE: "X",
                              Case.CLIENT: "C", Case.ENTREE: "E"}[c]
            print("{:3} {}".format(i, texte))

    def configurer(self, t: Terrain) -> TypeConfig:
        entree = t.get_entree()
        if entree == (-1, -1):
            print("Le terrain n'a pas d'entrée électrique.")
            return -1, {}, []
        noeuds = {0: entree}
        positions = {entree: 0}
        arcs = []
        print("Configuration manuelle : le noeud 0 est placé sur l'entrée {}.".format(entree))
        print("Entrez 'ligne colonne' pour ajouter un noeud, ou 'fin' pour terminer.")
        while True:
            self._afficher(t, positions)
            reponse = self.saisie("Nouveau noeud (ligne colonne) ou 'fin' : ").strip().lower()
            if reponse in ("fin", "q", ""):
                break
            try:
                i, j = (int(x) for x in reponse.split())
            except ValueError:
                print("Saisie invalide : tapez deux entiers séparés par un espace.")
                continue
            if not (0 <= i < len(t.cases) and 0 <= j < len(t.cases[i])):
                print("Coordonnées hors du terrain.")
                continue
            if (i, j) in positions:
                print("Il y a déjà un noeud sur cette case.")
                continue
            voisins = [positions[v] for v in voisins_case(t, i, j) if v in positions]
            if not voisins:
                print("Le noeud doit être placé à côté d'un noeud existant.")
                continue
            n = len(noeuds)
            noeuds[n] = (i, j)
            positions[(i, j)] = n
            if len(voisins) == 1:
                choix = voisins
            else:
                texte = self.saisie("Relier le noeud {} à quels voisins parmi {} ? "
                                    "(numéros séparés par des espaces, vide = tous) : "
                                    .format(n, voisins)).strip()
                try:
                    choix = [int(x) for x in texte.split()] if texte else voisins
                except ValueError:
                    choix = voisins
                choix = [v for v in choix if v in voisins] or voisins
            for v in choix:
                arcs.append((min(n, v), max(n, v)))
        return 0, noeuds, arcs


class StrategieReseauSimple(StrategieReseau):
    """Première approche naïve : un « peigne ».

    Une ligne horizontale complète passe par l'entrée, et une colonne verticale
    part de cette ligne pour chaque colonne contenant un client. Le réseau est
    toujours valide mais ignore les obstacles et coûte cher.
    """

    def configurer(self, t: Terrain) -> TypeConfig:
        entree = t.get_entree()
        if entree == (-1, -1):
            return -1, {}, []
        ie = entree[0]
        cases = [(ie, j) for j in range(t.largeur)]
        liaisons = [((ie, j), (ie, j + 1)) for j in range(t.largeur - 1)]
        for j in sorted({c[1] for c in t.get_clients()}):
            lignes = [c[0] for c in t.get_clients() if c[1] == j] + [ie]
            for i in range(min(lignes), max(lignes) + 1):
                cases.append((i, j))
            for i in range(min(lignes), max(lignes)):
                liaisons.append(((i, j), (i + 1, j)))
        return construire_config(entree, cases, liaisons)


class StrategieReseauAuto(StrategieReseau):
    """Configuration automatique optimisée (heuristique d'arbre de Steiner).

    On part de l'entrée. Tant qu'il reste des clients non reliés, on cherche
    avec l'algorithme de Dijkstra le chemin le moins cher entre le réseau déjà
    construit et le client non relié le plus proche, puis on ajoute ce chemin.
    Le coût d'une case suit Reseau.calculer_cout : passer sur un obstacle
    coûte plus cher, donc les obstacles sont contournés quand c'est rentable.
    """

    def configurer(self, t: Terrain) -> TypeConfig:
        entree = t.get_entree()
        if entree == (-1, -1):
            return -1, {}, []
        dans_reseau = {entree}
        liaisons = []
        restants = set(t.get_clients())
        while restants:
            chemin = self._plus_court_chemin(t, dans_reseau, restants)
            if chemin is None:
                break  # client inaccessible (ne devrait pas arriver)
            for a, b in zip(chemin, chemin[1:]):
                liaisons.append((a, b))
            dans_reseau.update(chemin)
            restants -= set(chemin)
        cases = [entree] + sorted(dans_reseau - {entree})
        return construire_config(entree, cases, liaisons)

    @staticmethod
    def _plus_court_chemin(t: Terrain, depart: set, cibles: set):
        """Dijkstra multi-sources : chemin le moins cher du réseau vers une cible."""
        dist = {c: 0.0 for c in depart}
        precedent = {}
        file = [(0.0, c) for c in depart]
        heapq.heapify(file)
        while file:
            d, case = heapq.heappop(file)
            if d > dist.get(case, float("inf")):
                continue
            if case in cibles:
                chemin = [case]
                while chemin[-1] in precedent:
                    chemin.append(precedent[chemin[-1]])
                return chemin[::-1]
            for v in voisins_case(t, *case):
                nd = d + cout_case(t, v)
                if nd < dist.get(v, float("inf")):
                    dist[v] = nd
                    precedent[v] = case
                    heapq.heappush(file, (nd, v))
        return None
