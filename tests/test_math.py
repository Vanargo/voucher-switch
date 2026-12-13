from itertools import product, combinations
import unittest

import numpy as np

from voucher_switch.core import DEMO, compare, estimate_by_group, status
from voucher_switch.audit import audit


class FixedLists(unittest.TestCase):
    def test_examples(self):
        rows, cells = compare(*DEMO, [0]*8)
        audit(rows, cells)
        a = rows[0]
        self.assertEqual((a["estimate"], a["variance"], a["replacements"], a["status"]),
                         (5000, 12500000, 2, "rare"))
        self.assertEqual((rows[6]["low"], rows[6]["high"]), (0, 5000))
        self.assertEqual(rows[3]["estimate"], a["estimate"])
        value, _, _ = estimate_by_group(np.array([1]+[0]*7+[1,0,0,0]),
                                        np.array([1,1,0,0]+[1]*4+[0]*4),
                                        np.ones(12), np.array([0]*4+[1]*8))
        self.assertEqual(value, 0)
        u, p, t, y = map(np.array, DEMO)
        possible = [1250*((u-p) @ ((2*t-1)*(y-z))) for z in product([0,1], repeat=8)]
        self.assertEqual((min(possible), max(possible)), (0, 5000))

    def test_randomization(self):
        u, p, _, y1 = map(np.array, DEMO)
        y0 = np.array([1,0,1,0,1,0,0,1])
        values = []
        for a,b in product(combinations(range(4),2), combinations(range(4,8),1)):
            t = np.zeros(8)
            t[list(a+b)] = 1
            g = np.repeat([0,1],4)
            values.append(estimate_by_group(u-p,t,np.where(t,y1,y0),g)[0])
        self.assertEqual(len(values),24)
        self.assertAlmostEqual(np.mean(values), 1250*((u-p) @ (y1-y0)))

    def test_reverse_and_edges(self):
        u,p,t,y = DEMO
        a = compare(u,p,t,y,[0]*8)[0]
        b = compare(p,u,t,y,[0]*8)[0]
        self.assertEqual(a[0]["variance"], b[0]["variance"])
        self.assertEqual(a[0]["estimate"], -b[0]["estimate"])
        self.assertEqual(a[6]["high"], -b[6]["low"])
        for x in (0,1):
            rows,cells = compare([x]*8,[x]*8,t,y,[0]*8)
            audit(rows,cells)
            self.assertTrue(all(r["status"]=="same" for r in rows))
        for t,state in [([1]*8,"missing_arm"),([0]+[1]*7,"small_arm")]:
            rows,cells = compare(u,p,t,y,[0]*8)
            audit(rows,cells)
            self.assertEqual(rows[0]["status"],state)
        from statistics import NormalDist
        self.assertEqual(status("U-P",False,NormalDist().inv_cdf(.975),1,[20,20],False)[2],"unclear")
        self.assertEqual(status("U-P",False,1,0,[20,20],False)[2],"zero_variance")
