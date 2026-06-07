-- All SQL for the locations table.
-- Each query is delimited by a "-- name: <identifier>" marker and read by
-- queries.py at startup.
-- Parameters use asyncpg's $N positional style.
-- Consolidate all sql statements in a single sql file so that:
-- 1. The sql statements are easier to read.
-- 2. Leverage the code completion or color syntax coding.
-- 3. No more mixing with python constructs and quotes. We use pure SQL with asyncpg $N positional style

-- name: create_location
INSERT INTO locations (id, name, latitude, longitude, tags, created_at, updated_at)
VALUES ($1, $2, $3, $4, $5, $6, $7)
RETURNING id, name, latitude, longitude, tags, created_at, updated_at;

-- name: get_location
SELECT id, name, latitude, longitude, tags, created_at, updated_at
FROM   locations
WHERE  id = $1;

-- name: list_locations
SELECT id, name, latitude, longitude, tags, created_at, updated_at
FROM   locations
ORDER  BY name DESC
LIMIT  $1
OFFSET $2;

-- name: list_locations_by_tag
SELECT id, name, latitude, longitude, tags, created_at, updated_at
FROM   locations
WHERE  tags @> ARRAY[$1]::text[]
ORDER  BY created_at DESC
LIMIT  $2
OFFSET $3;

-- name: count_locations
SELECT COUNT(*) FROM locations;

-- name: count_locations_by_tag
SELECT COUNT(*) FROM locations WHERE tags @> ARRAY[$1]::text[];

-- name: update_location
UPDATE locations
SET    name        = COALESCE($2, name),
       latitude    = COALESCE($3, latitude),
       longitude   = COALESCE($4, longitude),
       tags        = COALESCE($5, tags),
       updated_at  = $6
WHERE  id = $1
RETURNING id, name, latitude, longitude, tags, created_at, updated_at;

-- name: delete_location
DELETE FROM locations WHERE id = $1 RETURNING id;
