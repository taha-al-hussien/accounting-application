import sqlite3
from pathlib import Path

import sys

if getattr(sys, "frozen", False):          # running as the packaged program
  APP_DIR = Path(sys.executable).parent    # next to the program: app.db lives here
  BUNDLE_DIR = Path(sys._MEIPASS)          # bundled read-only files: schema.sql is here
else:
  APP_DIR = BUNDLE_DIR = Path(__file__).parent

DB_PATH = APP_DIR / "app.db"
SCHEMA_PATH = BUNDLE_DIR / "schema.sql"

MONEY_COLUMNS = {
  'purchase_price', 'starting_base', 'amount',
  'buy_price', 'sell_price', 'cost', 'payment',
  'price_per_kg', 'price_per_m', 'price_per_bag', 'price_per_piece',
}

def get_conn():
  conn = sqlite3.connect(DB_PATH)
  conn.execute("PRAGMA foreign_keys = ON")
  conn.row_factory = sqlite3.Row
  return conn

def new_db():
  conn = get_conn()
  schema = SCHEMA_PATH.read_text(encoding="utf-8")
  conn.executescript(schema)
  conn.commit()
  conn.close()
 
 
# app options
def get_app_options():
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM app_options WHERE id = 1').fetchone()
  conn.close()
  return dict(row) if row else row

 
# truck table
def get_truck():
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM truck WHERE id = 1').fetchone()
  conn.close()
  return dict(row) if row else row

def is_truck():
  conn = get_conn()
  cur = conn.cursor()
  sts = bool(cur.execute('SELECT * FROM truck WHERE id = 1').fetchone())
  conn.close()
  return sts


# truck_profit table
def get_truck_profit_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM truck_profit WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

def get_truck_profit():
  conn = get_conn()
  cur = conn.cursor()
  rows = cur.execute('SELECT * FROM truck_profit').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def is_truck_profit_record(d):
  sts = None
  if not isinstance(d, dict):
    raise ValueError("d must be a dict")
  k = list(d.keys())[0]
  conn = get_conn()
  cur = conn.cursor()
  if k == "id":
    sts = bool(cur.execute('SELECT * FROM truck_profit WHERE id=?', (d[k],)).fetchone())
  elif k == "month_year":
    sts = bool(cur.execute('SELECT * FROM truck_profit WHERE month_year=?', (d[k],)).fetchone())
  else:
    raise KeyError('Just "id", "month_year" allowed')
  conn.close()
  return sts


# mixer table
def get_mixer():
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM mixer WHERE id = 1').fetchone()
  conn.close()
  return dict(row) if row else row

def is_mixer():
  conn = get_conn()
  cur = conn.cursor()
  sts = bool(cur.execute('SELECT * FROM mixer WHERE id = 1').fetchone())
  conn.close()
  return sts

# mixer_profit table
def get_mixer_profit_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM mixer_profit WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

def get_mixer_profit():
  conn = get_conn()
  cur = conn.cursor()
  rows = cur.execute('SELECT * FROM mixer_profit').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def is_mixer_profit_record(d):
  sts = None
  if not isinstance(d, dict):
    raise ValueError("d must be a dict")
  k = list(d.keys())[0]
  conn = get_conn()
  cur = conn.cursor()
  if k == "id":
    sts = bool(cur.execute('SELECT * FROM mixer_profit WHERE id=?', (d[k],)).fetchone())
  elif k == "month_year":
    sts = bool(cur.execute('SELECT * FROM mixer_profit WHERE month_year=?', (d[k],)).fetchone())
  else:
    raise KeyError('Just "id", "month_year" allowed')
  conn.close()
  return sts

# block_factory table
def get_block_factory():
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM block_factory WHERE id = 1').fetchone()
  conn.close()
  return dict(row) if row else row

def is_block_factory():
  conn = get_conn()
  cur = conn.cursor()
  sts = bool(cur.execute('SELECT * FROM block_factory WHERE id = 1').fetchone())
  conn.close()
  return sts

# block_factory_profit table
def get_block_factory_profit_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM block_factory_profit WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

def get_block_factory_profit():
  conn = get_conn()
  cur = conn.cursor()
  rows = cur.execute('SELECT * FROM block_factory_profit').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def is_block_factory_profit_record(d):
  sts = None
  if not isinstance(d, dict):
    raise ValueError("d must be a dict")
  k = list(d.keys())[0]
  conn = get_conn()
  cur = conn.cursor()
  if k == "id":
    sts = bool(cur.execute('SELECT * FROM block_factory_profit WHERE id=?', (d[k],)).fetchone())
  elif k == "month_year":
    sts = bool(cur.execute('SELECT * FROM block_factory_profit WHERE month_year=?', (d[k],)).fetchone())
  else:
    raise KeyError('Just "id", "month_year" allowed')
  conn.close()
  return sts

# property table
def get_property(id=None):
  conn = get_conn()
  cur = conn.cursor()
  if id:
    row = cur.execute('SELECT * FROM property WHERE id=?', (id,)).fetchone()
    conn.close()
    return dict(row) if row else row
  rows = cur.execute('SELECT * FROM property').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def is_property(id):
  conn = get_conn()
  cur = conn.cursor()
  sts = bool(cur.execute('SELECT * FROM property WHERE id=?', (id,)).fetchone())
  conn.close()
  return sts

# property_improvement table
def get_property_improvement_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM property_improvement WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row
def get_property_improvement(id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if id:
    rows = cur.execute('SELECT * FROM property_improvement WHERE property_id=?', (id,)).fetchall()
  else:
    rows = cur.execute('SELECT * FROM property_improvement').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def is_property_has_improvement(property_id):
  conn = get_conn()
  cur = conn.cursor()
  sts = bool(cur.execute('SELECT * FROM property_improvement  WHERE property_id=?', (property_id,)).fetchone())
  conn.close()
  return sts

def is_improvement(improvement_id):
  conn = get_conn()
  cur = conn.cursor()
  sts = bool(cur.execute('SELECT * FROM property_improvement  WHERE id=?', (improvement_id,)).fetchone())
  conn.close()
  return sts

# property_sell_payments table
def get_property_sell_payment_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM property_sell_payments WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

def get_property_sell_payments(property_id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if property_id:
    rows = cur.execute('SELECT * FROM property_sell_payments WHERE property_id=?', (property_id)).fetchall()
  else:
    rows = cur.execute('SELECT * FROM property_sell_payments').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def is_property_has_sell_payments(property_id):
  conn = get_conn()
  cur = conn.cursor()
  sts = bool(cur.execute('SELECT * FROM property_sell_payments  WHERE property_id=?', (property_id,)).fetchone())
  conn.close()
  return sts

def is_property_sell_payments(property_sell_payments_id):
  conn = get_conn()
  cur = conn.cursor()
  sts = bool(cur.execute('SELECT * FROM property_sell_payments  WHERE id=?', (property_sell_payments_id,)).fetchone())
  conn.close()
  return sts

# customer table
def get_customer(id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if id:
    row = cur.execute('SELECT * FROM customer WHERE id = ?', (id,)).fetchone()
    conn.close()
    return dict(row) if row else row
  else:
    rows = cur.execute('SELECT * FROM customer').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def is_customer(customer_id):
  conn = get_conn()
  cur = conn.cursor()
  sts = bool(cur.execute('SELECT * FROM customer  WHERE id=?', (customer_id,)).fetchone())
  conn.close()
  return sts

# customer_record table
def get_customer_record_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM customer_record WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

def get_customer_record(customer_id=None):
  conn = get_conn()
  cur = conn.cursor()
  if customer_id:
    rows = cur.execute('SELECT * FROM customer_record WHERE customer_id = ?', (customer_id,)).fetchall()
  else:    
    rows = cur.execute('SELECT * FROM customer_record').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def is_customer_record(customer_record_id):
  conn = get_conn()
  cur = conn.cursor()
  sts = bool(cur.execute('SELECT * FROM customer_record  WHERE id=?', (customer_record_id,)).fetchone())
  conn.close()
  return sts

# crop table
def get_crop(id=None):
  conn = get_conn()
  cur = conn.cursor()
  if id:
    row = cur.execute('SELECT * FROM crop WHERE id = ?', (id,)).fetchone()
    conn.close()
    return dict(row) if row else row    
  rows = cur.execute('SELECT * FROM crop').fetchall()
  conn.close()
  return [dict(r) for r in rows]

# crop_lot table
def get_crop_lot(id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if id:
    rows = cur.execute('SELECT * FROM crop_lot WHERE crop_id = ?', (id,)).fetchall()
  else:
    rows = cur.execute('SELECT * FROM crop_lot').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def get_crop_lot_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM crop_lot WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

# crop_lot_sell table
def get_crop_lot_sell_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM crop_lot_sell WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row
def get_crop_lot_sell(lot_id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if lot_id:
    rows = cur.execute('SELECT * FROM crop_lot_sell WHERE lot_id = ?', (lot_id,)).fetchall()
  else:
    rows = cur.execute('SELECT * FROM crop_lot_sell').fetchall()
  conn.close()
  return [dict(r) for r in rows]

# crop_lot_costs table
def get_crop_lot_costs_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM crop_lot_costs WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row
def get_crop_lot_costs(lot_id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if lot_id:
    rows = cur.execute('SELECT * FROM crop_lot_costs WHERE lot_id = ?', (lot_id,)).fetchall()
  else:
    rows = cur.execute('SELECT * FROM crop_lot_costs').fetchall()
  conn.close()
  return [dict(r) for r in rows]

# project table
def get_project(id=None):
  conn = get_conn()
  cur = conn.cursor()
  if id:
    row = cur.execute('SELECT * FROM project WHERE id = ?', (id,)).fetchone() 
    conn.close()
    return dict(row) if row else row
  rows = cur.execute('SELECT * FROM project').fetchall()
  conn.close()
  return [dict(r) for r in rows]

# carpenter_record table
def get_carpenter_record(project_id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if project_id:
    rows = cur.execute('SELECT * FROM carpenter_record WHERE project_id = ?', (project_id,)).fetchall()
  else:
    rows = cur.execute('SELECT * FROM carpenter_record').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def get_carpenter_record_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM carpenter_record WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

def is_carpenter_record(id):
  return bool(get_carpenter_record_by_id(id))

# gravel_record table
def get_gravel_record(project_id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if project_id:
    rows = cur.execute('SELECT * FROM gravel_record WHERE project_id = ?', (project_id,)).fetchall()
  else:
    rows = cur.execute('SELECT * FROM gravel_record').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def get_gravel_record_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM gravel_record WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

def is_gravel_record(id):
  return bool(get_gravel_record_by_id(id))

# cement_record table
def get_cement_record(project_id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if project_id:
    rows = cur.execute('SELECT * FROM cement_record WHERE project_id = ?', (project_id,)).fetchall()
  else:
    rows = cur.execute('SELECT * FROM cement_record').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def get_cement_record_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM cement_record WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

def is_cement_record(id):
  return bool(get_cement_record_by_id(id))

# steel_record table
def get_steel_record(project_id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if project_id:
    rows = cur.execute('SELECT * FROM steel_record WHERE project_id = ?', (project_id,)).fetchall()
  else:
    rows = cur.execute('SELECT * FROM steel_record').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def get_steel_record_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM steel_record WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

def is_steel_record(id):
  return bool(get_steel_record_by_id(id))

# block_record table
def get_block_record(project_id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if project_id:
    rows = cur.execute('SELECT * FROM block_record WHERE project_id = ?', (project_id,)).fetchall()
  else:
    rows = cur.execute('SELECT * FROM block_record').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def get_block_record_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM block_record WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

def is_block_record(id):
  return bool(get_block_record_by_id(id))

# crane_record table
def get_crane_record(project_id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if project_id:
    rows = cur.execute('SELECT * FROM crane_record WHERE project_id = ?', (project_id,)).fetchall()
  else:
    rows = cur.execute('SELECT * FROM crane_record').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def get_crane_record_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM crane_record WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

def is_crane_record(id):
  return bool(get_crane_record_by_id(id))

def is_crane_level_exsists(roof_level):
  conn = get_conn()
  cur = conn.cursor()
  sts = bool(cur.execute('SELECT * FROM crane_record WHERE roof_level = ?', (roof_level, )).fetchone())
  conn.close()
  return sts

# general_expense table
def get_general_expense(project_id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if project_id:
    rows = cur.execute('SELECT * FROM general_expense WHERE project_id = ?', (project_id,)).fetchall()
  else:
    rows = cur.execute('SELECT * FROM general_expense').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def get_general_expense_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM general_expense WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

def is_general_expense(id):
  return bool(get_general_expense_by_id(id))

# project_result table
def get_project_result(project_id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if project_id:
    rows = cur.execute('SELECT * FROM project_result WHERE project_id = ?', (project_id,)).fetchall()
  else:
    rows = cur.execute('SELECT * FROM project_result').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def get_project_result_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM project_result WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

def is_project_result(id):
  return bool(get_project_result_by_id(id))

# project_result_payments table
def get_project_result_payments(project_result_id=None):
  conn = get_conn()
  cur = conn.cursor()
  rows = []
  if project_result_id:
    rows = cur.execute('SELECT * FROM project_result_payments WHERE project_result_id = ?', (project_result_id,)).fetchall()
  else:
    rows = cur.execute('SELECT * FROM project_result_payments').fetchall()
  conn.close()
  return [dict(r) for r in rows]

def get_project_result_payments_by_id(id):
  conn = get_conn()
  cur = conn.cursor()
  row = cur.execute('SELECT * FROM project_result_payments WHERE id = ?', (id,)).fetchone()
  conn.close()
  return dict(row) if row else row

def is_project_result_payments(id):
  return bool(get_project_result_payments_by_id(id))