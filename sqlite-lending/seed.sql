-- Fictional equipment and member labels; no personal information.
BEGIN;
INSERT INTO member VALUES (1, 'Member A'), (2, 'Member B'), (3, 'Member C');
INSERT INTO equipment_type VALUES
    (1, 'Bench oscilloscope', 'Instrumentation'),
    (2, 'USB logic analyzer', 'Instrumentation'),
    (3, 'Development board', 'Embedded');
INSERT INTO asset VALUES
    (1, 'LAB-001', 1),
    (2, 'LAB-002', 1),
    (3, 'LAB-003', 2),
    (4, 'LAB-004', 3),
    (5, 'LAB-005', 3);
INSERT INTO loan VALUES
    (1, 1, 1, '2026-01-02', '2026-01-09', NULL),
    (2, 2, 2, '2026-01-02', '2026-01-10', '2026-01-05'),
    (3, 3, 2, '2026-01-06', '2026-01-13', NULL),
    (4, 4, 3, '2026-01-01', '2026-01-08', '2026-01-08');
COMMIT;
