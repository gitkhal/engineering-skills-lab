import pathlib
import sqlite3
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lending import connect, initialize, checkout, return_asset, OVERDUE


class LendingTests(unittest.TestCase):
    def setUp(self):
        self.db = connect()
        initialize(self.db)

    def tearDown(self):
        self.db.close()

    def test_category_utilization(self):
        rows = self.db.execute("SELECT * FROM category_utilization ORDER BY category")
        self.assertEqual([tuple(row) for row in rows],
                         [("Embedded", 2, 0, 2), ("Instrumentation", 3, 2, 1)])

    def test_overdue_join_and_boundary(self):
        rows = self.db.execute(OVERDUE, ("2026-01-12",))
        self.assertEqual([tuple(r) for r in rows],
                         [("LAB-001", "Bench oscilloscope", "Member A", "2026-01-09")])
        self.assertEqual(self.db.execute(OVERDUE, ("2026-01-09",)).fetchall(), [])

    def test_foreign_key(self):
        with self.assertRaises(sqlite3.IntegrityError):
            checkout(self.db, 999, [5], "2026-01-10", "2026-01-20")

    def test_unique_open_loan(self):
        with self.assertRaises(sqlite3.IntegrityError):
            checkout(self.db, 3, [1], "2026-01-10", "2026-01-20")

    def test_atomic_batch_rollback(self):
        # Asset 5 is available; asset 1 is already checked out.
        with self.assertRaises(sqlite3.IntegrityError):
            checkout(self.db, 3, [5, 1], "2026-01-10", "2026-01-20")
        self.assertIsNone(self.db.execute("SELECT id FROM loan WHERE asset_id=5").fetchone())

    def test_atomic_batch_success(self):
        checkout(self.db, 3, [2, 5], "2026-01-10", "2026-01-20")
        rows = self.db.execute("""
            SELECT asset_id FROM loan WHERE member_id=3 AND returned_date IS NULL
            ORDER BY asset_id
        """)
        self.assertEqual([r[0] for r in rows], [2, 5])

    def test_return_and_reloan(self):
        return_asset(self.db, 1, "2026-01-10")
        checkout(self.db, 3, [1], "2026-01-11", "2026-01-20")
        count = self.db.execute("SELECT COUNT(*) FROM loan WHERE asset_id=1").fetchone()[0]
        self.assertEqual(count, 2)
        return_asset(self.db, 1, "2026-01-15")
        with self.assertRaises(ValueError):
            return_asset(self.db, 1, "2026-01-16")

    def test_date_constraints(self):
        with self.assertRaises(ValueError):
            checkout(self.db, 1, [5], "2026-02-30", "2026-03-02")
        with self.assertRaises(sqlite3.IntegrityError):
            checkout(self.db, 1, [5], "2026-01-15", "2026-01-13")
        with self.assertRaises(sqlite3.IntegrityError):
            return_asset(self.db, 1, "2026-01-01")

    def test_overdue_index_exists(self):
        plan = self.db.execute(
            "EXPLAIN QUERY PLAN SELECT id FROM loan WHERE returned_date IS NULL AND due_date < ?",
            ("2026-01-12",)
        )
        self.assertTrue(any("open_loan_by_due" in row[3] for row in plan))


if __name__ == "__main__":
    unittest.main()
