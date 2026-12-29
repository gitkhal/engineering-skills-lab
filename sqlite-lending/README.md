# Equipment lending database (SQLite)

A normalized relational database for a fictional engineering lab's loanable equipment. It demonstrates constraints, foreign keys, joins, aggregates, partial indexes, transactions, and query-plan inspection.

## Run

Python 3.9+; SQLite ships with the standard library. No external packages.

```sh
python3 lending.py --as-of 2026-01-12
python3 -m unittest discover -s tests -v
```

The demo creates a fresh **in-memory database** from `schema.sql` and `seed.sql`. It never overwrites a local database.

### Example report

```csv
CATEGORY UTILIZATION
category,total_assets,on_loan,available
Embedded,2,0,2
Instrumentation,3,2,1

OVERDUE LOANS
asset_tag,model_name,display_name,due_date
LAB-001,Bench oscilloscope,Member A,2026-01-09
```

## Data model

```mermaid
erDiagram
    EQUIPMENT_TYPE ||--o{ ASSET : describes
    ASSET ||--o{ LOAN : has
    MEMBER ||--o{ LOAN : borrows
```

- Type metadata lives in the equipment-type table, independent of individual asset tags.
- Each loan references an existing asset and member.
- A partial unique index prevents two simultaneous open loans for one asset without deleting lending history.
- Loan dates use canonical ISO strings. The Python interface validates calendar dates; SQL checks length and chronological ordering.
- Batch checkout uses one transaction; if any requested asset is unavailable, no loan in the batch is committed.
- SQL views combine normalized tables and summarize utilization without storing duplicate counts.

The overdue query uses a parameterized report date. The demo displays SQLite's actual query plan; the planner can choose different plans as data volume and statistics change.

## Practice extensions

1. Add a reservation queue with expiration and test competing reservations.
2. Compare query plans using larger generated datasets.
3. Design a small REST API around the transaction functions.

Synthetic data and AI-assisted reference implementation, intended for practice and study.
