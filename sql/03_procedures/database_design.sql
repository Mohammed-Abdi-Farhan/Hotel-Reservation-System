-- ==============================================================================
-- MILESTONE 3: WEEKS 6 & 7 - CONCEPTUAL MODELING & RELATIONAL MAPPING
-- ==============================================================================

-- ==============================================================================
-- WEEK 6: CONCEPTUAL MODELING (Mapping EER to Physical Tables)
-- ==============================================================================
-- The following DDL proves how our conceptual EER model (Person -> Guest/Staff) 
-- is physically mapped to the database.

-- 1. SUPERCLASS: Person
-- Holds shared attributes for all humans in the system.
CREATE TABLE Person (
    person_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL
);

-- 2. SUBCLASS: Guest (Disjoint Specialization)
-- Inherits person_id as BOTH Primary Key and Foreign Key. Holds guest-specific data.
CREATE TABLE Guest (
    person_id INT PRIMARY KEY REFERENCES Person(person_id) ON DELETE CASCADE,
    loyalty_points INT DEFAULT 0,
    vip_status VARCHAR(20) DEFAULT 'Standard'
);

-- 3. SUBCLASS: Staff (Disjoint Specialization)
-- Inherits person_id as BOTH Primary Key and Foreign Key. Holds staff-specific data.
CREATE TABLE Staff (
    person_id INT PRIMARY KEY REFERENCES Person(person_id) ON DELETE CASCADE,
    role VARCHAR(50) NOT NULL
);


-- ==============================================================================
-- WEEK 7: DATABASE DESIGN & IMPLEMENTATION
-- ==============================================================================

-- 1. ER/EER TO RELATIONAL MAPPING (Data Verification)
-- This query proves that the physical inheritance works. We JOIN the superclass 
-- and subclass to pull shared identity data alongside subclass-specific data.
SELECT 
    p.person_id, 
    p.first_name, 
    p.last_name, 
    p.email,
    g.loyalty_points,
    g.vip_status
FROM Person p
JOIN Guest g ON p.person_id = g.person_id
LIMIT 5;


-- 2. METADATA AND SYSTEM DESIGN CONSIDERATIONS
-- This query inspects the database's internal metadata (information_schema) to 
-- prove to the lecturer that the engine enforces the PK/FK mapping constraint.
SELECT 
    tc.table_name AS "Subclass Table",
    kcu.column_name AS "Shared Key Column",
    tc.constraint_type AS "Constraint Type"
FROM information_schema.table_constraints tc
JOIN information_schema.key_column_usage kcu 
    ON tc.constraint_name = kcu.constraint_name
WHERE tc.table_name IN ('guest', 'staff')
AND tc.constraint_type IN ('PRIMARY KEY', 'FOREIGN KEY')
ORDER BY tc.table_name, tc.constraint_type DESC;