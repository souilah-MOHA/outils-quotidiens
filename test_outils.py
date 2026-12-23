import tempfile
import unittest
from datetime import date
from pathlib import Path

import doublons
import planning
import ranger


class AvecDossier(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)

    def fichier(self, nom, texte="x"):
        chemin = self.d / nom
        chemin.parent.mkdir(exist_ok=True)
        chemin.write_text(texte)


class TestRanger(AvecDossier):
    def test_simulation_ne_touche_rien(self):
        self.fichier("photo.JPG")
        ranger.preparer(self.d)
        self.assertEqual([f.name for f in self.d.iterdir()], ["photo.JPG"])

    def test_ranger_deux_fois_puis_annuler(self):
        self.fichier("a.pdf", "premier")
        ranger.appliquer(self.d, ranger.preparer(self.d))
        self.fichier("a.pdf", "second")
        ranger.appliquer(self.d, ranger.preparer(self.d))
        self.assertEqual((self.d / "Documents/a.pdf").read_text(), "premier")
        self.assertEqual((self.d / "Documents/a (1).pdf").read_text(), "second")
        self.assertEqual(ranger.annuler(self.d), 2)
        contenus = sorted(f.read_text() for f in self.d.glob("*.pdf"))
        self.assertEqual(contenus, ["premier", "second"])


class TestDoublons(AvecDossier):
    def test_trouve_seulement_les_identiques(self):
        self.fichier("a.txt", "abc")
        self.fichier("sous/b.txt", "abc")
        self.fichier("c.txt", "abd")
        groupes = doublons.trouver(self.d)
        self.assertEqual([[f.name for f in g] for g in groupes], [["a.txt", "b.txt"]])


class TestPlanning(unittest.TestCase):
    def test_respecte_les_coefficients(self):
        r = planning.repartir({"Maths": 4, "Physique": 3, "Anglais": 2}, 9)
        self.assertEqual([r.count(m) for m in ("Maths", "Physique", "Anglais")], [4, 3, 2])

    def test_finit_la_veille(self):
        s = planning.creer({"Maths": 1}, date(2027, 5, 1), date(2027, 5, 4))
        self.assertEqual(len(s), 6)
        self.assertEqual(s[-1][0].date(), date(2027, 5, 3))
        self.assertEqual(planning.en_ics(s).count("BEGIN:VEVENT"), 6)


if __name__ == "__main__":
    unittest.main()
