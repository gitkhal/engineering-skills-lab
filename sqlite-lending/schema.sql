-- Normalized equipment lending schema. SQLite 3.8+.
PRAGMA foreign_keys = ON;

CREATE TABLE member (
    id INTEGER PRIMARY KEY,
    display_name TEXT NOT NULL CHECK (length(trim(display_name)) > 0)
);

CREATE TABLE equipment_type (
    id INTEGER PRIMARY KEY,
    model_name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL CHECK (length(trim(category)) > 0)
);

CREATE TABLE asset (
    id INTEGER PRIMARY KEY,
    asset_tag TEXT NOT NULL UNIQUE,
    type_id INTEGER NOT NULL REFERENCES equipment_type(id)
);

CREATE TABLE loan (
    id INTEGER PRIMARY KEY,
    asset_id INTEGER NOT NULL REFERENCES asset(id),
    member_id INTEGER NOT NULL REFERENCES member(id),
    checkout_date TEXT NOT NULL CHECK (length(checkout_date) = 10),
    due_date TEXT NOT NULL CHECK (length(due_date) = 10 AND due_date >= checkout_date),
    returned_date TEXT CHECK (
        returned_date IS NULL OR
        (length(returned_date) = 10 AND returned_date >= checkout_date)
    )
);

-- Historic loans remain valid, but each asset can have only one open loan.
CREATE UNIQUE INDEX one_open_loan_per_asset ON loan(asset_id)
WHERE returned_date IS NULL;

-- Supports member histories and overdue reports.
CREATE INDEX loan_by_member_date ON loan(member_id, checkout_date);
CREATE INDEX open_loan_by_due ON loan(due_date) WHERE returned_date IS NULL;

CREATE VIEW active_loans AS
SELECT l.id, a.asset_tag, t.model_name, m.display_name,
       l.checkout_date, l.due_date
FROM loan AS l
JOIN asset AS a ON a.id = l.asset_id
JOIN equipment_type AS t ON t.id = a.type_id
JOIN member AS m ON m.id = l.member_id
WHERE l.returned_date IS NULL;

CREATE VIEW category_utilization AS
SELECT t.category,
       COUNT(a.id) AS total_assets,
       COUNT(l.id) AS on_loan,
       COUNT(a.id) - COUNT(l.id) AS available
FROM equipment_type AS t
JOIN asset AS a ON a.type_id = t.id
LEFT JOIN loan AS l ON l.asset_id = a.id AND l.returned_date IS NULL
GROUP BY t.category;
