
import unittest
import xmlrunner

from Terrain import Terrain, Case
from Reseau import Reseau
from StrategieReseau import (StrategieReseauAuto, StrategieReseauManuelle,
                             StrategieReseauSimple)


class TestStrategiesReseau(unittest.TestCase):

    def test_config_auto(self):
        r = Reseau()
        r.set_strategie(StrategieReseauAuto())

        t = Terrain()
        t.charger("terrains/t1.txt")
        r.configurer(t)

        self.assertTrue(r.valider_reseau())
        self.assertTrue(r.valider_distribution(t))

        t.charger("terrains/t2.txt")
        r.configurer(t)

        self.assertTrue(r.valider_reseau())
        self.assertTrue(r.valider_distribution(t))

    def test_config_auto_entree_sur_noeud_entree(self):
        t = Terrain()
        t.charger("terrains/t1.txt")
        entree, noeuds, _ = StrategieReseauAuto().configurer(t)
        self.assertEqual(noeuds[entree], t.get_entree())

    def test_config_auto_arcs_entre_voisins(self):
        # Chaque arc doit relier deux cases voisines (ligne ou colonne)
        for fichier in ("terrains/t1.txt", "terrains/t2.txt"):
            t = Terrain()
            t.charger(fichier)
            _, noeuds, arcs = StrategieReseauAuto().configurer(t)
            for n1, n2 in arcs:
                (i1, j1), (i2, j2) = noeuds[n1], noeuds[n2]
                self.assertEqual(abs(i1 - i2) + abs(j1 - j2), 1)

    def test_config_auto_evite_obstacle(self):
        # Deux chemins de même longueur : l'un passe par un obstacle, l'autre non.
        # L'algorithme doit choisir le chemin sans obstacle (moins cher).
        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.OBSTACLE],
                [Case.VIDE, Case.CLIENT],
        ]
        r = Reseau()
        r.configurer(t)
        self.assertTrue(r.valider_distribution(t))
        self.assertNotIn((0, 1), r.noeuds.values())
        self.assertAlmostEqual(r.calculer_cout(t), 6.0)

    def test_config_auto_traverse_obstacle_si_rentable(self):
        # Traverser l'obstacle (+1 M€) est moins cher que le contourner (+5 M€)
        t = Terrain()
        t.cases = [
                [Case.VIDE, Case.VIDE, Case.VIDE],
                [Case.ENTREE, Case.OBSTACLE, Case.CLIENT],
        ]
        r = Reseau()
        r.configurer(t)
        self.assertEqual(sorted(r.noeuds.values()), [(1, 0), (1, 1), (1, 2)])
        self.assertAlmostEqual(r.calculer_cout(t), 7.0)

    def test_config_auto_moins_chere_que_simple(self):
        for fichier in ("terrains/t1.txt", "terrains/t2.txt"):
            t = Terrain()
            t.charger(fichier)
            auto, simple = Reseau(), Reseau()
            auto.configurer(t)
            simple.set_strategie(StrategieReseauSimple())
            simple.configurer(t)
            self.assertTrue(simple.valider_reseau())
            self.assertTrue(simple.valider_distribution(t))
            self.assertLess(auto.calculer_cout(t), simple.calculer_cout(t))

    def test_config_sans_entree(self):
        t = Terrain()
        t.cases = [[Case.VIDE, Case.CLIENT]]
        r = Reseau()
        r.configurer(t)
        self.assertEqual(r.noeud_entree, -1)
        self.assertFalse(r.valider_reseau())

    def test_config_manuelle(self):
        # Saisies simulées : on relie l'entrée (0,0) au client (0,2)
        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.VIDE, Case.CLIENT],
                [Case.VIDE, Case.VIDE, Case.VIDE],
        ]
        saisies = iter(["0 1", "5 5", "0 1", "abc", "0 2", "fin"])
        r = Reseau()
        r.set_strategie(StrategieReseauManuelle(saisie=lambda _: next(saisies)))
        r.configurer(t)
        self.assertEqual(r.noeuds, {0: (0, 0), 1: (0, 1), 2: (0, 2)})
        self.assertEqual(r.arcs, [(0, 1), (1, 2)])
        self.assertTrue(r.valider_reseau())
        self.assertTrue(r.valider_distribution(t))

    def test_config_manuelle_choix_voisins(self):
        # Le 4e noeud a deux voisins : l'utilisateur choisit de ne relier que le noeud 3
        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.VIDE],
                [Case.VIDE, Case.CLIENT],
        ]
        saisies = iter(["0 1", "1 0", "1 1", "2", "fin"])
        r = Reseau()
        r.set_strategie(StrategieReseauManuelle(saisie=lambda _: next(saisies)))
        r.configurer(t)
        self.assertEqual(r.arcs, [(0, 1), (0, 2), (2, 3)])
        self.assertTrue(r.valider_distribution(t))

if __name__ == "__main__":
    unittest.main(testRunner=xmlrunner.XMLTestRunner(output="test-reports"))
