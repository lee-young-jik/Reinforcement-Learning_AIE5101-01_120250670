"""Run: python -m unittest discover -s comparison -p 'test_merge_reversal.py'."""
import unittest
from merge_reversal import ReversalMonitor

class ReversalTests(unittest.TestCase):
    def test_small_motion_does_not_start_attempt(self):
        m=ReversalMonitor()
        for y in (5,4.7,4.9,5): self.assertEqual(m.observe(650,y,False,False),0)
        self.assertEqual(m.attempts,0)

    def test_return_once_then_new_attempt(self):
        m=ReversalMonitor()
        for _ in range(2):
            self.assertEqual(m.observe(650,4.4,False,False),0)
            self.assertEqual(m.observe(650,4.7,False,False),0)
            self.assertEqual(m.observe(650,4.9,False,False),1)
            self.assertEqual(m.observe(650,5,False,False),0)
        self.assertEqual(m.penalizable_reversals,2)

    def test_risk_latched_until_return(self):
        m=ReversalMonitor()
        m.observe(650,4.4,False,False)
        m.observe(650,4.2,False,True)
        self.assertEqual(m.observe(650,4.9,False,False),0)
        self.assertEqual(m.risk_exempt_reversals,1)
        m.observe(650,4.3,False,False)
        self.assertEqual(m.observe(650,4.9,False,False),1)

    def test_completed_merge_not_reversal(self):
        m=ReversalMonitor()
        m.observe(650,4.3,False,False)
        m.observe(651,.5,True,False)
        self.assertEqual(m.observe(653,5,True,False),0)
        self.assertEqual(m.reversals,0)

    def test_outside_merge_zone_excluded(self):
        m=ReversalMonitor()
        m.observe(620,4.4,False,False)
        self.assertEqual(m.attempts,0)
        m.observe(699,4.4,False,False)
        self.assertEqual(m.observe(701,5,False,False),0)
        self.assertEqual(m.reversals,0)

if __name__=='__main__': unittest.main()
