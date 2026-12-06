SELECT 
    tc.table_name AS "Subclass Table",
    kcu.column_name AS "Shared Key Column",
    tc.constraint_type AS "Constraint Type",
    ccu.table_name AS "Referenced Superclass"
FROM 
    information_schema.table_constraints AS tc
JOIN 
    information_schema.key_column_usage AS kcu
    ON tc.constraint_name = kcu.constraint_name
JOIN 
    information_schema.constraint_column_usage AS ccu
    ON ccu.constraint_name = tc.constraint_name
WHERE 
    tc.table_name IN ('guest', 'staff')
    AND tc.constraint_type IN ('PRIMARY KEY', 'FOREIGN KEY')
ORDER BY 
    tc.table_name, tc.constraint_type DESC;