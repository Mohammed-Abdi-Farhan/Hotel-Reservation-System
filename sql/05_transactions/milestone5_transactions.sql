-- ==============================================================================
-- MILESTONE 5: TRANSACTION PROCESSING, CONCURRENCY, AND RECOVERY
-- Week 13
-- Database: hotel_enterprise
-- Description: Demonstrates manual transaction control, ACID properties,
--              concurrency control (locking), and recovery (rollback).
-- ==============================================================================

-- ==============================================================================
-- SECTION 1: TRANSACTION CONTROL (ACID PROPERTIES)
-- ==============================================================================
-- We demonstrate Atomicity manually. A transaction must complete entirely
-- or fail entirely. We will insert a Reservation and a Payment together.

-- 1.1: Start a Transaction
BEGIN;

-- 1.2: Insert a valid Reservation (Room 101, Guest 1, future dates)
INSERT INTO Reservation (guest_id, room_id, check_in, check_out, status, total_amount)
VALUES (1, 1, '2027-06-01', '2027-06-05', 'Confirmed', 500.00);

-- 1.3: Insert the associated Payment
INSERT INTO Payment (reservation_id, amount, payment_method, payment_status)
VALUES (currval('reservation_reservation_id_seq'), 500.00, 'Credit Card', 'Completed');

-- 1.4: Commit the Transaction (Save to disk permanently)
COMMIT;

-- Verify the data exists:
SELECT * FROM Reservation WHERE check_in = '2027-06-01';


-- ==============================================================================
-- SECTION 2: RECOVERY MECHANISMS (ROLLBACK & FAULT TOLERANCE)
-- ==============================================================================
-- We demonstrate Atomicity failure. If the payment fails, the reservation
-- must NOT be saved. We simulate a failure by rolling back.

-- 2.1: Start a Transaction
BEGIN;

-- 2.2: Insert a Reservation
INSERT INTO Reservation (guest_id, room_id, check_in, check_out, status, total_amount)
VALUES (2, 2, '2027-07-01', '2027-07-05', 'Confirmed', 600.00);

-- 2.3: Simulate a System Failure or Invalid Payment (e.g., Card Declined)
-- The application detects the error and issues a ROLLBACK.

ROLLBACK;

-- Verify the data was NOT saved (It should return 0 rows):
SELECT * FROM Reservation WHERE check_in = '2027-07-01';


-- ==============================================================================
-- SECTION 3: CONCURRENCY CONTROL (LOCKING)
-- ==============================================================================
-- We demonstrate explicit Row-Level Locking. This prevents other transactions
-- from modifying or booking the same room while we are processing it.

-- 3.1: Start a Transaction
BEGIN;

-- 3.2: Lock the Room Row (Simulating a user about to book Room 301)
-- The FOR UPDATE clause locks this row until the transaction ends.
SELECT room_id, room_number, status 
FROM Room 
WHERE room_id = 5 
FOR UPDATE;

-- 3.3: If another user tries to update this room right now, they will wait
-- until this transaction is committed or rolled back.

-- 3.4: Update the room status to 'Occupied' (Simulating booking)
UPDATE Room SET status = 'Occupied' WHERE room_id = 5;

-- 3.5: Commit the Transaction
COMMIT;


-- ==============================================================================
-- SECTION 4: THE GIST EXCLUSION CONSTRAINT (THE BULLETPROOF CONCURRENCY SHIELD)
-- ==============================================================================
-- This is the ultimate concurrency control mechanism implemented in Milestone 1.
-- It prevents double-booking mathematically at the database engine level, 
-- bypassing the need for application-level race condition checks.

SELECT pg_get_constraintdef(oid) AS "Constraint Definition"
FROM pg_constraint 
WHERE conname = 'no_overlapping_bookings';

-- ==============================================================================
-- END OF MILESTONE 5 SCRIPT
-- ==============================================================================