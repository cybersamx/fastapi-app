CREATE TABLE IF NOT EXISTS locations
(
    id         VARCHAR(36) DEFAULT gen_random_uuid(),
    name       VARCHAR(64) NOT NULL,
    latitude   REAL NOT NULL,
    longitude  REAL NOT NULL,
    tags       TEXT[] DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT locations_pkey PRIMARY KEY (id)
);

INSERT INTO locations (name, latitude, longitude, tags)
    VALUES ('Tokyo', 35.6895, 139.6917, ARRAY['city', 'capital', 'Asia']);
INSERT INTO locations (name, latitude, longitude, tags)
    VALUES ('Beijing', 36.9042, 116.4074, ARRAY['city', 'capital', 'Asia']);
INSERT INTO locations (name, latitude, longitude, tags)
    VALUES ('Kuala Lumpur', 3.1319, 101.6841, ARRAY['city', 'capital', 'Asia']);
INSERT INTO locations (name, latitude, longitude, tags)
    VALUES ('Auckland', -36.8509, 174.7650, ARRAY['city', 'Asia']);
INSERT INTO locations (name, latitude, longitude, tags)
    VALUES ('Boston', 42.3555, -71.0565, ARRAY['city', 'North America']);
INSERT INTO locations (name, latitude, longitude, tags)
    VALUES ('New York', 40.7128, -74.0060, ARRAY['city', 'North America']);
INSERT INTO locations (name, latitude, longitude, tags)
    VALUES ('Los Angeles', 34.0522, -118.2437, ARRAY['city', 'North America']);
INSERT INTO locations (name, latitude, longitude, tags)
    VALUES ('Buenos Aires', -34.6037, -58.3816, ARRAY['city', 'capital', 'South America']);
INSERT INTO locations (name, latitude, longitude, tags)
    VALUES ('Sao Paulo', -23.5505, -46.6333, ARRAY['city', 'South America']);
