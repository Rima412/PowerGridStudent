"""Représentation d'un terrain : grille de cases (vide, obstacle, client, entrée)."""

from enum import Enum


class Case(Enum):
    """Type d'une case du terrain."""
    VIDE = 0
    OBSTACLE = 1
    CLIENT = 2
    ENTREE = 4


# Correspondance caractère du fichier -> type de case
CARACTERES = {
    "~": Case.VIDE,
    "C": Case.CLIENT,
    "E": Case.ENTREE,
    " ": Case.OBSTACLE,
}

# Correspondance type de case -> caractère affiché
SYMBOLES = {
    Case.VIDE: "~",
    Case.OBSTACLE: "X",
    Case.CLIENT: "C",
    Case.ENTREE: "E",
}


class Terrain:
    """Terrain rectangulaire décrit par une liste de lignes de Case."""

    def __init__(self):
        self.largeur = 0
        self.hauteur = 0
        self.cases = []

    def charger(self, fichier):
        """Lit un fichier texte et remplit le terrain.

        Tout caractère inconnu est considéré comme un obstacle, et les lignes
        trop courtes sont complétées par des obstacles pour obtenir un rectangle.
        """
        self.cases = []
        with open(fichier, "r", encoding="utf-8") as f:
            for ligne in f:
                # rstrip au lieu de [:-1] : la dernière ligne peut ne pas
                # se terminer par un retour à la ligne
                ligne = ligne.rstrip("\r\n")
                self.cases.append([CARACTERES.get(c, Case.OBSTACLE) for c in ligne])
        ligne_max = max((len(l) for l in self.cases), default=0)
        for l in self.cases:
            l.extend([Case.OBSTACLE] * (ligne_max - len(l)))
        self.largeur = ligne_max
        self.hauteur = len(self.cases)

    def __getitem__(self, l):
        return self.cases[l]

    def get_clients(self) -> list[tuple[int, int]]:
        """Retourne les coordonnées (ligne, colonne) de tous les clients."""
        clients = []
        for i, l in enumerate(self.cases):
            for j, c in enumerate(l):
                if c == Case.CLIENT:
                    clients.append((i, j))
        return clients

    def get_entree(self) -> tuple[int, int]:
        """Retourne les coordonnées de l'entrée électrique, ou (-1, -1) s'il n'y en a pas."""
        for i, l in enumerate(self.cases):
            for j, c in enumerate(l):
                if c == Case.ENTREE:
                    return (i, j)
        return (-1, -1)

    def afficher(self):
        """Affiche le terrain dans le terminal."""
        for l in self.cases:
            print("".join(SYMBOLES[c] for c in l))
