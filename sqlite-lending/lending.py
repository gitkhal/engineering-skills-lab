"""Equipment lending reference demo using only Python's standard library."""
import argparse
import csv
import sqlite3
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OVERDUE = """
SELECT asset_tag, model_name, display_name, due_date
FROM active_loans WHERE due_date < ? ORDER BY due_date, asset_tag
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def initialize(db):
    db.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
    db.executescript((ROOT / "seed.sql").read_text(encoding="utf-8"))


def iso(value):
    # Python validates actual calendar dates; the SQL layer enforces ordering.
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("Expected YYYY-MM-DD")
    return value


def checkout(db, member_id, asset_ids, checkout_date, due_date):
    """Loan every requested asset atomically, or roll back the whole batch."""
    checkout_date, due_date = iso(checkout_date), iso(due_date)
    if not asset_ids:
        raise ValueError("At least one asset is required")
    with db:
        db.executemany("""
            INSERT INTO loan(asset_id, member_id, checkout_date, due_date)
            VALUES (?, ?, ?, ?)
        """, [(asset_id, member_id, checkout_date, due_date)
              for asset_id in asset_ids])


def return_asset(db, asset_id, returned_date):
    """Close exactly one current loan; historic rows stay intact."""
    returned_date = iso(returned_date)
    with db:
        cursor = db.execute("""
            UPDATE loan SET returned_date = ?
            WHERE asset_id = ? AND returned_date IS NULL
        """, (returned_date, asset_id))
        if cursor.rowcount != 1:
            raise ValueError("Asset has no open loan")


def print_query(db, query, parameters=()):
    cursor = db.execute(query, parameters)
    output = csv.writer(sys.stdout, lineterminator="\n")
    output.writerow([column[0] for column in cursor.description])
    output.writerows(cursor)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--as-of", default="2026-01-12",
                        help="Report date, YYYY-MM-DD (default: 2026-01-12)")
    args = parser.parse_args()
    try:
        as_of = iso(args.as_of)
    except ValueError as exc:
        parser.error(str(exc))
    db = connect()
    try:
        initialize(db)
        print("CATEGORY UTILIZATION")
        print_query(db, "SELECT * FROM category_utilization ORDER BY category")
        print("\nOVERDUE LOANS")
        print_query(db, OVERDUE, (as_of,))
        print("\nQUERY PLAN")
        print_query(db, "EXPLAIN QUERY PLAN " + OVERDUE, (as_of,))
    finally:
        db.close()


if __name__ == "__main__":
    main()
