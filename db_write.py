from money import *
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

def get_conn():
  conn = sqlite3.connect(DB_PATH)
  conn.execute("PRAGMA foreign_keys = ON")
  conn.row_factory = sqlite3.Row
  return conn

# App
def app_config(app_options):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('INSERT INTO app_options (trader_name, starting_base, phone_number) VALUES (?,?,?)', (app_options['trader_name'], money_to_db(app_options['starting_base']), app_options['phone_number']))

# Truck
def post_truck_config(truck):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('INSERT INTO truck (name, purchase_price, notes) VALUES (?,?,?)', (truck['name'], money_to_db(truck['purchase_price']),  truck.get('notes', '')))

def post_truck_edit(truck):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('UPDATE truck SET purchase_price = ?', (money_to_db(truck['purchase_price']),))

def add_truck_profit(profit):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('INSERT INTO truck_profit (truck_id, month_year, amount, notes) VALUES (1,?,?,?)', (profit['month_year'], money_to_db(profit['amount']),  profit.get('notes', '')))

def edit_truck_profit(record):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('UPDATE truck_profit SET amount = ?, notes = ? WHERE id = ?', (money_to_db(record['amount']), record.get('notes', ''), record['id']))

def delete_truck_profit(id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM truck_profit WHERE id=?', (id,))
  
def delete_truck_profit_all():
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM truck_profit')

# Mixer
def post_mixer_config(mixer):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('INSERT INTO mixer (name, purchase_price, notes) VALUES (?,?,?)', (mixer['name'], money_to_db(mixer['purchase_price']),  mixer.get('notes', '')))

def post_mixer_edit(mixer):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('UPDATE mixer SET purchase_price = ?', (money_to_db(mixer['purchase_price']),))

def add_mixer_profit(profit):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('INSERT INTO mixer_profit (mixer_id, month_year, amount, notes) VALUES (1,?,?,?)', (profit['month_year'], money_to_db(profit['amount']),  profit.get('notes', '')))

def edit_mixer_profit(record):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('UPDATE mixer_profit SET amount = ?, notes = ? WHERE id = ?', (money_to_db(record['amount']), record.get('notes', ''), record['id']))

def delete_mixer_profit(id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM mixer_profit WHERE id=?', (id,))

def delete_mixer_profit_all():
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM mixer_profit')

# Block factory
def post_block_factory_config(block_factory):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('INSERT INTO block_factory (name, purchase_price, notes) VALUES (?,?,?)', (block_factory['name'], money_to_db(block_factory['purchase_price']),  block_factory.get('notes', '')))

def post_block_factory_edit(block_factory):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('UPDATE block_factory SET purchase_price = ?', (money_to_db(block_factory['purchase_price']),))

def add_block_factory_profit(profit):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('INSERT INTO block_factory_profit (factory_id, month_year, amount, notes) VALUES (1,?,?,?)', (profit['month_year'], money_to_db(profit['amount']),  profit.get('notes', '')))

def edit_block_factory_profit(record):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('UPDATE block_factory_profit SET amount = ?, notes = ? WHERE id = ?', (money_to_db(record['amount']), record.get('notes', ''), record['id']))

def delete_block_factory_profit(id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM block_factory_profit WHERE id=?', (id,))
  
def delete_block_factory_profit_all():
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM block_factory_profit')

# Property
def add_property(property):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      INSERT INTO property 
      (description, address, buy_price, seller_name, buy_date, notes)
      VALUES
      (?,?,?,?,?,?)
      ''',
      (
        property.get("description", None),
        property.get("address", None),
        money_to_db(property.get("buy_price", None)),
        property.get("seller_name", None),
        property.get("buy_date", None),
        property.get("notes", None)
      )
    )
  
def edit_property(property):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      UPDATE property SET 
        description = ?,
        address = ?,
        buy_price = ?,
        seller_name = ?,
        sell_price = ?,
        buyer_name = ?,
        buy_date = ?,
        sell_date = ?,
        notes = ?
        WHERE id = ?
      ''',
      (
        property["description"],
        property["address"],
        money_to_db(property.get("buy_price", None)) if property.get("buy_price", None) else property.get("buy_price", None),
        property["seller_name"],
        money_to_db(property.get("sell_price", None)) if property.get("sell_price", None) else property.get("sell_price", None),
        property.get("buyer_name", None),
        property["buy_date"],
        property.get("sell_date", None),
        property["notes"],
        property["id"]
        
      )
    )

def sell_property(record):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('UPDATE property SET buyer_name = ?, sell_price = ?, sell_date = ? WHERE id = ?', 
    (
      record['buyer_name'], 
      money_to_db(record.get("sell_price", None)) if record.get("sell_price", None) else record.get("sell_price", None), 
      record['sell_date'], 
      record['id'])
    )
  
def delete_property(id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM property WHERE id=?', (id,))
  # delete_property_improvements(id)
  
def add_property_improvements(property_improvements):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      INSERT INTO property_improvement (
        property_id,
        description,
        cost,
        improve_date,
        notes
      ) VALUES (?,?,?,?,?)
      ''',
      (
        property_improvements.get("property_id", None),
        property_improvements.get("description", None),
        money_to_db(property_improvements.get("cost", None)) if property_improvements.get("cost", None) else property_improvements.get("cost", None),
        property_improvements.get("improve_date", None),
        property_improvements.get("notes", None),
      )
    )
  
def delete_property_improvement(improvement_id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM property_improvement WHERE id=?', (improvement_id,))
  
def delete_property_improvements(property_id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM property_improvement WHERE property_id=?', (property_id,))
  
def edit_property_improvements(property_improvements):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      UPDATE property_improvement  SET
        property_id = ?,
        description = ?,
        cost = ?,
        improve_date = ?,
        notes = ?
        WHERE id = ?
      ''',
      (
        property_improvements.get("property_id", None),
        property_improvements.get("description", None),
        money_to_db(property_improvements.get("cost", None)) if property_improvements.get("cost", None) else property_improvements.get("cost", None),
        property_improvements.get("improve_date", None),
        property_improvements.get("notes", None),
        property_improvements.get("id", None),
      )
    )
  
def add_property_sell_payments(property_sell_payments):  
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      INSERT INTO property_sell_payments (
        property_id,
        payment,
        payment_date,
        notes
      ) VALUES (?,?,?,?)
      ''',
      (
        property_sell_payments.get("property_id", None),
        money_to_db(property_sell_payments.get("payment", None)) if property_sell_payments.get("payment", None) else property_sell_payments.get("payment", None),
        property_sell_payments.get("payment_date", None),
        property_sell_payments.get("notes", None),
      )
    )

def edit_property_sell_payments(property_sell_payments):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      UPDATE property_sell_payments SET
        payment = ?,
        payment_date = ?,
        notes = ?
      WHERE id = ?
      ''',
      (
        money_to_db(property_sell_payments.get("payment", None)) if property_sell_payments.get("payment", None) else property_sell_payments.get("payment", None),
        property_sell_payments.get("payment_date", None),
        property_sell_payments.get("notes", None),
        property_sell_payments.get("id", None),
      )
    )

def delete_property_sell_payments(id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM property_sell_payments WHERE id = ?', (id,))

# Customer
def add_customer(customer):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      INSERT INTO customer (
        name,
        notes
      ) VALUES (?,?)
      ''',
      (
        customer.get("name", None),
        customer.get("notes", None),
      )
    )

def edit_customer(customer):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      UPDATE customer  SET
        name = ?,
        notes = ?
        WHERE id = ?
      ''',
      (
        customer.get("name", None),
        customer.get("notes", None),
        customer["id"]
      )
    )
  
def delete_customer(customer_id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM customer WHERE id=?', (customer_id,))
  
def delete_customers():
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM customer')
    cur.execute('DELETE FROM customer_record')
  
def add_customer_record(record):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      INSERT INTO customer_record (
        customer_id,
        amount,
        type,
        record_date,
        notes
      ) VALUES (?,?,?,?,?)
      ''',
      (
        record.get("customer_id", None),
        money_to_db(record.get("amount", None)) if record.get("amount", None) else record.get("amount", None),
        record.get("type", None),
        record.get("record_date", None),
        record.get("notes", None)
      )
    )
  
def edit_customer_record(record):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      UPDATE customer_record  SET
        amount = ?,
        type = ?,
        record_date = ?,
        notes = ?
        WHERE id = ?
      ''',
      (
        money_to_db(record.get("amount", None)) if record.get("amount", None) else record.get("amount", None),
        record["type"],
        record["record_date"],
        record["notes"],
        record["id"]
      )
    )
  
def delete_customer_record(record_id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM customer_record WHERE id=?', (record_id,))
  
def delete_customer_records(customer_id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM customer_record WHERE customer_id=?', (customer_id,))

# Crop
def add_crop(crop):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      INSERT INTO crop (
        name
      ) VALUES (?)
      ''',
      (
        crop.get("name", None),
      )
    )

def edit_crop(crop):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      UPDATE crop SET
        name = ?
      WHERE id = ?
      ''',
      (
        crop.get("name", None),
        crop["id"]
      )
    )

# Crop lot
def add_crop_lot_record(record):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      INSERT INTO crop_lot (
        crop_id,
        storage_location_address,
        weight_kg,
        price_per_kg,
        buy_date,
        notes
      ) VALUES (?,?,?,?,?,?)
      ''',
      (
        record.get("crop_id", None),
        record.get("storage_location_address", None),
        record.get("weight_kg", None),
        money_to_db(record.get("price_per_kg", None)) if record.get("price_per_kg", None) else record.get("price_per_kg", None),
        record.get("buy_date", None),
        record.get("notes", None)
      )
    )

def edit_crop_lot_record(record):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      UPDATE crop_lot SET
        storage_location_address = ?,
        weight_kg = ?,
        price_per_kg = ?,
        buy_date = ?,
        notes = ?
      WHERE id = ?
      ''',
      (
        record.get("storage_location_address", None),
        record.get("weight_kg", None),
        money_to_db(record.get("price_per_kg", None)) if record.get("price_per_kg", None) else record.get("price_per_kg", None),
        record.get("buy_date", None),
        record.get("notes", None),
        record["id"]
      )
    )

def delete_crop_lot_record(record_id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM crop_lot WHERE id=?', (record_id,))

# Crop lot costs
def add_crop_lot_costs_record(record):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      INSERT INTO crop_lot_costs (
        lot_id,
        description,
        cost_date,
        cost,
        notes
      ) VALUES (?,?,?,?,?)
      ''',
      (
        record.get("lot_id", None),
        record.get("description", None),
        record.get("cost_date", None),
        money_to_db(record.get("cost", None)) if record.get("cost", None) else record.get("cost", None),
        record.get("notes", None),
      )
    )

def edit_crop_lot_costs_record(record):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      UPDATE crop_lot_costs SET
        description = ?,
        cost_date = ?,
        cost = ?,
        notes = ?
      WHERE id = ?
      ''',
      (
        record.get("description", None),
        record.get("cost_date", None),
        money_to_db(record.get("cost", None)) if record.get("cost", None) else record.get("cost", None),
        record.get("notes", None),
        record["id"]
      )
    )

def delete_crop_lot_costs_record(record_id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM crop_lot_costs WHERE id=?', (record_id,))

# Crop lot sell
def add_crop_lot_sell_record(record):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      INSERT INTO crop_lot_sell (
        lot_id,
        weight_kg,
        price_per_kg,
        buyer_name,
        sell_date,
        notes
      ) VALUES (?,?,?,?,?,?)
      ''',
      (
        record.get("lot_id", None),
        record.get("weight_kg", None),
        money_to_db(record.get("price_per_kg", None)) if record.get("price_per_kg", None) else record.get("price_per_kg", None),
        record.get("buyer_name", None),
        record.get("sell_date", None),
        record.get("notes", None)
      )
    )

def edit_crop_lot_sell_record(record):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      UPDATE crop_lot_sell SET
        weight_kg = ?,
        price_per_kg = ?,
        buyer_name = ?,
        sell_date = ?,
        notes = ?
      WHERE id = ?
      ''',
      (
        record.get("weight_kg", None),
        money_to_db(record.get("price_per_kg", None)) if record.get("price_per_kg", None) else record.get("price_per_kg", None),
        record.get("buyer_name", None),
        record.get("sell_date", None),
        record.get("notes", None),
        record["id"]
      )
    )

def delete_crop_lot_sell_record(record_id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM crop_lot_sell WHERE id=?', (record_id,))

# Projects
def add_project(record):
  with get_conn() as conn:
    conn.execute(
      'INSERT INTO project (name, notes) VALUES (?, ?)',
      (record['name'], record.get('notes', ''))
    )

def edit_project(record):
  with get_conn() as conn:
    conn.execute(
      'UPDATE project SET name = ?, notes = ? WHERE id = ?',
      (record['name'], record.get('notes', ''), record['id'])
    )

PROJECT_RECORD_CONFIG = {
  'carpenter': ('carpenter_record', ('project_id', 'carpenter_name', 'payment', 'record_date', 'notes'), {'payment'}),
  'gravel': ('gravel_record', ('project_id', 'quantity_m', 'price_per_m', 'record_date', 'supplier', 'notes'), {'price_per_m'}),
  'cement': ('cement_record', ('project_id', 'quantity_bags', 'price_per_bag', 'record_date', 'supplier', 'notes'), {'price_per_bag'}),
  'steel': ('steel_record', ('project_id', 'weight_kg', 'price_per_kg', 'record_date', 'supplier', 'invoice_number', 'notes'), {'price_per_kg'}),
  'block': ('block_record', ('project_id', 'quantity_pieces', 'block_type', 'price_per_piece', 'record_date', 'notes'), {'price_per_piece'}),
  'crane': ('crane_record', ('project_id', 'roof_level', 'cost', 'record_date', 'notes'), {'cost'}),
  'expense': ('general_expense', ('project_id', 'description', 'cost', 'record_date', 'notes'), {'cost'}),
  'result': ('project_result', ('project_id', 'description', 'buyer_name', 'sell_price', 'sell_date', 'notes'), {'sell_price'}),
}

def add_project_record(kind, record):
  table, fields, money_fields = PROJECT_RECORD_CONFIG[kind]
  values = []
  for field in fields:
    value = record.get(field)
    if field in money_fields and value not in (None, ''):
      value = money_to_db(value)
    values.append(value)
  placeholders = ', '.join('?' for _ in fields)
  columns = ', '.join(fields)
  with get_conn() as conn:
    conn.execute(
      f'INSERT INTO {table} ({columns}) VALUES ({placeholders})',
      values
    )

def delete_project_record(kind, record_id, project_id):
  table, _, _ = PROJECT_RECORD_CONFIG[kind]
  with get_conn() as conn:
    if kind == 'result':
      conn.execute(
        '''DELETE FROM project_result_payments
           WHERE project_result_id = (
             SELECT id FROM project_result WHERE id = ? AND project_id = ?
           )''',
        (record_id, project_id)
      )
    cur = conn.execute(
      f'DELETE FROM {table} WHERE id = ? AND project_id = ?',
      (record_id, project_id)
    )
    return cur.rowcount > 0

def add_project_result_payment(record):
  with get_conn() as conn:
    conn.execute(
      '''INSERT INTO project_result_payments (
           project_result_id, payment, payment_date, notes
         ) VALUES (?, ?, ?, ?)''',
      (
        record['project_result_id'],
        money_to_db(record['payment']),
        record['payment_date'],
        record.get('notes', ''),
      )
    )

def add_project_result_sale(record):
  with get_conn() as conn:
    cur = conn.execute(
      '''UPDATE project_result
         SET buyer_name = ?, sell_price = ?, sell_date = ?
         WHERE id = ? AND project_id = ? AND sell_price IS NULL''',
      (
        record['buyer_name'],
        money_to_db(record['sell_price']),
        record['sell_date'],
        record['id'],
        record['project_id'],
      )
    )
    return cur.rowcount > 0

def delete_project_result_payment(payment_id, project_result_id):
  with get_conn() as conn:
    cur = conn.execute(
      'DELETE FROM project_result_payments WHERE id = ? AND project_result_id = ?',
      (payment_id, project_result_id)
    )
    return cur.rowcount > 0

def delete_project(project_id):
  with get_conn() as conn:
    conn.execute(
      '''DELETE FROM project_result_payments
         WHERE project_result_id IN (
           SELECT id FROM project_result WHERE project_id = ?
         )''',
      (project_id,)
    )
    conn.execute('DELETE FROM project_result WHERE project_id = ?', (project_id,))
    for kind, (table, _, _) in PROJECT_RECORD_CONFIG.items():
      if kind != 'result':
        conn.execute(f'DELETE FROM {table} WHERE project_id = ?', (project_id,))
    cur = conn.execute('DELETE FROM project WHERE id = ?', (project_id,))
    return cur.rowcount > 0