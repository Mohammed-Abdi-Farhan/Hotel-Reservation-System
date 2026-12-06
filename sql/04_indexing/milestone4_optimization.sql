-- ==============================================================================
-- MILESTONE 4: STORAGE, INDEXING & QUERY OPTIMIZATION
-- Weeks 10, 11, and 12
-- Database Engine: PostgreSQL 14+
-- Description:script demonstrating Normalization proofs, 
--              Physical Storage tuning, and Cost-Based Query Optimization.
-- ==============================================================================

-- ==============================================================================
-- SECTION 1: WEEK 10 - DATABASE DESIGN THEORY & NORMALIZATION
-- ==============================================================================
-- Objective: Prove that the schema is in BCNF and metadata constraints are enforced.

-- 1.1: Metadata Verification (Proving the Relational Mapping)
-- We query the system catalogs to prove that the RoomType table is decomposed 
-- and strictly linked via Foreign Keys.
SELECT 
    tc.table_name AS "Child_Table",
    kcu.column_name AS "Foreign_Key",
    ccu.table_name AS "Referenced_Table",
    ccu.column_name AS "Referenced_Column"
FROM information_schema.table_constraints AS tc
JOIN information_schema.key_column_usage AS kcu
    ON tc.constraint_name = kcu.constraint_name
JOIN information_schema.constraint_column_usage AS ccu
    ON ccu.constraint_name = tc.constraint_name
WHERE tc.constraint_type = 'FOREIGN KEY' 
AND tc.table_name IN ('room', 'reservation')
ORDER BY tc.table_name;

-- 1.2: Verifying Schema Decomposition (BCNF)
-- Room does not contain base_price. RoomType does. 
-- This eliminates the transitive dependency (room_id -> type_id -> base_price).
SELECT 
    r.room_number, 
    rt.name AS room_category, 
    rt.base_price AS nightly_rate
FROM Room r
JOIN RoomType rt ON r.type_id = rt.type_id
LIMIT 5;


-- ==============================================================================
-- SECTION 2: WEEK 11 - STORAGE, INDEXING, AND PERFORMANCE
-- ==============================================================================
-- Objective: Analyze disk storage and implement strategic indexing to reduce 
-- disk I/O on our massive 117,430+ row Fact_Booking table.

-- 2.1: Storage Baseline (Before Indexing)
-- We check the physical disk size of the Fact_Booking table and its current indexes.
SELECT 
    relname AS "Object_Name",
    pg_size_pretty(pg_total_relation_size(relid)) AS "Total_Disk_Size",
    pg_size_pretty(pg_relation_size(relid)) AS "Table_Size",
    pg_size_pretty(pg_total_relation_size(relid) - pg_relation_size(relid)) AS "Index_Size"
FROM pg_catalog.pg_statio_user_tables 
WHERE relname = 'fact_booking';

-- 2.2: Clean Slate (Dropping existing indexes to measure "Before" performance)
DROP INDEX IF EXISTS idx_fact_property;
DROP INDEX IF EXISTS idx_fact_composite;

-- 2.3: Analyze Table Statistics (Crucial for the Query Planner)
-- The ANALYZE command updates the query planner's statistics, ensuring it makes 
-- accurate cost-based decisions on which indexes to use.
ANALYZE Fact_Booking;

-- 2.4: Indexing Strategy Implementation
-- We implement a B-Tree Index (Standard for equality/range) 
-- AND a Composite Index (Optimized for queries filtering on multiple columns).
CREATE INDEX idx_fact_property ON Fact_Booking(property_id);
CREATE INDEX idx_fact_composite ON Fact_Booking(property_id, room_id, date_key);

-- 2.5: Storage Baseline (After Indexing)
-- Notice how the "Index_Size" has increased. This is the storage trade-off for speed.
SELECT 
    relname AS "Object_Name",
    pg_size_pretty(pg_total_relation_size(relid)) AS "Total_Disk_Size",
    pg_size_pretty(pg_total_relation_size(relid) - pg_relation_size(relid)) AS "Index_Size"
FROM pg_catalog.pg_statio_user_tables 
WHERE relname = 'fact_booking';


-- ==============================================================================
-- SECTION 3: WEEK 12 - QUERY PROCESSING AND OPTIMIZATION
-- ==============================================================================
-- Objective: Demonstrate Cost-Based Optimization by comparing Execution Plans.
-- We use EXPLAIN (ANALYZE, BUFFERS, VERBOSE) to reveal memory usage and CPU cost.

-- 3.1: THE "BEFORE" STATE (Simulating a missing index on a massive table)
-- We temporarily drop the single-column index to force a Sequential Scan.
DROP INDEX IF EXISTS idx_fact_property;

-- Run the Execution Plan (Seq Scan)
EXPLAIN (ANALYZE, BUFFERS, VERBOSE)
SELECT SUM(revenue) 
FROM Fact_Booking 
WHERE property_id = 1 
AND room_id = 5;

-- 3.2: THE "AFTER" STATE (Applying the B-Tree Index)
-- We recreate the single-column index to compare the execution plans.
CREATE INDEX idx_fact_property ON Fact_Booking(property_id);

-- Run the EXACT same Execution Plan again (Index Scan / Bitmap Heap Scan)
EXPLAIN (ANALYZE, BUFFERS, VERBOSE)
SELECT SUM(revenue) 
FROM Fact_Booking 
WHERE property_id = 1 
AND room_id = 5;

-- 3.3: Advanced Query Rewriting (Heuristic Optimization)
-- We demonstrate how rewriting a query can alter the execution strategy.
-- Instead of a standard JOIN, we use a CTE (Common Table Expression) to aggregate
-- before joining, which can sometimes prevent massive intermediate result sets.

-- Original Query
EXPLAIN ANALYZE
SELECT p.name, SUM(f.revenue) AS total_revenue
FROM Property p
JOIN Fact_Booking f ON p.property_id = f.property_id
WHERE f.date_key >= 20260101
GROUP BY p.name;

-- Optimized CTE Rewrite
EXPLAIN ANALYZE
WITH PreAggregatedRevenue AS (
    SELECT property_id, SUM(revenue) AS total_rev
    FROM Fact_Booking
    WHERE date_key >= 20260101
    GROUP BY property_id
)
SELECT p.name, pr.total_rev AS total_revenue
FROM Property p
JOIN PreAggregatedRevenue pr ON p.property_id = pr.property_id;

-- ==============================================================================
-- END OF MILESTONE 4 SCRIPT
-- ==============================================================================