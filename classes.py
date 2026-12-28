from db import *
from dicts import *

# ===== Properties ===== 
class PropertiesImprovements:
  def __init__(self):
    super().__init__()
    self.property_improvements_table = get_property_improvement()
    
  @property
  def total_properties_improvements_costs(self):
    costs = 0
    for row in self.property_improvements_table:
      costs += row['cost']
    return costs
  
  def get_costs_rows_by_property_id(self, property_id):
    rows = []
    for r in self.property_improvements_table:
      if r['property_id'] == property_id:
        rows.append(r)
    return rows
  
  def get_total_costs_by_property_id(self, property_id):
    costs = 0
    for r in self.property_improvements_table:
      if r['property_id'] == property_id:
        costs += r['cost']
    return costs


class PropertySellPayments:
  def __init__(self):
    super().__init__()
    self.property_sell_payments_table = get_property_sell_payments()
    
     
  @property
  def total_property_sell_payments(self):
    payment = 0
    for row in self.property_sell_payments_table:
      payment += row['payment']
    return payment
  
  def get_property_payment_by_id(self, id):
    for r in self.property_sell_payments_table:
      if r['id'] == id:
        return r
  
  def get_payments_rows_by_property_id(self, property_id):
    rows = []
    for r in self.property_sell_payments_table:
      if r['property_id'] == property_id:
        rows.append(r)
    return rows
  
  def get_total_payments_by_property_id(self, property_id):
    costs = 0
    for r in self.property_sell_payments_table:
      if r['property_id'] == property_id:
        costs += r['payment']
    return costs
  
  

class Properties(PropertiesImprovements, PropertySellPayments):
  def __init__(self):
    super().__init__()
    self.property_table = get_property()
  
  @property
  def property_table_with_all_data(self):
    ptwd = []
    for r in self.property_table:
      r['costs'] = self.get_total_costs_by_property_id(r['id'])
      r['payments'] = self.get_total_payments_by_property_id(r['id'])
      r['payments_remainding'] = r['sell_price'] - r['payments'] if r['sell_price'] else 0
      ptwd.append(r)
    return ptwd
  
  def get_property_by_id(self, id):
    for r in self.property_table:
      if r['id'] == id:
        return r
  
  def get_property_with_cost_and_payments_by_property_id(self, property_id):
    for r in self.property_table_with_all_data:
      if r['id'] == property_id:
        return r
  
  def get_total_property_base_by_id(self, id):
    base = 0
    for p in self.property_table:
      if p['id'] == id:
        base = p['buy_price'] + self.get_total_costs_by_property_id(id)
    return base
  
  def is_property_sold(self, id):
    for r in self.property_table:
      if r['id'] == id:
        return bool(r['sell_price'])
      
  @property
  def total_profit(self):
    profit = 0
    for p in self.property_table:
      pwc = self.get_property_with_cost_and_payments_by_property_id(p['id'])
      tb = pwc['buy_price'] + pwc['costs']
      if pwc['sell_price'] and pwc['payments'] > tb:
        profit += pwc['payments'] - tb
    return profit
  
  @property
  def total_frozen_money(self):
    frozen_money = 0
    for p in self.property_table:
      pwc = self.get_property_with_cost_and_payments_by_property_id(p['id'])
      tb = pwc['buy_price'] + pwc['costs']
      if p['sell_price'] and pwc['payments'] <= tb:
        frozen_money += tb - pwc['payments']
      elif p['sell_price'] and pwc['payments'] > tb:
        frozen_money += 0
      else:
        frozen_money += tb
    return frozen_money
  
  @property
  def total_sold_and_not_payed(self):
    total_sold_and_not_payed = 0
    for p in self.property_table_with_all_data:
      if p['sell_price'] and p['payments'] < p['sell_price']:
        total_sold_and_not_payed += p['sell_price']
    return total_sold_and_not_payed
  
  @property
  def total_remainding(self):
    total_remainding = 0
    for p in self.property_table_with_all_data:
      if p['sell_price'] and p['payments'] < p['sell_price']:
        total_remainding += p['payments_remainding']
    return total_remainding
  
  @property
  def total_payed(self):
    total_payed = 0
    for p in self.property_table_with_all_data:
      if p['sell_price'] and p['payments'] < p['sell_price']:
        total_payed += p['payments']
    return total_payed
  
  def property_info_html_dict(self, property_id):
    return {
      "property": self.get_property_with_cost_and_payments_by_property_id(property_id),
      "property_improvements": self.get_costs_rows_by_property_id(property_id),
      "property_sell_payments": self.get_payments_rows_by_property_id(property_id),
    }

  def get_property_payment_receipt_by_id(self, id):
    payment_row = self.get_property_payment_by_id(id)
    if not payment_row:
      return None                      # the route turns this into a 404
    property_row = self.get_property_by_id(payment_row['property_id'])
    if not property_row:
      return None
    return {'payment': payment_row, 'property': property_row}
  
  @property
  def property_html_dict(self):
    if len(self.property_table) <= 0:
      if len(self.property_table) == 0:
        content = 'خطأ: لاتوجد عقارات بعد.'
      else:
        content = 'خطأ: مشكلة في عدد العقارات.'
      return {
        'icon': 'ti-building',
        'status': 'error',
        'content': content,
        'name': 'عقارات',
        'url': '/property',
        'frozen_money': 0,
        'profit': 0,
        'selled': 0,
        'payed': 0,
        'payments_remainding': 0
      }
    else:
      return {
        'icon': 'ti-building',
        'status': 'success',
        'content': self.property_table_with_all_data,
        'name': 'عقارات',
        'url': '/property',
        'frozen_money': self.total_frozen_money,
        'profit': self.total_profit,
        'selled': self.total_sold_and_not_payed,
        'payed': self.total_payed,
        'payments_remainding': self.total_remainding
      }

# ===== Customers ===== 
class CustomerRecord:
  def __init__(self):
    super().__init__()
    self.customer_record_table = get_customer_record()
  
  def get_customer_records_by_id(self, customer_id):
    records = []
    for r in self.customer_record_table:
      if r['customer_id'] == customer_id:
        records.append(r)
    return records
  
  @property
  def is_customer_record(self, id):
    for r in self.customer_record_table():
      if r[id] == id:
        return True
    return False
  
  @property
  def get_total_balance(self):
    for_us = 0
    for_them = 0
    for r in self.customer_record_table:
      if r['type'] == 'for_us':
        for_us += r['amount']
      else:
        for_them += r['amount']
    
    return {
      "for_us": for_us,
      "for_them": for_them
    }
  
  def get_total_customer_balance_by_id(self, customer_id):
    for_us = 0
    for_them = 0
    for r in self.customer_record_table:
      if r['customer_id'] == customer_id:
        if r['type'] == 'for_us':
          for_us += r['amount']
        elif r['type'] == 'for_them':
          for_them += r['amount']
        else:
          raise KeyError
    return {
      "for_us": for_us,
      "for_them": for_them
    }
  
class Customers(CustomerRecord):
  def __init__(self):
    super().__init__()
    self.customer_table = get_customer()

  @property
  def get_customer_table_with_balance(self):
    customers = self.customer_table
    for c in customers:
      c['balance'] = self.get_total_customer_balance_by_id(c['id'])
    return customers
  
  def get_customer_by_id_with_balance(self, id):
    customers = self.customer_table
    for c in customers:
      if c['id'] == id:
        c['balance'] = self.get_total_customer_balance_by_id(c['id'])
        return c

  def customer_record_html_dict(self, customer_id):
    return {
      'customer': self.get_customer_by_id_with_balance(customer_id),
      'records': self.get_customer_records_by_id(customer_id),
    }
  @property
  def customer_html_dict(self):
    if len(self.customer_table) <= 0 :
      if len(self.customer_table) == 0:
        content = 'خطأ: لايوجد زبائن بعد.'
      else:
        content = 'خطأ: مشكلة في عدد الزبائن.'
      return {
        'icon': 'ti-users',
        'status': 'error',
        'content': content,
        'name': 'الزبائن',
        'url': '/customer',
        'for_us': 0,
        'for_them': 0,
      }
    else:
      balance = self.get_total_balance
      return {
        'icon': 'ti-users',
        'status': 'success',
        'content': self.get_customer_table_with_balance,
        'name': 'الزبائن',
        'url': '/customer',
        'for_us': balance['for_us'],
        'for_them': balance['for_them'],
      }

# ===== Crops =====    
class CropCosts:
  def __init__(self):
    super().__init__()
    self.crop_lot_costs_table = get_crop_lot_costs()
    
  def get_crop_costs_by_lot_id(self, lot_id):
    rows = []
    for r in self.crop_lot_costs_table:
      if r['lot_id'] == lot_id:
        rows.append(r)
    return rows
    
class CropSell:
  def __init__(self):
    super().__init__()
    self.crop_lot_sell_table = get_crop_lot_sell()

  def get_crop_sells_by_lot_id(self, lot_id):
    rows = []
    for r in self.crop_lot_sell_table:
      if r['lot_id'] == lot_id:
        rows.append(r)
    return rows
    
class CropLot(CropSell, CropCosts):
  def __init__(self):
    super().__init__()
    self.crop_lot_table = get_crop_lot()


  
  def get_crop_lots_with_all_data(self, crop_id=None):
    lots = []
    for l in self.crop_lot_table:
      if crop_id:
        if l['crop_id'] != crop_id:
          continue
      l_costs = self.get_crop_costs_by_lot_id(l['id'])
      l_sells = self.get_crop_sells_by_lot_id(l['id'])
      l['total_lot_costs'] = sum([c['cost'] for c in l_costs])
      l['total_lot_purchase'] = l['weight_kg'] * l['price_per_kg']
      l['total_lot_base'] = l['total_lot_purchase'] + l['total_lot_costs']
      l['lot_base_per_kg'] = l['total_lot_base'] / l['weight_kg']
      l['total_lot_sells'] = sum([s['weight_kg'] * s['price_per_kg'] for s in l_sells])
      sold_kg = sum(s['weight_kg'] for s in l_sells)
      l['total_lot_profit'] = max(0, l['total_lot_sells'] - l['total_lot_base'])
      l['lot_remainding_kg'] = l['weight_kg'] - sold_kg
      l['lot_frozen_money'] = max(0, l['total_lot_base'] - l['total_lot_sells'])
      lots.append(l)
    return lots
  def get_crop_lots_with_sells_and_costs(self, crop_id):
    lots = self.get_crop_lots_with_all_data(crop_id)
    for l in lots:
      l['sells'] = self.get_crop_sells_by_lot_id(l['id'])
      l['costs'] = self.get_crop_costs_by_lot_id(l['id'])
    return lots
  def get_crop_lots_with_all_data_by_crop_id(self, crop_id):
    return self.get_crop_lots_with_all_data(crop_id)


class Crop(CropLot):
  def __init__(self):
    super().__init__()
    self.crop_table = get_crop()

  def get_crop_by_id(self, id):
    for c in self.crop_table:
      if c['id'] == id:
        return c

  @property
  def crop_table_with_all_data(self):
    rows = []
    for c in self.crop_table:
      c_lots = self.get_crop_lots_with_all_data_by_crop_id(c['id'])
      c['total_crop_base'] = sum(l['total_lot_base'] for l in c_lots)
      c['total_crop_sells'] = sum(l['total_lot_sells'] for l in c_lots)
      c['total_crop_costs'] = sum(l['total_lot_costs'] for l in c_lots)
      c['total_crop_profit'] = sum(l['total_lot_profit'] for l in c_lots)
      c['total_crop_frozen_money'] = sum(l['lot_frozen_money'] for l in c_lots)
      # short names, the same ones the other sections use
      c['base'] = c['total_crop_base']
      c['profit'] = c['total_crop_profit']
      c['frozen_money'] = c['total_crop_frozen_money']
      rows.append(c)
    return rows

  @property
  def crop_html_dict(self):
    if len(self.crop_table) == 0:
      return {
        'icon': 'ti-plant-2',
        'status': 'error',
        'content': 'خطأ: لاتوجد محاصيل بعد.',
        'name': 'محاصيل',
        'url': '/crop',
        'frozen_money': 0,      # this key was missing, which crashed the page
        'profit': 0,
      }
    rows = self.crop_table_with_all_data     # calculated once
    return {
      'icon': 'ti-plant-2',
      'status': 'success',
      'content': rows,
      'name': 'محاصيل',
      'url': '/crop',
      'frozen_money': sum(c['frozen_money'] for c in rows),
      'profit': sum(c['profit'] for c in rows),
    }

  # data for /crop/<id>
  def crop_lots_html_dict(self, crop_id):
    return {
      'current_crop': self.get_crop_by_id(crop_id),
      'lots': self.get_crop_lots_with_sells_and_costs(crop_id),
    }
# ===== App ===== 
class App(Properties, Customers, Crop):
  def __init__(self):
    Properties.__init__(self)
    Customers.__init__(self)
    Crop.__init__(self)
    self.app_options = get_app_options()
      
  @property
  def app_html_dict(self):
    content = None
    total_frozen_money = 0
    total_profit = 0
    if self.app_options:
      content = {
        "company_name": 'شركة ' + self.app_options["trader_name"] + ' للتجارة',
        "phone_number": self.app_options["phone_number"],
        "starting_base": self.app_options["starting_base"],
        "sections": {
          "truck": get_truck_dict(),
          "mixer": get_mixer_dict(),
          "block_factory": get_block_factory_dict(),
          "property": self.property_html_dict,
          "customer": self.customer_html_dict,
          "crop": self.crop_html_dict,
          "projects": get_projects_dict()
        }
      }
      for s in list(content["sections"].values()):
        if not s['status'] == 'error':
          if s['url'] == '/customer':
            total_frozen_money += s['for_us'] - s['for_them']
          else:
            total_frozen_money += s['frozen_money']
            total_profit += s['profit']
        
    return {
      "content": content,
      "total_frozen_money": total_frozen_money,
      "total_profit": total_profit,
    }
    