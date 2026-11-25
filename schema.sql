-- Trading app schema (SQLite). All money is USD. Dates are 'YYYY-MM-DD', months are 'YYYY-MM'.
-- The database only stores records. Totals, balances, profit and loss are calculated in the front end.
-- Run once per connection:  PRAGMA foreign_keys = ON;

-- ===== 1. Truck =====
CREATE TABLE truck (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  name           TEXT NOT NULL,
  purchase_price REAL NOT NULL,
  notes          TEXT
);
CREATE TABLE truck_profit (
  id        INTEGER PRIMARY KEY AUTOINCREMENT,
  truck_id  INTEGER NOT NULL REFERENCES truck(id),
  month_year     TEXT NOT NULL,
  amount    REAL NOT NULL,
  notes     TEXT
);

-- ===== 2. Concrete mixer (gabalah) =====
CREATE TABLE mixer (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  name           TEXT NOT NULL,
  purchase_price REAL NOT NULL,
  notes          TEXT
);
CREATE TABLE mixer_profit (
  id        INTEGER PRIMARY KEY AUTOINCREMENT,
  mixer_id  INTEGER NOT NULL REFERENCES mixer(id),
  month_year     TEXT NOT NULL,
  amount    REAL NOT NULL,
  notes     TEXT
);

-- ===== 3. Block factory =====
CREATE TABLE block_factory (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  name           TEXT NOT NULL,
  purchase_price REAL NOT NULL,
  notes          TEXT
);
CREATE TABLE block_factory_profit (
  id                INTEGER PRIMARY KEY AUTOINCREMENT,
  block_factory_id  INTEGER NOT NULL REFERENCES block_factory(id),
  month_year        TEXT NOT NULL,
  amount            REAL NOT NULL,
  notes             TEXT
);

-- ===== 4. Property trading =====
CREATE TABLE property (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  description TEXT NOT NULL, 
  address     TEXT NOT NULL,
  buy_price   REAL NOT NULL,
  sell_price  REAL,
  seller_name TEXT NOT NULL,          -- old owner
  buyer_name  TEXT,                   -- new owner (empty until sold)
  buy_date    TEXT,
  sell_date   TEXT,
  notes       TEXT
);
CREATE TABLE property_improvement (     -- repairs; front end adds them to buy_price
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  property_id   INTEGER NOT NULL REFERENCES property(id),
  description   TEXT NOT NULL,
  cost          REAL NOT NULL,
  improve_date  TEXT,
  notes         TEXT
);

-- ===== 5. Customers (debts) =====
CREATE TABLE customer (
  id    INTEGER PRIMARY KEY AUTOINCREMENT,
  name  TEXT NOT NULL,
  notes TEXT
);
CREATE TABLE customer_record (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  customer_id  INTEGER NOT NULL REFERENCES customer(id),
  amount       REAL NOT NULL,
  record_date  TEXT NOT NULL,
  notes        TEXT
);

-- ===== 6. Crops =====
CREATE TABLE crop (
  id   INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE
);
CREATE TABLE crop_lot (                 -- one separate purchase
  id               INTEGER PRIMARY KEY AUTOINCREMENT,
  crop_id          INTEGER NOT NULL REFERENCES crop(id),
  storage_location_address TEXT,
  weight_kg        REAL NOT NULL,
  price_per_kg     REAL NOT NULL,
  buy_date         TEXT,
  notes            TEXT
);
CREATE TABLE crop_sale (                -- takes the whole lot or part of one lot
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  lot_id        INTEGER NOT NULL REFERENCES crop_lot(id),

  weight_kg     REAL NOT NULL,
  price_per_kg  REAL NOT NULL,
  buyer_name    TEXT,
  sale_date     TEXT,
  notes         TEXT
);
CREATE TABLE crop_lot_cost (                -- extra costs for one lot
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  lot_id        INTEGER NOT NULL REFERENCES crop_lot(id),
  description     TEXT,
  cost_date     TEXT,
  cost  REAL NOT NULL,
  notes         TEXT
);




-- ===== 7. Construction =====
PRAGMA foreign_keys = ON;

CREATE TABLE project (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  name          TEXT NOT NULL,
  notes         TEXT,
  project_plan  BLOB
);

CREATE TABLE gravel_record (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id    INTEGER NOT NULL REFERENCES project(id) ON DELETE CASCADE,
  quantity_m    REAL NOT NULL,
  price_per_m   REAL NOT NULL,
  record_date   TEXT NOT NULL,                 -- YYYY-MM-DD
  supplier      TEXT,
  notes         TEXT
);

CREATE TABLE cement_record (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id     INTEGER NOT NULL REFERENCES project(id) ON DELETE CASCADE,
  quantity_bags  REAL NOT NULL,
  price_per_bag  REAL NOT NULL,
  record_date    TEXT NOT NULL,
  supplier       TEXT,
  notes          TEXT
);

CREATE TABLE steel_record (
  id              INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id      INTEGER NOT NULL REFERENCES project(id) ON DELETE CASCADE,
  weight_kg       REAL NOT NULL,
  price_per_kg    REAL NOT NULL,
  record_date     TEXT NOT NULL,
  supplier        TEXT,
  invoice_number  TEXT,
  notes           TEXT
);

CREATE TABLE block_record (
  id               INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id       INTEGER NOT NULL REFERENCES project(id) ON DELETE CASCADE,
  quantity_pieces  INTEGER NOT NULL,
  block_type       TEXT NOT NULL,
  price_per_piece  REAL NOT NULL,
  record_date      TEXT NOT NULL,
  notes            TEXT
);


CREATE TABLE crane_record (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id   INTEGER NOT NULL REFERENCES project(id) ON DELETE CASCADE,
  roof_level   INTEGER NOT NULL CHECK (roof_level BETWEEN 1 AND 4),
  cost         REAL NOT NULL,
  record_date  TEXT NOT NULL,
  notes        TEXT
);

CREATE TABLE general_expense (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id   INTEGER NOT NULL REFERENCES project(id) ON DELETE CASCADE,
  description  TEXT NOT NULL,
  cost         REAL NOT NULL,
  record_date  TEXT NOT NULL,
  notes        TEXT
);

CREATE TABLE project_result (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id   INTEGER NOT NULL REFERENCES project(id) ON DELETE CASCADE,
  description  TEXT,
  sell_price   REAL,
  sell_date    TEXT,
  notes        TEXT
);