import unittest
from purete import cristallisation, analyser
from modele import F, energie

class Controle(unittest.TestCase):
    def test_inventaire(self):
        d=analyser()
        self.assertAlmostEqual(d[-1]["Mg"]*d[-1]["solide_g"],28.177)
        self.assertAlmostEqual(d[-1]["Ni_figure_g"]/d[0]["Ni_figure_g"],0.711828,places=5)
    def test_fermeture(self):
        m=cristallisation(134.13)
        self.assertAlmostEqual(m*58.6934/(154.75+6*18.01528)+(F-energie()[0]-m)*0.13413,133.4)
    def test_incompatible(self):
        with self.assertRaises(ValueError):
            cristallisation(137.84)

if __name__=="__main__":
    unittest.main()
