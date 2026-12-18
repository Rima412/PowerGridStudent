
import os
import tempfile
import unittest
import xml.dom.minidom
import xmlrunner

from Terrain import Terrain
from Reseau import Reseau
from AffichageHTML import svg_reseau, exporter_html


class TestAffichage(unittest.TestCase):

    def setUp(self):
        self.terrain = Terrain()
        self.terrain.charger("terrains/t1.txt")
        self.reseau = Reseau()
        self.reseau.configurer(self.terrain)

    def test_svg_bien_forme(self):
        svg = svg_reseau(self.terrain, self.reseau)
        doc = xml.dom.minidom.parseString(svg)
        # une case par rectangle, un cercle par noeud, une ligne par arc
        self.assertEqual(len(doc.getElementsByTagName("rect")), 10 * 21)
        self.assertEqual(len(doc.getElementsByTagName("circle")), len(self.reseau.noeuds))
        self.assertEqual(len(doc.getElementsByTagName("line")), len(self.reseau.arcs))

    def test_export_html(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, "res.html")
            exporter_html(self.terrain, self.reseau, chemin)
            with open(chemin, encoding="utf-8") as f:
                contenu = f.read()
        self.assertIn("<svg", contenu)
        self.assertIn("{} M€".format(self.reseau.calculer_cout(self.terrain)), contenu)

if __name__ == "__main__":
    unittest.main(testRunner=xmlrunner.XMLTestRunner(output="test-reports"))
