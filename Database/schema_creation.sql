


-- DWH 
CREATE SCHEMA IF NOT EXISTS dwh;
SET search_path TO dwh;

-- Dimensions
CREATE TABLE IF NOT EXISTS dim_date (
  date_id   INT PRIMARY KEY,
  full_date DATE UNIQUE,
  year      INT,
  quarter   INT,
  month     INT,
  week      INT,
  weekday   INT
);

CREATE TABLE IF NOT EXISTS dim_country (
  country_id   SERIAL PRIMARY KEY,
  country_name VARCHAR(100) UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_customer (
  customer_key SERIAL PRIMARY KEY,
  customer_id  INT UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_product (
  product_id  SERIAL PRIMARY KEY,
  stock_code  VARCHAR(50) UNIQUE,
  description TEXT
);


-- Facts tables
CREATE TABLE IF NOT EXISTS fact_sales (
  sales_id     BIGSERIAL PRIMARY KEY,
  date_id      INT NOT NULL REFERENCES dim_date(date_id),
  country_id   INT NOT NULL REFERENCES dim_country(country_id),
  customer_key INT NOT NULL REFERENCES dim_customer(customer_key),
  product_id   INT NOT NULL REFERENCES dim_product(product_id),

  quantity     INT           NOT NULL CHECK (quantity >= 0),
  unit_price   NUMERIC(10,2) NOT NULL CHECK (unit_price >= 0),
  total_amount NUMERIC(12,2) NOT NULL CHECK (total_amount >= 0),
  line_count   INT           NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS fact_returns (
  return_id          BIGSERIAL PRIMARY KEY,
  date_id            INT NOT NULL REFERENCES dim_date(date_id),
  country_id         INT NOT NULL REFERENCES dim_country(country_id),
  customer_key       INT NOT NULL REFERENCES dim_customer(customer_key),
  product_id         INT NOT NULL REFERENCES dim_product(product_id),

  return_quantity     INT           NOT NULL CHECK (return_quantity >= 0),
  return_unit_price   NUMERIC(10,2) NOT NULL CHECK (return_unit_price >= 0),
  return_total_amount NUMERIC(12,2) NOT NULL CHECK (return_total_amount >= 0),
  line_count          INT           NOT NULL DEFAULT 1
);

-- Indexes to speed up queries
CREATE INDEX IF NOT EXISTS fs_date_idx      ON fact_sales(date_id);
CREATE INDEX IF NOT EXISTS fs_cust_idx      ON fact_sales(customer_key);
CREATE INDEX IF NOT EXISTS fs_prod_idx      ON fact_sales(product_id);
CREATE INDEX IF NOT EXISTS fs_ctry_idx      ON fact_sales(country_id);
CREATE INDEX IF NOT EXISTS fr_date_idx      ON fact_returns(date_id);
CREATE INDEX IF NOT EXISTS fr_cust_idx      ON fact_returns(customer_key);
CREATE INDEX IF NOT EXISTS fr_prod_idx      ON fact_returns(product_id);
CREATE INDEX IF NOT EXISTS fr_ctry_idx      ON fact_returns(country_id);
CREATE INDEX IF NOT EXISTS fs_date_prod_idx ON fact_sales(date_id,  product_id);
CREATE INDEX IF NOT EXISTS fr_date_prod_idx ON fact_returns(date_id, product_id);

-- Seeding all the “unknown” rows
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM dim_country WHERE country_id = -1) THEN
    INSERT INTO dim_country (country_id, country_name) VALUES (-1, 'Unknown country');
  END IF;
END$$;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM dim_customer WHERE customer_key = -1) THEN
    INSERT INTO dim_customer (customer_key, customer_id) VALUES (-1, 0);
  END IF;
END$$;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM dim_product WHERE product_id = -1) THEN
    INSERT INTO dim_product (product_id, stock_code, description)
    VALUES (-1, 'UNKNOWN', 'Unknown product');
  END IF;
END$$;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM dim_date WHERE date_id = -1) THEN
    INSERT INTO dim_date (date_id, full_date, year, quarter, month, week, weekday)
    VALUES (-1, NULL, NULL, NULL, NULL, NULL, NULL);
  END IF;
END$$;

-- Inserting all the dates
DO $$
DECLARE
  v_start date := DATE '2009-12-01';
  v_end   date := DATE '2011-12-04';
BEGIN
  INSERT INTO dim_date (date_id, full_date, year, quarter, month, week, weekday)
  SELECT (EXTRACT(YEAR FROM d)::int * 10000
        + EXTRACT(MONTH FROM d)::int * 100
        + EXTRACT(DAY FROM d)::int) AS date_id,
         d,
         EXTRACT(YEAR    FROM d)::int,
         EXTRACT(QUARTER FROM d)::int,
         EXTRACT(MONTH   FROM d)::int,
         EXTRACT(WEEK    FROM d)::int,
         EXTRACT(ISODOW  FROM d)::int
  FROM generate_series(v_start, v_end, interval '1 day') AS s(d)
  ON CONFLICT (date_id) DO NOTHING;
END$$;

-- Fixing the sequences to a positive range
DO $$
DECLARE v_max int;
BEGIN
  BEGIN
    SELECT COALESCE(MAX(country_id), 0) INTO v_max FROM dim_country WHERE country_id > 0;
    PERFORM setval(pg_get_serial_sequence('dim_country','country_id'), GREATEST(v_max,1), true);
  EXCEPTION WHEN undefined_object THEN NULL; END;

  BEGIN
    SELECT COALESCE(MAX(customer_key), 0) INTO v_max FROM dim_customer WHERE customer_key > 0;
    PERFORM setval(pg_get_serial_sequence('dim_customer','customer_key'), GREATEST(v_max,1), true);
  EXCEPTION WHEN undefined_object THEN NULL; END;

  BEGIN
    SELECT COALESCE(MAX(product_id), 0) INTO v_max FROM dim_product WHERE product_id > 0;
    PERFORM setval(pg_get_serial_sequence('dim_product','product_id'), GREATEST(v_max,1), true);
  EXCEPTION WHEN undefined_object THEN NULL; END;
END$$;

