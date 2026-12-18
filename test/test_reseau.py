
import unittest
import xmlrunner

from Reseau import Reseau
from Terrain import Terrain, Case

class TestReseau(unittest.TestCase):

    def test_definition_entree(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (0, 1))
        r.definir_entree(1)
        self.assertEqual(r.noeud_entree, 1)
        r.definir_entree(0)
        self.assertEqual(r.noeud_entree, 0)
        # Un noeud inexistant ne peut pas être l'entrée
        r.definir_entree(5)
        self.assertEqual(r.noeud_entree, -1)

    def test_ajout_noeud(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(3, (1, 2))
        self.assertEqual(r.noeuds, {0: (0, 0), 3: (1, 2)})
        # Clé négative refusée
        r.ajouter_noeud(-1, (2, 2))
        self.assertNotIn(-1, r.noeuds)
        # Clé déjà existante : le noeud n'est pas écrasé
        r.ajouter_noeud(0, (5, 5))
        self.assertEqual(r.noeuds[0], (0, 0))
        self.assertEqual(len(r.noeuds), 2)

    def test_ajout_arc(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (0, 1))
        r.ajouter_noeud(2, (1, 1))
        r.ajouter_arc(0, 1)
        self.assertIn((0, 1), r.arcs)
        # L'arc est stocké dans l'ordre (petit, grand)
        r.ajouter_arc(2, 1)
        self.assertIn((1, 2), r.arcs)
        self.assertNotIn((2, 1), r.arcs)
        # Pas de doublon, dans un sens ou dans l'autre
        r.ajouter_arc(1, 0)
        self.assertEqual(r.arcs.count((0, 1)), 1)
        # Pas d'arc vers un noeud inexistant
        r.ajouter_arc(0, 9)
        self.assertEqual(len(r.arcs), 2)

    def test_validation_correcte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)
        r.arcs.append((3, 4))

        self.assertTrue(r.valider_reseau())

    def test_validation_incorrecte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)

        self.assertFalse(r.valider_reseau())

    def test_distribution_correcte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)
        r.arcs.append((3, 4))

        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.VIDE, Case.VIDE],
                [Case.CLIENT, Case.VIDE, Case.CLIENT],
        ]

        self.assertTrue(r.valider_distribution(t))

    def test_distribution_incorrecte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)
        r.arcs.append((3, 4))

        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.VIDE, Case.VIDE],
                [Case.CLIENT, Case.CLIENT, Case.CLIENT],
        ]

        self.assertFalse(r.valider_distribution(t))

    def test_validation_sans_entree(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        self.assertFalse(r.valider_reseau())

    def test_distribution_client_non_relie(self):
        # Le noeud du client existe mais n'est pas relié à l'entrée
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (0, 1))
        r.definir_entree(0)
        t = Terrain()
        t.cases = [[Case.ENTREE, Case.CLIENT]]
        self.assertFalse(r.valider_distribution(t))
        r.ajouter_arc(0, 1)
        self.assertTrue(r.valider_distribution(t))

    def test_calcul_cout(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (0, 1))
        r.ajouter_noeud(2, (0, 2))
        r.ajouter_arc(0, 1)
        r.ajouter_arc(1, 2)
        t = Terrain()
        t.cases = [[Case.ENTREE, Case.OBSTACLE, Case.CLIENT]]
        # 2 arcs * 1.5 + 1 (entrée) + 2 (obstacle) + 1 (client)
        self.assertAlmostEqual(r.calculer_cout(t), 7.0)

    def test_texte_reseau(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (0, 1))
        r.ajouter_noeud(2, (1, 1))
        r.definir_entree(0)
        r.ajouter_arc(0, 1)
        r.ajouter_arc(1, 2)
        self.assertEqual(r.texte_reseau(), "E-o\n  |\n  o")

if __name__ == "__main__":
    unittest.main(testRunner=xmlrunner.XMLTestRunner(output="test-reports"))
