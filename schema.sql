-- All money is USD.
-- Dates are 'YYYY-MM-DD'
-- months are 'YYYY-MM'.
-- Run once per connection:  PRAGMA foreign_keys = ON;
-- MONEY columns are integer cents (x100). Quantities and weights are NOT scaled.
-- FLOATING NUMBERE => add two zereos as the floating numberes like 1.45 is 145, 20 is 2000
-- CURRENT_TIMESTAMP => UTC +0 Time zone 2026-11-25 13:34:58

-- ===== 0. App Options =====
CREATE TABLE IF NOT EXISTS app_options (
    id            INTEGER PRIMARY KEY AUTOINCREMENT CHECK (id = 1),
    trader_name   TEXT NOT NULL,
    starting_base INTEGER NOT NULL CHECK (starting_base > 0), -- FLOATING NUMBER
    phone_number  TEXT NOT NULL,
    created_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ===== 1. Truck =====
CREATE TABLE IF NOT EXISTS truck (
    id             INTEGER PRIMARY KEY AUTOINCREMENT CHECK (id = 1),
    name           TEXT NOT NULL,
    purchase_price INTEGER NOT NULL CHECK (purchase_price > 0), -- FLOATING NUMBER
    notes          TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS truck_profit (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    truck_id   INTEGER NOT NULL REFERENCES truck(id),
    month_year TEXT UNIQUE NOT NULL CHECK (date(month_year || '-01') IS month_year || '-01'), -- yyyy-mm
    amount     INTEGER NOT NULL, -- FLOATING NUMBER
    notes      TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ===== 2. Concrete mixer (gabalah) =====
CREATE TABLE IF NOT EXISTS mixer (
    id             INTEGER PRIMARY KEY AUTOINCREMENT CHECK (id = 1),
    name           TEXT NOT NULL,
    purchase_price INTEGER NOT NULL CHECK (purchase_price > 0), -- FLOATING NUMBER
    notes          TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS mixer_profit (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    mixer_id   INTEGER NOT NULL REFERENCES mixer(id),
    month_year TEXT UNIQUE NOT NULL CHECK (date(month_year || '-01') IS month_year || '-01'), -- yyyy-mm
    amount     INTEGER NOT NULL, -- FLOATING NUMBER
    notes      TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ===== 3. Block factory =====
CREATE TABLE IF NOT EXISTS block_factory (
    id             INTEGER PRIMARY KEY AUTOINCREMENT CHECK (id = 1),
    name           TEXT NOT NULL,
    purchase_price INTEGER NOT NULL CHECK (purchase_price > 0), -- FLOATING NUMBER
    notes          TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS block_factory_profit (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    factory_id INTEGER NOT NULL REFERENCES block_factory(id),
    month_year TEXT UNIQUE NOT NULL CHECK (date(month_year || '-01') IS month_year || '-01'), -- yyyy-mm
    amount     INTEGER NOT NULL, -- FLOATING NUMBER
    notes      TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ===== 4. Property trading =====
CREATE TABLE IF NOT EXISTS property (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    description TEXT NOT NULL, 
    address     TEXT NOT NULL,
    buy_price   INTEGER NOT NULL CHECK (buy_price > 0), -- FLOATING NUMBER
    sell_price  INTEGER CHECK (sell_price > 0), -- FLOATING NUMBER
    seller_name TEXT NOT NULL,          -- old owner
    buyer_name  TEXT,                   -- new owner (empty until sold)
    buy_date    TEXT NOT NULL CHECK (date(buy_date) IS buy_date),
    sell_date   TEXT CHECK (date(sell_date) IS sell_date),
    notes       TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS property_improvement (     -- repairs; front end adds them to buy_price
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    property_id   INTEGER NOT NULL REFERENCES property(id),
    description   TEXT NOT NULL,
    cost          INTEGER NOT NULL CHECK (cost > 0), -- FLOATING NUMBER
    improve_date  TEXT NOT NULL CHECK (date(improve_date) IS improve_date),
    notes         TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS property_sell_payments (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    property_id  INTEGER NOT NULL REFERENCES property(id),
    payment      INTEGER NOT NULL  CHECK (payment > 0), -- FLOATING NUMBER
    payment_date TEXT NOT NULL CHECK (date(payment_date) IS payment_date),
    notes        TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
); 

-- ===== 5. Customers (debts) =====
CREATE TABLE IF NOT EXISTS customer (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name  TEXT NOT NULL,
    notes TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS customer_record (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id  INTEGER NOT NULL REFERENCES customer(id),
    amount       INTEGER NOT NULL CHECK (amount > 0), -- FLOATING NUMBER
    type         TEXT NOT NULL CHECK (type IN ('for_us', 'for_them')), -- for_us = customer owes us, for_them = we owe customer; balance = for_us - for_them
    record_date  TEXT NOT NULL CHECK (date(record_date) IS record_date),
    notes        TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ===== 6. Crop =====
CREATE TABLE IF NOT EXISTS crop (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS crop_lot (                 -- one separate purchase
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    crop_id          INTEGER NOT NULL REFERENCES crop(id),
    storage_location_address TEXT,
    weight_kg        INTEGER NOT NULL CHECK (weight_kg > 0),
    price_per_kg     INTEGER NOT NULL CHECK (price_per_kg > 0), -- FLOATING NUMBER
    buy_date         TEXT NOT NULL CHECK (date(buy_date) IS buy_date),
    notes            TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS crop_lot_sell (                -- takes the whole lot or part of one lot
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    lot_id        INTEGER NOT NULL REFERENCES crop_lot(id),
    weight_kg     INTEGER NOT NULL CHECK (weight_kg > 0),
    price_per_kg  INTEGER NOT NULL CHECK (price_per_kg > 0), -- FLOATING NUMBER
    buyer_name    TEXT NOT NULL,
    sell_date     TEXT NOT NULL CHECK (date(sell_date) IS sell_date),
    notes         TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS crop_lot_costs (                -- extra costs for one lot
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    lot_id        INTEGER NOT NULL REFERENCES crop_lot(id),
    description   TEXT NOT NULL,
    cost_date     TEXT NOT NULL CHECK (date(cost_date) IS cost_date),
    cost  INTEGER NOT NULL CHECK (cost > 0), -- FLOATING NUMBER
    notes         TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ===== 7. Construction =====

CREATE TABLE IF NOT EXISTS project (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    notes         TEXT,
    project_plan_file_name  TEXT, -- Photo file name => "plan_<id>.<ext>"
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- النجار
CREATE TABLE IF NOT EXISTS carpenter_record (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id     INTEGER NOT NULL REFERENCES project(id),
    carpenter_name TEXT NOT NULL,
    payment        INTEGER NOT NULL CHECK (payment > 0),
    record_date    TEXT NOT NULL CHECK (date(record_date) IS record_date),                 -- YYYY-MM-DD
    notes          TEXT,
    created_at     TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- البحص
CREATE TABLE IF NOT EXISTS gravel_record (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id    INTEGER NOT NULL REFERENCES project(id),
    quantity_m    REAL NOT NULL CHECK (quantity_m > 0),
    price_per_m   INTEGER NOT NULL CHECK (price_per_m > 0), -- FLOATING NUMBER
    record_date   TEXT NOT NULL CHECK (date(record_date) IS record_date),                 -- YYYY-MM-DD
    supplier      TEXT NOT NULL,
    notes         TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- جمنتو
CREATE TABLE IF NOT EXISTS cement_record (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id     INTEGER NOT NULL REFERENCES project(id),
    quantity_bags  INTEGER NOT NULL CHECK (quantity_bags > 0),
    price_per_bag  INTEGER NOT NULL CHECK (price_per_bag > 0), -- FLOATING NUMBER
    record_date    TEXT NOT NULL CHECK (date(record_date) IS record_date),
    supplier       TEXT NOT NULL,
    notes          TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- حديد
CREATE TABLE IF NOT EXISTS steel_record (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id      INTEGER NOT NULL REFERENCES project(id),
    weight_kg       INTEGER NOT NULL CHECK (weight_kg > 0),
    price_per_kg    INTEGER NOT NULL CHECK (price_per_kg > 0), -- FLOATING NUMBER
    record_date     TEXT NOT NULL  CHECK (date(record_date) IS record_date),
    supplier        TEXT NOT NULL,
    invoice_number  TEXT,
    notes           TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- بلوك
CREATE TABLE IF NOT EXISTS block_record (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id       INTEGER NOT NULL REFERENCES project(id),
    quantity_pieces  INTEGER NOT NULL CHECK (quantity_pieces > 0),
    block_type       TEXT NOT NULL,
    price_per_piece  INTEGER NOT NULL CHECK (price_per_piece > 0), -- FLOATING NUMBER
    record_date      TEXT NOT NULL  CHECK (date(record_date) IS record_date),
    notes            TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- الرافعة
CREATE TABLE IF NOT EXISTS crane_record (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id   INTEGER NOT NULL REFERENCES project(id),
    roof_level   INTEGER UNIQUE NOT NULL CHECK (roof_level BETWEEN 1 AND 4),
    cost         INTEGER NOT NULL CHECK (cost > 0), -- FLOATING NUMBER
    record_date  TEXT NOT NULL CHECK (date(record_date) IS record_date),
    notes        TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- مصروفات عامة
CREATE TABLE IF NOT EXISTS general_expense (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id   INTEGER NOT NULL REFERENCES project(id),
    description  TEXT NOT NULL,
    cost         INTEGER NOT NULL CHECK (cost > 0), -- FLOATING NUMBER
    record_date  TEXT NOT NULL CHECK (date(record_date) IS record_date),
    notes        TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- نتيجة المشروع
CREATE TABLE IF NOT EXISTS project_result (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id   INTEGER NOT NULL REFERENCES project(id),
    description  TEXT NOT NULL,
    buyer_name   TEXT,
    sell_price   INTEGER CHECK (sell_price > 0), -- FLOATING NUMBER
    sell_date    TEXT CHECK (date(sell_date) IS sell_date),
    notes        TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
); 

-- دفعات شراء نتائج المشروع
CREATE TABLE IF NOT EXISTS project_result_payments (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    project_result_id   INTEGER NOT NULL REFERENCES project_result(id),
    payment      INTEGER NOT NULL CHECK (payment > 0), -- FLOATING NUMBER
    payment_date TEXT NOT NULL CHECK (date(payment_date) IS payment_date),
    notes        TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
); 