import unittest
import sqlite3
import numpy as np
from sklearn.datasets import load_digits
from pipeline import ROOT, split, shift_right, threshold_for_budget


class PipelineTests(unittest.TestCase):
    def test_disjoint_splits(self):
        y = load_digits().target
        parts = split(y)
        self.assertEqual(sorted(np.concatenate(parts)), list(range(len(y))))
        for p in parts:
            self.assertEqual(len(set(y[p])), 10)

    def test_shift_has_no_wrap(self):
        x = np.array([[[1, 2, 3], [4, 5, 6]]])
        np.testing.assert_array_equal(shift_right(x), [[[0, 1, 2], [0, 4, 5]]])

    def test_budget_ties(self):
        scores = np.array([.1, .2, .2, .9])
        self.assertEqual((scores < threshold_for_budget(scores, .5)).sum(), 1)
        self.assertEqual((scores < threshold_for_budget(scores, 0)).sum(), 0)
        with self.assertRaises(ValueError):
            threshold_for_budget(scores, 1)

    def test_sql_denominator(self):
        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE predictions(model,batch,truth,prediction,review)")
        db.executemany("INSERT INTO predictions VALUES ('M','X',?,?,?)",
                       [(1, 1, 0), (1, 2, 0), (2, 3, 1)])
        sql = (ROOT / "audit.sql").read_text()
        record = db.execute(sql).fetchone()
        self.assertEqual(record[2:6], (3, 2, 1, 1))
        self.assertEqual(record[-1], 50.0)
        db.execute("UPDATE predictions SET review=1")
        self.assertIsNone(db.execute(sql).fetchone()[-1])
        db.close()
