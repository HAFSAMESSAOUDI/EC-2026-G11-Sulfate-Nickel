import unittest
from recyclage import Input,simulate
class Test(unittest.TestCase):
    def test_closure(self):
        for r in (0,.4,.9):
            for e in (0,.3,.6,.8):
                a=simulate(Input(recycle=r,evaporation=e)); self.assertLess(abs(a['mass_error_kg_h']),1e-6); self.assertLessEqual(a['recovery_pct'],100.00001)
    def test_no_evap(self): self.assertEqual(simulate(Input(evaporation=0))['crystals_kg_h'],0)
    def test_washing(self): self.assertLess(simulate()['impurities'][4]['final_ppm'],simulate(Input(repulp=0))['impurities'][4]['final_ppm'])
if __name__=='__main__': unittest.main()
