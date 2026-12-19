from db import *

def get_truck_dict():
  truck = get_truck()
  if not truck:
    return {
      'icon': 'ti-truck-delivery',
      'status': 'error',
      'content': 'خطأ: لم تُشترى القاطرة بعد.',
      'name': 'القاطرة',
      'url': '/truck',
      'frozen_money': 0,
      'profit': 0,
    }
  else:
    rows = get_truck_profit()
    return {
      'icon': 'ti-truck-delivery',
      'status': 'success',
      'content': rows,
      'name': 'القاطرة',
      'url': '/truck',
      'frozen_money': truck['purchase_price'],
      'profit': sum(row['amount'] for row in rows),
    }

def get_mixer_dict():
  mixer = get_mixer()
  if not mixer:
    return {
      'icon': 'ti-blender',
      'status': 'error',
      'content': 'خطأ: لم تُشترى الجبّالة بعد.',
      'name': 'الجبّالة',
      'url': 'mixer',
      'frozen_money': 0,
      'profit': 0,
    }
  else:
    rows = get_mixer_profit()
    return {
      'icon': 'ti-blender',
      'status': 'success',
      'content': rows,
      'name': 'الجبّالة',
      'url': '/mixer',
      'frozen_money': mixer['purchase_price'],
      'profit': sum(row['amount'] for row in rows),
    }

def get_block_factory_dict():
  block_factory = get_block_factory()
  if not block_factory:
    return {
      'icon': 'ti-building-factory',
      'status': 'error',
      'content': 'خطأ: لم يُشترى معمل البلوك بعد.',
      'name': 'معمل البلوك',
      'url': 'block_factory',
      'frozen_money': 0,
      'profit': 0,
    }
  else:
    rows = get_block_factory_profit()
    return {
      'icon': 'ti-building-factory',
      'status': 'success',
      'content': rows,
      'name': 'معمل البلوك',
      'url': '/block_factory',
      'frozen_money': block_factory['purchase_price'],
      'profit': sum(row['amount'] for row in rows),
    }
    
def get_property_dict():
  property_rows = get_property()
  if len(property_rows) <= 0:
    if len(property_rows) == 0:
      content = 'خطأ: لاتوجد عقارات بعد.'
    else:
      content = 'خطأ: مشكلة في عدد العقارات.'
    return {
      'status': 'error',
      'content': content,
      'name': 'عقارات',
      'url': 'property',
      'base': 0,
      'profit': 0,
    }
  else:
    rows = list(get_property())
    for i in range(len(rows)):
      row = dict(rows[i])
      row['cost'] = get_property_item_dict(row['id'])['costs']
      rows[i] = row
    return {
      'status': 'success',
      'content': rows,
      'name': 'عقارات',
      'url': '/property',
      'base': sum(row['buy_price'] for row in rows) + sum(r['cost'] for r in get_property_improvement()),
      'profit': sum((((((row["sell_price"] or 0) - (row['cost'] or 0) or row['buy_price']) - row['buy_price']) or 0)) or 0 for row in rows),
    }

def get_property_item_dict(id):
  rows = get_property_improvement(id)
  return {
    'content': rows,
    'costs': sum(row['cost'] or 0 for row in rows),
  }

def get_property_item_improvement_dict(id):
  rows = get_property_improvement(id)
  return {
    'content': rows,
    'costs': sum(row['cost'] or 0 for row in rows),
  }

def get_customer_dict():
  customer_record_rows = get_customer_record()
  if len(customer_record_rows) <= 0:
    if len(customer_record_rows) == 0:
      content = 'خطأ: لاتوجد حسابات زبائن بعد.'
    else:
      content = 'خطأ: مشكلة في عدد حسابات الزبائن.'
    return {
      'status': 'error',
      'content': content,
      'name': 'حسابات الزبائن',
      'url': 'customer',
      'base': 0,
      'profit': 0,
    }
  else:
    customer_for_us = 0
    customer_for_them = 0
    for record in customer_record_rows:
      value = record['amount']
      if value < 0:
        customer_for_us += value
      else:
        customer_for_them += value
    return {
      'status': 'success',
      'name': 'حسابات الزبائن',
      'url': '/customer',
      'base': customer_for_us,
      'profit': customer_for_them,
    }
    
def get_crop_dict():
  customer_record_rows = get_crop()
  if len(customer_record_rows) <= 0:
    if len(customer_record_rows) == 0:
      content = 'خطأ: لاتوجد محاصيل بعد.'
    else:
      content = 'خطأ: مشكلة في عدد المحاصيل.'
    return {
      'status': 'error',
      'content': content,
      'name': 'محاصيل',
      'url': '/crop',
      'base': 0,
      'profit': 0,
    }
  else:
    customer_for_us = 0
    customer_for_them = 0
    for record in customer_record_rows:
      value = record['amount']
      if value < 0:
        customer_for_us += value
      else:
        customer_for_them += value
    return {
      'status': 'success',
      'name': 'محاصيل',
      'url': '/crop',
      'base': customer_for_us,
      'profit': customer_for_them,
    }

PROJECT_COST_SECTIONS = [
  {
    'kind': 'carpenter',
    'title': 'أجور النجار',
    'fields': [
      {'name': 'carpenter_name', 'label': 'اسم النجار', 'type': 'text', 'required': True},
      {'name': 'payment', 'label': 'الأجر', 'type': 'number', 'step': '0.01', 'min': '0.01', 'required': True},
      {'name': 'record_date', 'label': 'التاريخ', 'type': 'date', 'required': True},
      {'name': 'notes', 'label': 'ملاحظات', 'type': 'text'},
    ],
  },
  {
    'kind': 'gravel',
    'title': 'الحصى',
    'fields': [
      {'name': 'quantity_m', 'label': 'الكمية (م³)', 'type': 'number', 'step': '0.01', 'min': '0.01', 'required': True},
      {'name': 'price_per_m', 'label': 'السعر لكل م³', 'type': 'number', 'step': '0.01', 'min': '0.01', 'required': True},
      {'name': 'supplier', 'label': 'المورد', 'type': 'text', 'required': True},
      {'name': 'record_date', 'label': 'التاريخ', 'type': 'date', 'required': True},
      {'name': 'notes', 'label': 'ملاحظات', 'type': 'text'},
    ],
  },
  {
    'kind': 'cement',
    'title': 'الإسمنت',
    'fields': [
      {'name': 'quantity_bags', 'label': 'عدد الأكياس', 'type': 'number', 'step': '1', 'min': '1', 'required': True},
      {'name': 'price_per_bag', 'label': 'السعر للكيس', 'type': 'number', 'step': '0.01', 'min': '0.01', 'required': True},
      {'name': 'supplier', 'label': 'المورد', 'type': 'text', 'required': True},
      {'name': 'record_date', 'label': 'التاريخ', 'type': 'date', 'required': True},
      {'name': 'notes', 'label': 'ملاحظات', 'type': 'text'},
    ],
  },
  {
    'kind': 'steel',
    'title': 'الحديد',
    'fields': [
      {'name': 'weight_kg', 'label': 'الوزن (كغ)', 'type': 'number', 'step': '1', 'min': '1', 'required': True},
      {'name': 'price_per_kg', 'label': 'السعر لكل كغ', 'type': 'number', 'step': '0.01', 'min': '0.01', 'required': True},
      {'name': 'supplier', 'label': 'المورد', 'type': 'text', 'required': True},
      {'name': 'invoice_number', 'label': 'رقم الفاتورة', 'type': 'text'},
      {'name': 'record_date', 'label': 'التاريخ', 'type': 'date', 'required': True},
      {'name': 'notes', 'label': 'ملاحظات', 'type': 'text'},
    ],
  },
  {
    'kind': 'block',
    'title': 'البلوك',
    'fields': [
      {'name': 'quantity_pieces', 'label': 'عدد القطع', 'type': 'number', 'step': '1', 'min': '1', 'required': True},
      {'name': 'block_type', 'label': 'نوع البلوك', 'type': 'text', 'required': True},
      {'name': 'price_per_piece', 'label': 'السعر للقطعة', 'type': 'number', 'step': '0.01', 'min': '0.01', 'required': True},
      {'name': 'record_date', 'label': 'التاريخ', 'type': 'date', 'required': True},
      {'name': 'notes', 'label': 'ملاحظات', 'type': 'text'},
    ],
  },
  {
    'kind': 'crane',
    'title': 'الرافعة',
    'fields': [
      {'name': 'roof_level', 'label': 'الطابق', 'type': 'number', 'step': '1', 'min': '1', 'max': '4', 'required': True},
      {'name': 'cost', 'label': 'التكلفة', 'type': 'number', 'step': '0.01', 'min': '0.01', 'required': True},
      {'name': 'record_date', 'label': 'التاريخ', 'type': 'date', 'required': True},
      {'name': 'notes', 'label': 'ملاحظات', 'type': 'text'},
    ],
  },
  {
    'kind': 'expense',
    'title': 'مصاريف عامة',
    'fields': [
      {'name': 'description', 'label': 'وصف المصروف', 'type': 'text', 'required': True},
      {'name': 'cost', 'label': 'القيمة', 'type': 'number', 'step': '0.01', 'min': '0.01', 'required': True},
      {'name': 'record_date', 'label': 'التاريخ', 'type': 'date', 'required': True},
      {'name': 'notes', 'label': 'ملاحظات', 'type': 'text'},
    ],
  },
]

PROJECT_COST_GETTERS = {
  'carpenter': get_carpenter_record,
  'gravel': get_gravel_record,
  'cement': get_cement_record,
  'steel': get_steel_record,
  'block': get_block_record,
  'crane': get_crane_record,
  'expense': get_general_expense,
}

def get_project_info_dict(project_id):
  project = get_project(project_id)
  if not project:
    return None

  cost_sections = []
  for section in PROJECT_COST_SECTIONS:
    records = PROJECT_COST_GETTERS[section['kind']](project_id)
    total = 0
    for record in records:
      if section['kind'] == 'carpenter':
        record['total_cost'] = record['payment']
        record['details'] = record['carpenter_name']
        total += record['total_cost']
      elif section['kind'] == 'gravel':
        record['total_cost'] = round(record['quantity_m'] * record['price_per_m'])
        record['details'] = f"{record['quantity_m']:g} م³ × {record['price_per_m'] / 100:,.2f}$ · {record['supplier']}"
        total += record['total_cost']
      elif section['kind'] == 'cement':
        record['total_cost'] = record['quantity_bags'] * record['price_per_bag']
        record['details'] = f"{record['quantity_bags']:,} كيس × {record['price_per_bag'] / 100:,.2f}$ · {record['supplier']}"
        total += record['total_cost']
      elif section['kind'] == 'steel':
        record['total_cost'] = record['weight_kg'] * record['price_per_kg']
        record['details'] = f"{record['weight_kg']:,} كغ × {record['price_per_kg'] / 100:,.2f}$ · {record['supplier']}"
        total += record['total_cost']
      elif section['kind'] == 'block':
        record['total_cost'] = record['quantity_pieces'] * record['price_per_piece']
        record['details'] = f"{record['quantity_pieces']:,} قطعة · {record['block_type']}"
        total += record['total_cost']
      elif section['kind'] == 'crane':
        record['total_cost'] = record['cost']
        record['details'] = f"الطابق {record['roof_level']}"
        total += record['total_cost']
      else:
        record['total_cost'] = record['cost']
        record['details'] = record['description']
        total += record['total_cost']
    cost_sections.append({**section, 'records': records, 'total': total})

  result_rows = get_project_result(project_id)
  all_payments = get_project_result_payments()
  result_ids = {row['id'] for row in result_rows}
  project_payments = [row for row in all_payments if row['project_result_id'] in result_ids]
  for result in result_rows:
    result['sold'] = bool(result['sell_price'])
    result['payments'] = [row for row in project_payments if row['project_result_id'] == result['id']]
    result['total_paid'] = sum(row['payment'] for row in result['payments'])
    result['payment_remaining'] = (
      max(0, result['sell_price'] - result['total_paid']) if result['sold'] else 0
    )

  total_costs = sum(section['total'] for section in cost_sections)
  total_received = sum(payment['payment'] for payment in project_payments)
  project.update({
    'cost_sections': cost_sections,
    'results': result_rows,
    'total_costs': total_costs,
    'total_received': total_received,
    'contract_total': sum(result['sell_price'] or 0 for result in result_rows),
    'payments_remaining': sum(result['payment_remaining'] for result in result_rows),
    'frozen_money': max(0, total_costs - total_received),
    'profit': max(0, total_received - total_costs),
  })
  return project

def get_project_record_info_dict(project_id, kind, record_id):
  project = get_project_info_dict(project_id)
  if not project:
    return None

  if kind == 'result':
    record = next((row for row in project['results'] if row['id'] == record_id), None)
    if not record:
      return None
    display_fields = [{'label': 'الوصف', 'value': record['description']}]
    if record.get('notes'):
      display_fields.append({'label': 'ملاحظات', 'value': record['notes']})
    if record['sold']:
      display_fields.extend([
        {'label': 'المشتري', 'value': record['buyer_name'] or '—'},
        {'label': 'تاريخ البيع', 'value': record['sell_date'] or '—'},
        {'label': 'قيمة البيع', 'value': f"{record['sell_price'] / 100:,.2f}$"},
      ])
    section = {'kind': kind, 'title': 'نتائج المشروع'}
  else:
    section = next(
      (row for row in project['cost_sections'] if row['kind'] == kind),
      None,
    )
    if not section:
      return None
    record = next((row for row in section['records'] if row['id'] == record_id), None)
    if not record:
      return None
    money_fields = {
      'carpenter': {'payment'},
      'gravel': {'price_per_m'},
      'cement': {'price_per_bag'},
      'steel': {'price_per_kg'},
      'block': {'price_per_piece'},
      'crane': {'cost'},
      'expense': {'cost'},
    }[kind]
    display_fields = []
    for field in section['fields']:
      value = record.get(field['name'])
      if value in (None, ''):
        continue
      if field['name'] in money_fields:
        value = f"{value / 100:,.2f}$"
      elif field['name'] == 'quantity_m':
        value = f'{value:g}'
      display_fields.append({'label': field['label'], 'value': value})

  return {
    'project': project,
    'record': record,
    'section': section,
    'display_fields': display_fields,
  }

def get_projects_dict():
  project_rows = get_project()
  if not project_rows:
    return {
      'icon': 'ti-briefcase',
      'status': 'error',
      'content': 'لا توجد مشاريع بعد.',
      'name': 'المشاريع',
      'url': '/projects',
      'frozen_money': 0,
      'profit': 0,
    }

  rows = [get_project_info_dict(project['id']) for project in project_rows]
  return {
    'icon': 'ti-briefcase',
    'status': 'success',
    'content': rows,
    'name': 'المشاريع',
    'url': '/projects',
    'frozen_money': sum(project['frozen_money'] for project in rows),
    'profit': sum(project['profit'] for project in rows),
  }