/* =========================================================================
   ICS 2404: ADVANCED DATABASE MANAGEMENT SYSTEMS
   PROJECT: HOTEL RESERVATION SYSTEM
   MILESTONE 6: DATA WAREHOUSING, OLAP & BUSINESS INTELLIGENCE
   ========================================================================= */

-- =========================================================================
-- SECTION 1: ANALYTICAL QUERIES (BUSINESS INTELLIGENCE)
-- =========================================================================

-- 1.1 Revenue per Branch
-- Business Question: Which hotel branch generates the highest total revenue?
-- Technique: Basic Aggregation, GROUP BY, and Joins.
SELECT 
    p.name AS branch,
    TO_CHAR(SUM(f.revenue), 'FM999,999,999,999.00') AS total_revenue
FROM fact_booking f
JOIN property p ON p.property_id = f.property_id
GROUP BY p.name
ORDER BY SUM(f.revenue) DESC;

-- 1.2 Top 5 Room Types by Revenue
-- Business Question: Which room categories are the most profitable?
-- Technique: Three-way Join (fact_booking -> room -> roomtype).
SELECT 
    rt.name AS room_type,
    TO_CHAR(SUM(f.revenue), 'FM999,999,999,999.00') AS total_revenue
FROM fact_booking f
JOIN room r ON r.room_id = f.room_id
JOIN roomtype rt ON rt.type_id = r.type_id
GROUP BY rt.name
ORDER BY SUM(f.revenue) DESC
LIMIT 5;

-- 1.3 Month-over-Month Revenue Growth
-- Business Question: Are our sales growing compared to the previous month?
-- Technique: Common Table Expressions (CTEs) and Window Functions (LAG).
WITH monthly_revenue AS (
    SELECT 
        p.name AS branch,
        d.year,
        d.month,
        SUM(f.revenue) AS revenue
    FROM fact_booking f
    JOIN property p ON p.property_id = f.property_id
    JOIN dim_date d ON d.date_key = f.date_key
    GROUP BY p.name, d.year, d.month
)
SELECT 
    branch, 
    year, 
    month, 
    revenue,
    LAG(revenue) OVER (PARTITION BY branch ORDER BY year, month) AS prev_month_rev,
    ROUND(
        ((revenue - LAG(revenue) OVER (PARTITION BY branch ORDER BY year, month)) 
        / NULLIF(LAG(revenue) OVER (PARTITION BY branch ORDER BY year, month), 0)) * 100, 
    2) AS growth_pct
FROM monthly_revenue
ORDER BY branch, year, month;

-- 1.4 Branch Ranking
-- Business Question: Rank the branches from best to worst based on revenue.
-- Technique: Window Functions (RANK).
SELECT 
    p.name AS branch,
    TO_CHAR(SUM(f.revenue), 'FM999,999,999,999.00') AS total_revenue,
    RANK() OVER (ORDER BY SUM(f.revenue) DESC) AS revenue_rank
FROM fact_booking f
JOIN property p ON p.property_id = f.property_id
GROUP BY p.name
ORDER BY revenue_rank;


-- =========================================================================
-- SECTION 2: PERFORMANCE OPTIMIZATION & TUNING
-- =========================================================================

-- 2.1 The "Before" State (Sequential Scan)
-- Drop the index to simulate an unoptimized database
DROP INDEX IF EXISTS idx_fact_date;

-- Run EXPLAIN ANALYZE to see the query plan
-- EXPECTED: "Seq Scan on fact_booking" (High execution time)
EXPLAIN (ANALYZE, BUFFERS)
SELECT SUM(revenue) 
FROM fact_booking 
WHERE date_key = 20260515;

-- 2.2 The "After" State (Cost-Based Index Optimization)
-- Create the B-Tree index and update statistics
CREATE INDEX idx_fact_date ON fact_booking(date_key);
ANALYZE fact_booking;

-- Run EXPLAIN ANALYZE on the EXACT SAME query
-- EXPECTED: "Bitmap Index Scan" or "Index Scan" (Much lower execution time)
EXPLAIN (ANALYZE, BUFFERS)
SELECT SUM(revenue) 
FROM fact_booking 
WHERE date_key = 20260515;


-- =========================================================================
-- SECTION 3: DATA WAREHOUSING (MATERIALIZED VIEWS)
-- =========================================================================

-- 3.1 Creating the Materialized View
-- Pre-computes the heavy analytical query and stores it physically on disk.
CREATE MATERIALIZED VIEW mv_monthly_revenue AS
SELECT 
    p.name AS branch, 
    d.year, 
    d.month, 
    SUM(f.revenue) AS total_revenue
FROM fact_booking f
JOIN property p ON p.property_id = f.property_id
JOIN dim_date d ON d.date_key = f.date_key
GROUP BY p.name, d.year, d.month;

-- 3.2 Refreshing and Querying the View
-- (Run this to update the cached data or to view the results)
REFRESH MATERIALIZED VIEW mv_monthly_revenue;
SELECT * FROM mv_monthly_revenue LIMIT 10;

./venv/Scripts/python.exe -m uvicorn api.main:app --reload
http://127.0.0.1:8000