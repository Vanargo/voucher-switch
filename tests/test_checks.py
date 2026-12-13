import io
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
import warnings

import numpy as np

from voucher_switch.__main__ import main, verify
from voucher_switch.audit import audit
from voucher_switch.core import compare, summary, DEMO
from voucher_switch.data import FEATURES, parse, validate_zip
from voucher_switch.rank import fit, position, select
from voucher_switch.runs import Run


def dataset():
    return (",".join(["data_id","label","is_treat"]+FEATURES)+"\n"+
            "".join(f"00{i},{i%2},{(i//2)%2},"+",".join([str(i)]*83)+"\n" for i in range(8)))


class Inputs(unittest.TestCase):
    def test_bad_rows(self):
        raw = dataset()
        for bad in (raw.replace("f1,", "z,"),raw.replace("000,", "001,"),
                    raw.replace("000,", ","),raw.replace("000,0,", "000,2,"),
                    raw.replace("000,0,0,0,", "000,0,0,inf,"),raw[:-8]):
            with self.assertRaises(ValueError):
                parse(io.StringIO(bad),8)

    def test_duplicate_archive(self):
        with tempfile.TemporaryDirectory() as home:
            p = Path(home)/"bad.zip"
            with warnings.catch_warnings(), ZipFile(p,"w") as z:
                warnings.simplefilter("ignore", UserWarning)
                for _ in range(2):
                    z.writestr("a","b")
            with self.assertRaises(ValueError):
                validate_zip(p)
            with patch("voucher_switch.data.digest",return_value="wrong"), patch.object(Path,"stat") as st:
                st.return_value.st_size = 101629017
                with self.assertRaises(ValueError):
                    validate_zip(p)
            from voucher_switch.data import ZIP_HASH
            from types import SimpleNamespace
            fake = SimpleNamespace(stat=lambda: SimpleNamespace(st_size=101629017))
            with patch("voucher_switch.data.digest",return_value=ZIP_HASH), patch("voucher_switch.data.ZipFile",return_value=ZipFile(p)):
                with self.assertRaisesRegex(ValueError,"members"):
                    validate_zip(fake)

    def test_blind(self):
        raw = dataset()
        flipped = raw.splitlines()
        for i in range(1,9):
            key, label, t, rest = flipped[i].split(",",3)
            flipped[i] = ",".join([key,str(1-int(label)),str(1-int(t)),rest])
        a = parse(io.StringIO(raw),8,True)
        b = parse(io.StringIO("\n".join(flipped)),8,True)
        self.assertEqual(a[0][0],"000")
        with self.assertRaises(IndexError):
            _ = a[2]
        train = np.random.default_rng(42).normal(size=(600,83))
        t = np.arange(600)%2
        y = (np.arange(600)//2)%2
        for simple in (True,False):
            results = [fit(train,t,y,block[1],simple,{}) for block in (a,b)]
            np.testing.assert_array_equal(*results)
            for i in (0,1):
                np.testing.assert_array_equal(*[position(a[0],x-i*z) for x,z in results])

    def test_ties(self):
        keys = list("abc")
        score = np.array([3.,3.,1.])
        for k in (0,1,3):
            sets = []
            for ids,s in ((keys,score),(keys[::-1],score[::-1])):
                selected,ties = select(position(ids,s),s,k)
                self.assertEqual(ties,2 if k==1 else 0)
                sets.append(set(np.array(ids)[selected]))
            self.assertEqual(*sets)
            self.assertEqual(len(sets[0]),k)
        for k in (-1,4,1.5,True):
            with self.assertRaises(ValueError):
                select(position(keys,score),score,k)


class Integrity(unittest.TestCase):
    def test_output(self):
        with tempfile.TemporaryDirectory() as home, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            target = Path(home)/"demo"
            with patch("sys.argv",["vs","demo","--out",str(target)]):
                self.assertEqual(main(),0)
                self.assertEqual(main(),2)
            verify(target)
            with (target/"results.csv").open("a") as f:
                f.write("changed")
            with self.assertRaises(ArithmeticError):
                verify(target)
            broken = Path(home)/"broken"
            with self.assertRaises(RuntimeError):
                with Run(broken,"demo"):
                    raise RuntimeError()
            with self.assertRaises(ArithmeticError):
                verify(broken)

    def test_plan_guard(self):
        rows,cells = compare(*DEMO,[0]*8,case="main",primary=True)
        for r in rows:
            if r["pair"] in ("U-P","U-R"):
                r["status"] = "U"
                r["low"], r["high"] = 1,2
        rows[1]["status"] = "R"
        self.assertIn("S0 U-R",summary(rows)["failed"])
        rows[0]["status"] = "P"
        self.assertTrue(summary(rows)["h2"])
        rows[0]["estimate"] = 42
        with self.assertRaises(ArithmeticError):
            audit(rows,cells)

    def test_continuous(self):
        rng = np.random.default_rng(3)
        for n in (16,123,1000):
            for _ in range(5):
                u,p = [rng.permutation(n)<n//3 for _ in range(2)]
                t,y = rng.integers(2,size=(2,n))
                g = rng.integers(3,size=n)
                audit(*compare(u,p,t,y,g,primary=True))
