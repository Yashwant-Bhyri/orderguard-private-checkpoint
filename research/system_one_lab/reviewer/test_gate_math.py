import unittest
from gate_math import zero_error_upper as ub, exact_paired_p as p, approximate_roots as roots
class TestGates(unittest.TestCase):
    def test_bound(self): self.assertGreater(ub(298),.01); self.assertLess(ub(299),.01)
    def test_tiny_pilot(self): self.assertGreater(ub(16),.17); self.assertGreater(ub(32),.08)
    def test_pair(self): self.assertEqual(p(5,0),.0625); self.assertEqual(p(0,0),1)
    def test_relabel(self): self.assertEqual(p(6,1),p(1,6))
    def test_approx_direction(self): self.assertGreater(roots(.05,.50), roots(.05,.1))
    def test_invalid(self):
        for f,args in ((ub,(0,)),(p,(-1,2)),(roots,(.5,.2))):
            with self.assertRaises(ValueError): f(*args)
if __name__=='__main__': unittest.main()
