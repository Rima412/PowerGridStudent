"""Démonstration de PowerGrid.

Utilisation :
    python PowerGrid.py                      # terrain t1, sans saisie manuelle
    python PowerGrid.py terrains/t2.txt      # autre terrain
    python PowerGrid.py terrains/t1.txt --manuel   # ajoute la configuration manuelle
"""

import sys

from Terrain import Terrain
from Reseau import Reseau
from StrategieReseau import StrategieReseauManuelle, StrategieReseauSimple
from AffichageHTML import exporter_html


def tester_strategie(nom, reseau, terrain, fichier_html=None):
    """Configure le réseau, affiche le résultat et l'exporte en HTML si demandé."""
    print("======= Configuration {}".format(nom))
    reseau.configurer(terrain)
    if reseau.valider_reseau() and reseau.valider_distribution(terrain):
        print("Configuration valide trouvée")
        print("Cout : {}M€".format(reseau.calculer_cout(terrain)))
        reseau.afficher_avec_terrain(terrain)
        if fichier_html:
            exporter_html(terrain, reseau, fichier_html, "PowerGrid - " + nom)
            print("Affichage graphique : {}".format(fichier_html))
    else:
        print("Pas de configuration valide trouvée.")
    print()


def main():
    """Point d'entrée : charge un terrain et compare les stratégies."""
    fichier = "terrains/t1.txt"
    arguments = [a for a in sys.argv[1:] if not a.startswith("--")]
    if arguments:
        fichier = arguments[0]

    terrain = Terrain()
    terrain.charger(fichier)
    print("Terrain chargé :")
    terrain.afficher()
    print()

    reseau = Reseau()

    reseau.set_strategie(StrategieReseauSimple())
    tester_strategie("simple (peigne)", reseau, terrain, "resultat_simple.html")

    # Stratégie par défaut du réseau : automatique optimisée
    reseau = Reseau()
    tester_strategie("automatique", reseau, terrain, "resultat_auto.html")
    print("Réseau seul :")
    reseau.afficher()
    print()

    if "--manuel" in sys.argv:
        reseau.set_strategie(StrategieReseauManuelle())
        tester_strategie("manuelle", reseau, terrain, "resultat_manuel.html")


if __name__ == "__main__":
    main()
