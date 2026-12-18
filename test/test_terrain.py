
import os
import tempfile
import unittest
import xmlrunner

from Terrain import Terrain, Case

class TestTerrain(unittest.TestCase):

    def test_chargement(self):
        t = Terrain()
        t.charger("terrains/t1.txt")
        self.assertEqual(t.hauteur, 10)
        self.assertEqual(t.largeur, 21)
        self.assertEqual(t[0][0], Case.VIDE)
        self.assertEqual(t[1][2], Case.OBSTACLE)
        self.assertEqual(t[2][10], Case.CLIENT)
        self.assertEqual(t[9][17], Case.ENTREE)
        self.assertEqual(t.get_entree(), (9, 17))
        self.assertEqual(sorted(t.get_clients()), [(2, 10), (4, 17), (7, 6)])

    def test_chargement_lignes_irregulieres(self):
        # Dernière ligne sans retour à la ligne, lignes de longueurs différentes,
        # caractère inconnu considéré comme un obstacle
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("E~C\n~?\n~")
            chemin = f.name
        try:
            t = Terrain()
            t.charger(chemin)
        finally:
            os.remove(chemin)
        self.assertEqual(t.hauteur, 3)
        self.assertEqual(t.largeur, 3)
        self.assertEqual(t[0], [Case.ENTREE, Case.VIDE, Case.CLIENT])
        self.assertEqual(t[1], [Case.VIDE, Case.OBSTACLE, Case.OBSTACLE])
        self.assertEqual(t[2], [Case.VIDE, Case.OBSTACLE, Case.OBSTACLE])

    def test_rechargement(self):
        # Charger un deuxième terrain remplace complètement le premier
        t = Terrain()
        t.charger("terrains/t1.txt")
        t.charger("terrains/t2.txt")
        self.assertEqual(t.get_entree(), (5, 4))
        self.assertEqual(t.hauteur, 10)

    def test_get_entree(self):
        t = Terrain()
        t.cases = [
                [Case.VIDE, Case.VIDE, Case.ENTREE],
                [Case.CLIENT, Case.CLIENT, Case.CLIENT],
        ]
        entree = t.get_entree()
        self.assertIsNotNone(entree)
        self.assertEqual(entree[0], 0)
        self.assertEqual(entree[1], 2)

    def test_accesseur(self):
        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.VIDE, Case.VIDE],
                [Case.CLIENT, Case.CLIENT, Case.CLIENT],
        ]
        self.assertEqual(t[0][0], Case.ENTREE)
        self.assertEqual(t[0][1], Case.VIDE)
        self.assertEqual(t[1][2], Case.CLIENT)

    def test_get_entree_absente(self):
        t = Terrain()
        t.cases = [[Case.VIDE, Case.CLIENT]]
        self.assertEqual(t.get_entree(), (-1, -1))

    def test_get_clients(self):
        t = Terrain()
        t.cases = [
                [Case.CLIENT, Case.VIDE, Case.ENTREE],
                [Case.OBSTACLE, Case.CLIENT, Case.CLIENT],
        ]
        self.assertEqual(t.get_clients(), [(0, 0), (1, 1), (1, 2)])

if __name__ == "__main__":
    unittest.main(testRunner=xmlrunner.XMLTestRunner(output="test-reports"))
