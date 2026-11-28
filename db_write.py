from money import *
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("app.db")

def get_conn():
  conn = sqlite3.connect(DB_PATH)
  conn.execute("PRAGMA foreign_keys = ON")
  conn.row_factory = sqlite3.Row
  return conn

# App
def app_config(app_options):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('INSERT INTO app_options (trader_name, starting_base) VALUES (?,?)', (app_options['trader_name'], money_to_db(app_options['starting_base'])))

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
        property["buy_price"],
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
    cur.execute('UPDATE property SET buyer_name = ?, sell_price = ?, sell_date = ? WHERE id = ?', (record['buyer_name'], money_to_db(record['sell_price']), record['sell_date'], record['id']))
  
def delete_property(id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM property WHERE id=?', (id,))
  delete_property_improvements(id)
  
def add_property_improvements(property_improvements):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      INSERT INTO property_improvement (
        description,
        cost,
        improve_date,
        property_id,
        notes
      ) VALUES (?,?,?,?,?)
      ''',
      (
        property_improvements.get("description", None),
        property_improvements.get("cost", None),
        property_improvements.get("improve_date", None),
        property_improvements.get("property_id", None),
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
        description = ?,
        cost = ?,
        improve_date = ?,
        property_id = ?,
        notes = ?
        WHERE id = ?
      ''',
      (
        property_improvements["description"],
        property_improvements["cost"],
        property_improvements["improve_date"],
        property_improvements["property_id"],
        property_improvements["notes"],
        property_improvements["id"]
      )
    )
  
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
        customer.get("name"),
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
        customer["name"],
        customer["notes"],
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
        record_date,
        notes
      ) VALUES (?,?,?,?)
      ''',
      (
        record.get("customer_id"),
        record.get("amount"),
        record.get("record_date"),
        record.get("notes", None),
      )
    )
  
def edit_customer_record(record):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('''
      UPDATE customer_record  SET
        amount = ?,
        record_date = ?,
        notes = ?
        WHERE id = ?
      ''',
      (
        record["amount"],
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
