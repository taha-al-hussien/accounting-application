import sys, os, re
from flask import Flask, render_template, request, redirect, flash, abort, jsonify
from dicts import *
from db_write import *
from classes import *
from check_date import *
import json, threading, math
from db import new_db
new_db()

if getattr(sys, "frozen", False):
  _log = open(os.path.join(os.path.dirname(sys.executable), "app.log"), "a", encoding="utf-8", buffering=1)
  sys.stdout = sys.stderr = _log

def resource_path(p):
  base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
  return os.path.join(base, p)

app = Flask(__name__, template_folder=resource_path('templates'), static_folder=resource_path('static'))
app.secret_key = "wooooooohoooooo"
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 1440

# Context
@app.context_processor
def inject_db():
  return { "app": App().app_html_dict }

# Fillter money from cents to dollars
@app.template_filter('money')
def money_filter(cents):
  return f'{cents / 100:.2f}'

@app.template_filter('money.comma')
def money_filter(cents):
  return f'{cents / 100:,.2f}'

# 404
@app.errorhandler(404)
def page_not_found(error):
  return render_template("404.html", error=error)

# Root
@app.route('/')
def root():
  return render_template('dashbord.html')

@app.route('/app/config', methods=["POST"])
def config_app():
  args = dict(request.form)
  try:
    _ = float(args['starting_base'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة رأس المال الابتدائي غير صحيحة"}), "error")
    return redirect("/")
  if not (args.get('trader_name', '').strip() and args.get('phone_number', '').strip()):
    flash(json.dumps({"msg": "خطأ: لا يمكن أن يكون اسم التاجر أو الرقم فارغا"}), "error")
    return redirect("/")
  if get_app_options():
    flash(json.dumps({"msg": "خطأ: تمت اضافة إعدادات التطبيق مسبقا"}), "error")
    return redirect("/")
  app_config(args)
  flash(json.dumps({"msg": "أُضيفت الإعدادات"}), "success")
  return redirect("/")

# Truck
@app.route('/truck')
def truck():
  return render_template('truck.html', title='القاطرة - السجل')

@app.route('/truck/config', methods=["POST"])
def truck_config():
  args = dict(request.form)
  try:
    _ = float(args['purchase_price'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: سعر شراء القاطرة قيمته غير صحيحة"}), "error")
    return redirect("/truck")
  if is_truck():
    flash(json.dumps({"msg": "خطأ: تمت اضافة القاطرة مسبقا"}), "error")
    return redirect("/truck")
  
  if not float(args["purchase_price"]) > 0:
    flash(json.dumps({"msg": "خطأ: لا يمكن أن يكون سعر الشراء سالباً"}), "error")
    return redirect("/truck")
  
  post_truck_config(args)
  flash(json.dumps({"msg": "أُضيفت القاطرة"}), "success")
  return redirect("/truck")

@app.route('/truck/edit', methods=["POST"])
def truck_edit():
  args = dict(request.form)
  try:
    args["purchase_price"] = float(args['purchase_price'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: سعر شراء القاطرة قيمته غير صحيحة"}), "error")
    return redirect("/truck")
  if not is_truck():
    flash(json.dumps({"msg": "خطأ: لا توجد شاحنة بعد"}), "error")
    return redirect("/truck")
  if not float(args["purchase_price"]) > 0:
    flash(json.dumps({"msg": "خطأ: لا يمكن أن يكون سعر الشراء سالباً"}), "error")
    return redirect("/truck")
  post_truck_edit(args)
  flash(json.dumps({"msg": "عُدلت القاطرة"}), "success")
  return redirect("/truck")

@app.route('/truck/records/add', methods=["POST"])
def truck_record_add():
  args = dict(request.form)
  if not is_truck():
    flash(json.dumps({"msg": "خطأ: لا توجد شاحنة بعد"}), "error")
    return redirect("/truck")
  try:
    _ = float(args['amount'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة غير صحيحة"}), "error")
    return redirect("/truck")
  if not args.get('month_year', '').strip():
    flash(json.dumps({"msg": "خطأ: لا يمكن أن يكون التاريخ فارغا"}), "error")
    return redirect("/truck")
  if not is_month(args['month_year']):
    flash(json.dumps({"msg": "خطأ: تاريخ غير صحيح"}), "error")
    return redirect("/truck")
  if is_truck_profit_record({"month_year": args['month_year']}):
    flash(json.dumps({"msg": f"سجل الشهر {args['month_year']} موجود مسبقاً"}), "error")
    return redirect("/truck")
  add_truck_profit(args)
  flash(json.dumps({"msg": "أُضيفت الأرباح"}), "success")
  return redirect("/truck")

@app.route('/truck/records/<int:id>/edit', methods=["POST"])
def truck_record_edit(id):
  args = dict(request.form)
  try:
    id = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم سحل غير صحيح"}), "error")
    return redirect("/truck")
  if not is_truck_profit_record({"id": id}):
    flash(json.dumps({"msg": "خطأ: سحل غير موجود"}), "error")
    return redirect("/truck")
  args['id'] = id
  try:
    _ = float(args['amount'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة غير صحيحة"}), "error")
    return redirect("/truck")
  
  edit_truck_profit(args)
  flash(json.dumps({"msg": "عُدٍّل السجل"}), "info")
  return redirect("/truck")

@app.route('/truck/records/<int:id>/delete', methods=["POST"])
def truck_record_delete(id):
  try:
    id = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم سحل غير صحيح"}), "error")
    return redirect("/truck")
  if not is_truck_profit_record({"id": id}):
    flash(json.dumps({"msg": "خطأ: سحل غير موجود"}), "error")
    return redirect("/truck")
  delete_truck_profit(id)
  flash(json.dumps({"msg": "حُُذِف السجل"}), "warning")
  return redirect("/truck")

@app.route('/truck/records/delete', methods=["POST"])
def truck_record_delete_all():
  delete_truck_profit_all()
  flash(json.dumps({"msg": "حُُذِفت جميع السجلّات"}), "warning")
  return redirect("/truck")

# Mixer
@app.route('/mixer')
def mixer():
  return render_template('mixer.html', title='الجبّالة - السجل')

@app.route('/mixer/config', methods=["POST"])
def mixer_config():
  args = dict(request.form)
  try:
    _ = float(args['purchase_price'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: سعر شراء الجبّالة قيمته غير صحيحة"}), "error")
    return redirect("/mixer")
  if not args.get('name', '').strip():
    flash(json.dumps({"msg": "خطأ: لا يمكن أن يكون الاسم فارغا"}), "error")
    return redirect("/mixer")
  if is_mixer():
    flash(json.dumps({"msg": "خطأ: تمت اضافة الجبالة مسبقا"}), "error")
    return redirect("/mixer")
  if not float(args["purchase_price"]) > 0:
    flash(json.dumps({"msg": "خطأ: لا يمكن أن يكون سعر الشراء سالباً"}), "error")
    return redirect("/mixer")
  post_mixer_config(args)
  flash(json.dumps({"msg": "أُضيفت الجبّالة"}), "success")
  return redirect("/mixer")

@app.route('/mixer/edit', methods=["POST"])
def mixer_edit():
  args = dict(request.form)
  try:
    print(args['purchase_price'])
    _ = float(args['purchase_price'])
  except (ValueError, TypeError, KeyError) as e:
    flash(json.dumps({"msg": "خطأ: سعر شراء الجبّالة قيمته غير صحيحة"}), "error")
    print(e)
    return redirect("/mixer")
  if not is_mixer():
    flash(json.dumps({"msg": "خطأ: لا توجد جبّالة بعد"}), "error")
    return redirect("/mixer")
  if not float(args["purchase_price"]) > 0:
    flash(json.dumps({"msg": "خطأ: لا يمكن أن يكون سعر الشراء سالباً"}), "error")
    return redirect("/mixer")
  post_mixer_edit(args)
  flash(json.dumps({"msg": "عُدلت الجبّالة"}), "success")
  return redirect("/mixer")

@app.route('/mixer/records/add', methods=["POST"])
def mixer_record_add():
  args = dict(request.form)
  if not is_mixer():
    flash(json.dumps({"msg": "خطأ: لا توجد شاحنة بعد"}), "error")
    return redirect("/mixer")
  try:
    _ = float(args['amount'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة غير صحيحة"}), "error")
    return redirect("/mixer")
  if not args.get('month_year', '').strip():
    flash(json.dumps({"msg": "خطأ: لا يمكن أن يكون التاريخ فارغا"}), "error")
    return redirect("/mixer")
  if not is_month(args['month_year']):
    flash(json.dumps({"msg": "خطأ: تاريخ غير صحيح"}), "error")
    return redirect("/mixer")
  if is_mixer_profit_record({"month_year": args['month_year']}):
    flash(json.dumps({"msg": f"سجل الشهر {args['month_year']} موجود مسبقاً"}), "error")
    return redirect("/mixer")
  add_mixer_profit(args)
  flash(json.dumps({"msg": "أُضيفت الأرباح"}), "success")
  return redirect("/mixer")

@app.route('/mixer/records/<int:id>/edit', methods=["POST"])
def mixer_record_edit(id):
  args = dict(request.form)
  try:
    id = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم سحل غير صحيح"}), "error")
    return redirect("/mixer")

  if not is_mixer_profit_record({"id": id}):
    flash(json.dumps({"msg": "خطأ: سحل غير موجود"}), "error")
    return redirect("/mixer")
  args['id'] = id
  try:
    _ = float(args['amount'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة غير صحيحة"}), "error")
    return redirect("/mixer")
  
  edit_mixer_profit(args)
  flash(json.dumps({"msg": "عُدٍّل السجل"}), "info")
  return redirect("/mixer")

@app.route('/mixer/records/<int:id>/delete', methods=["POST"])
def mixer_record_delete(id):
  try:
    id = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم سحل غير صحيح"}), "error")
    return redirect("/mixer")
  if not is_mixer_profit_record({"id": id}):
    flash(json.dumps({"msg": "خطأ: سحل غير موجود"}), "error")
    return redirect("/mixer")
  delete_mixer_profit(id)
  flash(json.dumps({"msg": "حُُذِف السجل"}), "warning")
  return redirect("/mixer")

@app.route('/mixer/records/delete', methods=["POST"])
def mixer_record_delete_all():
  delete_mixer_profit_all()
  flash(json.dumps({"msg": "حُُذِفت جميع السجلّات"}), "warning")
  return redirect("/mixer")

# Block factory
@app.route('/block_factory')
def block_factory():
  return render_template('block_factory.html', title='معمل البلوك - السجل')

@app.route('/block_factory/config', methods=["POST"])
def block_factory_config():
  args = dict(request.form)
  try:
    _ = float(args['purchase_price'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: سعر شراء الجبّالة قيمته غير صحيحة"}), "error")
    return redirect("/block_factory")
  if not args.get('name', '').strip():
    flash(json.dumps({"msg": "خطأ: لا يمكن أن يكون الاسم فارغا"}), "error")
    return redirect("/block_factory")
  if is_block_factory():
    flash(json.dumps({"msg": "خطأ: تمت اضافة معمل البلوك مسبقا"}), "error")
    return redirect("/block_factory")
  if not float(args["purchase_price"]) > 0:
    flash(json.dumps({"msg": "خطأ: لا يمكن أن يكون سعر الشراء سالباً"}), "error")
    return redirect("/block_factory")
  post_block_factory_config(args)
  flash(json.dumps({"msg": "أُضيف معمل البلوك"}), "success")
  return redirect("/block_factory")

@app.route('/block_factory/edit', methods=["POST"])
def block_factory_edit():
  args = dict(request.form)
  try:
    _ = float(args['purchase_price'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: سعر شراء معمل البلوك قيمته غير صحيحة"}), "error")
    return redirect("/block_factory")
  if not is_block_factory():
    flash(json.dumps({"msg": "خطأ: لا يوجد معمل بلوك بعد"}), "error")
    return redirect("/block_factory")
  if not float(args["purchase_price"]) > 0:
    flash(json.dumps({"msg": "خطأ: لا يمكن أن يكون سعر الشراء سالباً"}), "error")
    return redirect("/block_factory")
  post_block_factory_edit(args)
  flash(json.dumps({"msg": "عُدل معمل البلوك"}), "success")
  return redirect("/block_factory")

@app.route('/block_factory/records/add', methods=["POST"])
def block_factory_record_add():
  args = dict(request.form)
  if not is_block_factory():
    flash(json.dumps({"msg": "خطأ: لا توجد شاحنة بعد"}), "error")
    return redirect("/block_factory")
  try:
    _ = float(args['amount'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة غير صحيحة"}), "error")
    return redirect("/block_factory")
  if not args.get('month_year', '').strip():
    flash(json.dumps({"msg": "خطأ: لا يمكن أن يكون التاريخ فارغا"}), "error")
    return redirect("/block_factory")
  if not is_month(args['month_year']):
    flash(json.dumps({"msg": "خطأ: تاريخ غير صحيح"}), "error")
    return redirect("/block_factory")
  if is_block_factory_profit_record({"month_year": args['month_year']}):
    flash(json.dumps({"msg": f"سجل الشهر {args['month_year']} موجود مسبقاً"}), "error")
    return redirect("/block_factory")
  add_block_factory_profit(args)
  flash(json.dumps({"msg": "أُضيفت الأرباح"}), "success")
  return redirect("/block_factory")

@app.route('/block_factory/records/<int:id>/edit', methods=["POST"])
def block_factory_record_edit(id):
  args = dict(request.form)
  try:
    id = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم سحل غير صحيح"}), "error")
    return redirect("/block_factory")

  if not is_block_factory_profit_record({"id": id}):
    flash(json.dumps({"msg": "خطأ: سحل غير موجود"}), "error")
    return redirect("/block_factory")
  args['id'] = id
  try:
    _ = float(args['amount'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة غير صحيحة"}), "error")
    return redirect("/block_factory")

  edit_block_factory_profit(args)
  flash(json.dumps({"msg": "عُدٍّل السجل"}), "info")
  return redirect("/block_factory")

@app.route('/block_factory/records/<int:id>/delete', methods=["POST"])
def block_factory_record_delete(id):
  try:
    id = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم سحل غير صحيح"}), "error")
    return redirect("/block_factory")
  if not is_block_factory_profit_record({"id": id}):
    flash(json.dumps({"msg": "خطأ: سحل غير موجود"}), "error")
    return redirect("/block_factory")
  delete_block_factory_profit(id)
  flash(json.dumps({"msg": "حُُذِف السجل"}), "warning")
  return redirect("/block_factory")

@app.route('/block_factory/records/delete', methods=["POST"])
def block_factory_record_delete_all():
  delete_block_factory_profit_all()
  flash(json.dumps({"msg": "حُُذِفت جميع السجلّات"}), "warning")
  return redirect("/block_factory")

@app.route('/property')
def property():
  return render_template('property.html', title="العقارات")

@app.route('/property/add', methods=["POST"])
def property_add():
  args = dict(request.form)
  if not (args.get('descreption', '').strip() or args.get('address', '').strip() or args.get('buy_price', '').strip() or args.get('buy_date', '').strip() or args.get('seller_name', '').strip()):
    flash(json.dumps({"msg": "خطأ: الرجاء ملئ جميع الحقول"}), "error")
    return redirect("/property")
  try:
    _ = float(args['buy_price'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة الشراء غير صحيحة"}), "error")
    return redirect("/property")
  if not is_date(args["buy_date"]):
    flash(json.dumps({"msg": "خطأ: تاريخ الشراء غير صحيح"}), "error")
    return redirect("/property")
  add_property(args)
  flash(json.dumps({"msg": "أُضيف العقار"}), "success")
  return redirect("/property")

@app.route('/property/<int:id>/info')
def property_info(id):
  try:
    id = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم سحل غير صحيح"}), "error")
    return redirect("/property")
  
  if not is_property(id):
    flash(json.dumps({"msg": "خطأ: سحل غير موجود"}), "error")
    return redirect("/property")
  return render_template("property_info.html", title=f"عقار رقم {id}", property_with_costs=Properties().property_info_html_dict(id))

@app.route('/property/<int:property_id>/edit', methods=["POST"])
def property_edit(property_id):
  args = dict(request.form)
  try:
    args['id'] = int(property_id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم العقار غير صحيح"}), "error")
    return redirect(f"/property")
  if not is_property(property_id):
    flash(json.dumps({"msg": "خطأ: العقار غير موجود"}), "error")
    return redirect(f"/property")
  if not (args.get('discreption', '').strip() or args.get('address', '').strip() or args.get('buy_price', '').strip() or args.get('buy_date', '').strip() or args.get('seller_name', '').strip()):
    flash(json.dumps({"msg": "خطأ: الرجاء ملئ جميع الحقول الإجبارية"}), "error")
    return redirect(f"/property/{id}/info")
  try:
    _ = float(args['buy_price'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة الشراء غير صحيحة"}), "error")
    return redirect(f"/property/{id}/info")
  if not is_date(args["buy_date"]):
    flash(json.dumps({"msg": "خطأ: تاريخ الشراء غير صحيح"}), "error")
    return redirect(f"/property/{id}/info")
  edit_property(args)
  flash(json.dumps({"msg": "عُدٍّل العقار"}), "success")
  return redirect(f"/property/{property_id}/info")

@app.route('/property/<int:id>/sell', methods=["POST"])
def property_sell(id):
  args = dict(request.form)
  try:
    args['id'] = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم العقار غير صحيح"}), "error")
    return redirect(f"/property")
  if not is_property(id):
    flash(json.dumps({"msg": "خطأ: العقار غير موجود"}), "error")
    return redirect(f"/property")
  if not (args.get('sell_price', '').strip() or args.get('buyer_name', '').strip() or args.get('sell_date', '').strip()):
    flash(json.dumps({"msg": "خطأ: الرجاء ملئ جميع الحقول الإجبارية"}), "error")
    return redirect(f"/property/{id}/info")
  try:
    _ = float(args['buy_price'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة الشراء غير صحيحة"}), "error")
    return redirect(f"/property/{id}/info")
  try:
    _ = float(args['sell_price'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة البيع غير صحيحة"}), "error")
    return redirect(f"/property/{id}/info")
  p = Properties().get_property_with_cost_and_payments_by_property_id(id)
  tb = p['buy_price'] + p['costs']
  if money_to_db(args["sell_price"]) <= tb:
    flash(json.dumps({"msg": "خطأ: لا يمكن البيع بخسارة"}), "error")
    return redirect(f"/property/{id}/info")
  if not is_date(args["sell_date"]):
    flash(json.dumps({"msg": "خطأ: تاريخ البيع غير صحيح"}), "error")
    return redirect(f"/property/{id}/info")
  sell_property(args)
  flash(json.dumps({"msg": "بِيعَ العقار"}), "success")
  return redirect(f"/property/{id}/info")

@app.route('/property/<int:id>/delete', methods=["POST"])
def property_delete(id):
  try:
    id = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم العقار غير صحيح"}), "error")
    return redirect(f"/property")
  if not is_property(id):
    flash(json.dumps({"msg": "خطأ: العقار غير موجود"}), "error")
    return redirect(f"/property")
  try:
    delete_property(id)
  except sqlite3.IntegrityError:
    flash(json.dumps({"msg": "خطأ: لا يمكن حذف القسم لوجود عناصر تابعة له."}), "error")
    return redirect(f"/property/{id}/info")
  flash(json.dumps({"msg": "حٌذِف العقار"}), "warning")
  return redirect("/property")

# @app.route('/property/<int:id>/improvements')
# def property_improvements(id):
  # try:
  #   id = int(id)
  # except (ValueError, TypeError, KeyError):
  #   flash(json.dumps({"msg": "خطأ: رقم سحل غير صحيح"}), "error")
  #   return redirect("/property")
  
  # if not is_property(id):
  #   flash(json.dumps({"msg": "خطأ: سحل غير موجود"}), "error")
  #   return redirect("/property")
  # return render_template("property_improvements.html", title=f"عقار رقم {id}", property=Properties().get_property_with_cost_by_id(id), property_improvements=PropertiesImprovements().get_costs_rows_by_id(id))

@app.route('/property/<int:property_id>/improvements/add', methods=["POST"])
def property_improvements_add(property_id):
  args = dict(request.form)
  try:
    args['property_id'] = int(property_id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم سحل غير صحيح"}), "error")
    return redirect(f"/property/{property_id}/info")
  if not (args.get('description', '').strip() or args.get('improve_date', '').strip() or args.get('cost', '').strip()):
    flash(json.dumps({"msg": "خطأ: الرجاء ملء حميع الحقول"}), "error")
    return redirect(f"/property/{property_id}/info")
  try:
    _ = float(args['cost'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة التكلفة غير صحيحة"}), "error")
    return redirect(f"/property/{property_id}/info")
  if not is_date(args['improve_date']):
    flash(json.dumps({"msg": "خطأ:تاريخ غير صحيح"}), "error")
    return redirect(f"/property/{property_id}/info")
  add_property_improvements(args)
  flash(json.dumps({"msg": "أُضيف التحسين"}), "success")
  return redirect(f"/property/{property_id}/info")

@app.route('/property/<int:property_id>/improvements/<int:id>/edit', methods=["POST"])
def property_improvements_edit(property_id, id):
  args = dict(request.form)
  try:
    args['id'] = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم التحسين غير صحيح"}), "error")
    return redirect(f"/property/{property_id}/info")
  try:
    args['property_id'] = int(property_id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم عقار غير صحيح"}), "error")
    return redirect(f"/property")
  if not (args.get('description', '').strip() or args.get('improve_date', '').strip() or args.get('cost', '').strip()):
    flash(json.dumps({"msg": "خطأ: الرجاء ملء حميع الحقول"}), "error")
    return redirect(f"/property/{property_id}/info")
  try:
    _ = float(args['cost'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة التكلفة غير صحيحة"}), "error")
    return redirect(f"/property/{property_id}/info")
  if not is_date(args['improve_date']):
    flash(json.dumps({"msg": "خطأ:تاريخ غير صحيح"}), "error")
    return redirect(f"/property/{property_id}/info")
  edit_property_improvements(args)
  flash(json.dumps({"msg": "عًدٍّل التحسين"}), "success")
  return redirect(f"/property/{property_id}/info")

@app.route('/property/<int:property_id>/improvements/<int:id>/delete', methods=["POST"])
def property_improvement_delete(id, property_id):
  try:
    property_id = int(property_id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم العقار غير صحيح"}), "error")
    return redirect(f"/property")
  try:
    id = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم التحسين غير صحيح"}), "error")
    return redirect(f"/property{property_id}/info")
  if not is_property(property_id):
    flash(json.dumps({"msg": "خطأ: العقار غير موجود"}), "error")
    return redirect(f"/property")
  if not is_improvement(id):
    flash(json.dumps({"msg": "خطأ: التحسين غير موجود"}), "error")
    return redirect(f"/property/{property_id}/info")
  delete_property_improvement(id)
  flash(json.dumps({"msg": "حُذِف التحسين"}), "warning")
  return redirect(f"/property/{property_id}/info")

# @app.route('/property/<int:property_id>/improvements/delete', methods=["POST"])
# def property_improvements_delete(property_id):
#   try:
#     property_id = int(property_id)
#   except (ValueError, TypeError, KeyError):
#     flash(json.dumps({"msg": "خطأ: رقم العقار غير صحيح"}), "error")
#     return redirect(f"/property")
#   if not is_property(property_id):
#     flash(json.dumps({"msg": "خطأ: العقار غير موجود"}), "error")
#     return redirect(f"/property")
#   if not is_property_has_improvement(property_id):
#     flash(json.dumps({"msg": "خطأ: العقار لا يحتوي على تحسينات"}), "error")
#     return redirect(f"/property")
#   delete_property_improvements(property_id)
#   flash(json.dumps({"msg": "حُُذِفت التحسينات"}), "warning")
#   return redirect(f"/property/{property_id}/improvements")

@app.route('/property/<int:property_id>/sell_payments/add', methods=["POST"])
def property_sell_payments_add(property_id):
  args = dict(request.form)
  try:
    args['property_id'] = int(property_id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم عقار غير صحيح"}), "error")
    return redirect(f"/property")
  if not (args.get('payment_date', '').strip() or args.get('payment', '').strip()):
    flash(json.dumps({"msg": "خطأ: الرجاء ملء حميع الحقول"}), "error")
    return redirect(f"/property/{property_id}/info")
  try:
    _ = float(args['payment'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة القسط غير صحيحة"}), "error")
    return redirect(f"/property/{property_id}/info")
  p = Properties().get_property_with_cost_and_payments_by_property_id(property_id)
  if money_to_db(args["payment"]) > p['payments_remainding']:
    flash(json.dumps({"msg": "خطأ:القسط أكبر من المتبقي دفعه"}), "error")
    return redirect(f"/property/{property_id}/info")
  if not is_date(args['payment_date']):
    flash(json.dumps({"msg": "خطأ:تاريخ غير صحيح"}), "error")
    return redirect(f"/property/{property_id}/info")
  add_property_sell_payments(args)
  flash(json.dumps({"msg": "دُفع القسط"}), "success")
  return redirect(f"/property/{property_id}/info")

@app.route('/property/<int:property_id>/sell_payments/<int:id>/edit', methods=["POST"])
def property_sell_payments_edit(property_id, id):
  args = dict(request.form)
  try:
    args['id'] = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم التحسين غير صحيح"}), "error")
    return redirect(f"/property/{property_id}/info")
  try:
    args['property_id'] = int(property_id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم عقار غير صحيح"}), "error")
    return redirect(f"/property")
  if not (args.get('payment_date', '').strip() or args.get('payment', '').strip()):
    flash(json.dumps({"msg": "خطأ: الرجاء ملء حميع الحقول"}), "error")
    return redirect(f"/property/{property_id}/info")
  try:
    _ = float(args['payment'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: قيمة القسط غير صحيحة"}), "error")
    return redirect(f"/property/{property_id}/info")
  if not is_date(args['payment_date']):
    flash(json.dumps({"msg": "خطأ:تاريخ غير صحيح"}), "error")
    return redirect(f"/property/{property_id}/info")
  edit_property_sell_payments(args)
  flash(json.dumps({"msg": "عًدٍّل القسط"}), "success")
  return redirect(f"/property/{property_id}/info")

@app.route('/property/<int:property_id>/sell_payments/<int:id>/delete', methods=["POST"])
def property_sell_payments_delete(id, property_id):
  try:
    property_id = int(property_id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم العقار غير صحيح"}), "error")
    return redirect(f"/property")
  try:
    id = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم القسط غير صحيح"}), "error")
    return redirect(f"/property{property_id}/info")
  if not is_property(property_id):
    flash(json.dumps({"msg": "خطأ: العقار غير موجود"}), "error")
    return redirect(f"/property")
  if not is_property_sell_payments(id):
    flash(json.dumps({"msg": "خطأ: القسط غير موجود"}), "error")
    return redirect(f"/property/{property_id}/info")
  delete_property_sell_payments(id)
  flash(json.dumps({"msg": "حُذِف القسط"}), "warning")
  return redirect(f"/property/{property_id}/info")


# Customer
@app.route('/customer')
def customer():  
  return render_template('customer.html', title='الزبائن - الأرصدة')

@app.route('/customer/add', methods=["POST"])
def customer_add():
  args = dict(request.form)
  if not args.get('name', '').strip():
    flash(json.dumps({"msg": "خطأ: الرجاء ملئ جميع الحقول الإجبارية"}), "error")
    return redirect("/customer")
  add_customer(args)
  flash(json.dumps({"msg": "أُضيف الزبون"}), "success")
  return redirect("/customer")

@app.route('/customer/<int:id>/edit', methods=["POST"])
def customer_edit(id):
  args = dict(request.form)
  try:
    args['id'] = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم الزبون غير صحيح"}), "error")
    return redirect(f"/customer")
  if not is_customer(id):
    flash(json.dumps({"msg": "خطأ: رقم الزبون غير موجود"}), "error")
    return redirect(f"/customer")
  if not args.get('name', '').strip():
    flash(json.dumps({"msg": "خطأ: الرجاء ملئ جميع الحقول الإجبارية"}), "error")
    return redirect("/customer")
  edit_customer(args)
  flash(json.dumps({"msg": "عُِدٍّل الزبون"}), "success")
  return redirect(f"/customer/{id}/records")

@app.route('/customer/<int:id>/delete', methods=["POST"])
def customer_delete(id):
  try:
    id = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم زبون غير صحيح"}), "error")
    return redirect(f"/customer")
  if not is_customer(id):
    flash(json.dumps({"msg": "خطأ: رقم الزبون غير موجود"}), "error")
    return redirect(f"/customer")
  delete_customer(id)
  flash(json.dumps({"msg": "حُذِفَ الزبون"}), "success")
  return redirect(f"/customer")

# @app.route('/customer/delete', methods=["POST"])
# def customers_delete():
#   delete_customers()
#   flash(json.dumps({"msg": "حُذِفَ الزبائن"}), "success")
#   return redirect(f"/customer")

@app.route('/customer/<int:id>/records')
def customer_records(id):  
  try:
    _ = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم الزبون غير صحيح"}), "error")
    return redirect(f"/customer")
  if not is_customer(id):
    flash(json.dumps({"msg": "خطأ: رقم الزبون غير موجود"}), "error")
    return redirect(f"/customer")
  customer_dict=Customers().customer_record_html_dict(id)
  print(customer_dict)
  return render_template('customer_record.html', title='الزبائن - الأرصدة', customer_dict=customer_dict)

@app.route('/customer/<int:customer_id>/records/add', methods=["POST"])
def customer_record_add(customer_id):
  args = dict(request.form)
  try:
    args['customer_id'] = int(customer_id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم الزبون غير صحيح"}), "error")
    return redirect(f"/customer")
  if not is_customer(customer_id):
    flash(json.dumps({"msg": "خطأ: رقم الزبون غير موجود"}), "error")
    return redirect(f"/customer")
  if not (args.get('amount', '').strip() or args.get('type', '').strip() or args.get('record_date', '').strip()):
    flash(json.dumps({"msg": "خطأ: الرجاء ملئ جميع الحقول الإجبارية"}), "error")
    return redirect(f"/customer/{customer_id}/records")
  try:
    _ = float(args['amount'])
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: الكمية غير صحيحة"}), "error")
    return redirect(f"/customer/{customer_id}/records")
  if not is_date(args['record_date']):
    flash(json.dumps({"msg": "خطأ: تاريخ غير صحيح"}), "error")
    return redirect(f"/customer/{customer_id}/records")
  if args['type'] not in ['for_us', 'for_them']:
    flash(json.dumps({"msg": "خطأ: نوع الكمية غير صحيح"}), "error")
    return redirect(f"/customer/{customer_id}/records")
  add_customer_record(args)
  flash(json.dumps({"msg": "أُضيف السجل"}), "success")
  return redirect(f"/customer/{customer_id}/records")

@app.route('/customer/<int:customer_id>/records/<int:id>/edit', methods=["POST"])
def customer_record_edit(id, customer_id):
  args = dict(request.form)
  try:
    _ = int(customer_id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم الزبون غير صحيح"}), "error")
    return redirect(f"/customer")
  try:
    args['id'] = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم سجل غير صحيح"}), "error")
    return redirect(f"/customer")
  if not is_customer(customer_id):
    flash(json.dumps({"msg": "خطأ: الزبون غير موجود"}), "error")
    return redirect(f"/customer")
  if not is_customer_record(id):
    flash(json.dumps({"msg": "خطأ: السجل غير موجود"}), "error")
    return redirect(f"/customer{id}/records")
  if not (args.get('amount', '').strip() or args.get('type', '').strip() or args.get('record_date', '').strip()):
    flash(json.dumps({"msg": "خطأ: الرجاء ملئ جميع الحقول الإجبارية"}), "error")
    return redirect(f"/customer/{id}/records")
  if not is_date(args['record_date']):
    flash(json.dumps({"msg": "خطأ: تاريخ غير صحيح"}), "error")
    return redirect(f"/customer/{id}/records")
  if args['type'] not in ['for_us', 'for_them']:
    flash(json.dumps({"msg": "خطأ: نوع الكمية غير صحيح"}), "error")
    return redirect(f"/customer/{id}/records")
  edit_customer_record(args)
  flash(json.dumps({"msg": "عُِدٍّل السجل"}), "success")
  return redirect(f"/customer/{id}/records")

@app.route('/customer/<int:customer_id>/records/<int:id>/delete', methods=["POST"])
def customer_record_delete(id, customer_id):
  try:
    _ = int(customer_id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم زبون غير صحيح"}), "error")
    return redirect(f"/customer")
  try:
    _ = int(id)
  except (ValueError, TypeError, KeyError):
    flash(json.dumps({"msg": "خطأ: رقم سجل غير صحيح"}), "error")
    return redirect(f"/customer{id}/records")
  if not is_customer(customer_id):
    flash(json.dumps({"msg": "خطأ: الزبون غير موجود"}), "error")
    return redirect(f"/customer")
  if not is_customer_record(id):
    flash(json.dumps({"msg": "خطأ: السجل غير موجود"}), "error")
    return redirect(f"/customer{id}/records")
  delete_customer_record(id)
  flash(json.dumps({"msg": "حُذِفَ السجل"}), "success")
  return redirect(f"/customer/{customer_id}/records")

# @app.route('/customer/<int:id>/records/delete', methods=["POST"])
# def customer_records_delete(id):
#   try:
#     id = int(id)
#   except (ValueError, TypeError, KeyError):
#     flash(json.dumps({"msg": "خطأ: رقم زبون غير صحيح"}), "error")
#     return redirect(f"/customer")
#   delete_customer_records(id)
#   flash(json.dumps({"msg": "حُذِفَت السجلّات"}), "success")
#   return redirect(f"/customer")
@app.route('/crop')
def crop():
  # return render_template("404.html")
  return render_template("crop.html", title="المحاصيل")


@app.route('/crop/add', methods=["POST"])
def crop_add():
  args = dict(request.form)
  if not args.get('name', '').strip():
    flash(json.dumps({"msg": "خطأ: الرجاء ملئ جميع الحقول الإجبارية"}), "error")
    return redirect("/crop")
  add_crop(args)
  flash(json.dumps({"msg": "أُضيف المحصول"}), "success")
  return redirect("/crop")

@app.route('/crop/<int:id>/lots')
def crop_lots(id):
  a = App()
  if not a.get_crop_by_id(id):
    flash(json.dumps({"msg": "خطأ: المحصول غير موجود"}), "error")
    return redirect("/crop")
  return render_template('crop_lots.html', title='المحصول', **a.crop_lots_html_dict(id))

@app.route('/crop/<int:crop_id>/lots/<int:lot_id>/info')
def crop_lot_info(crop_id, lot_id):
  a = App()
  current_crop = a.get_crop_by_id(crop_id)
  if not current_crop:
    flash(json.dumps({"msg": "خطأ: المحصول غير موجود"}), "error")
    return redirect("/crop")
  lot = next(
    (lot for lot in a.get_crop_lots_with_sells_and_costs(crop_id) if lot['id'] == lot_id),
    None
  )
  if not lot:
    flash(json.dumps({"msg": "خطأ: الدفعة غير موجودة"}), "error")
    return redirect(f"/crop/{crop_id}/lots")
  return render_template(
    'crop_lot_info.html',
    title=f"دفعة {current_crop['name']}",
    current_crop=current_crop,
    lot=lot,
  )

# ===== Crop lots / sells / costs =====

# ---- helpers ----
def find_crop_lot(crop_id, lot_id):
  # the lot, only if it belongs to this crop
  lot = get_crop_lot_by_id(lot_id)
  if lot and lot['crop_id'] == crop_id:
    return lot
  return None

def crop_lot_remaining_kg(lot, exclude_sell_id=None):
  sold = sum(s['weight_kg'] for s in get_crop_lot_sell(lot['id']) if s['id'] != exclude_sell_id)
  return lot['weight_kg'] - sold

# each check returns an error message, or None when everything is fine
# (it also turns weight_kg into an int)
def check_crop_lot_form(args):
  if not (args.get('weight_kg', '').strip() and args.get('price_per_kg', '').strip() and args.get('buy_date', '').strip()):
    return "خطأ: الرجاء ملئ جميع الحقول الإجبارية"
  try:
    args['weight_kg'] = int(args['weight_kg'])
  except (ValueError, TypeError):
    return "خطأ: الوزن غير صحيح"
  if not args['weight_kg'] > 0:
    return "خطأ: يجب أن يكون الوزن أكبر من صفر"
  try:
    price = float(args['price_per_kg'])
  except (ValueError, TypeError):
    return "خطأ: سعر الكيلو غير صحيح"
  if not price > 0:
    return "خطأ: يجب أن يكون سعر الكيلو أكبر من صفر"
  if not is_date(args['buy_date']):
    return "خطأ: تاريخ غير صحيح"
  return None

def check_crop_sell_form(args):
  if not (args.get('buyer_name', '').strip() and args.get('weight_kg', '').strip() and args.get('price_per_kg', '').strip() and args.get('sell_date', '').strip()):
    return "خطأ: الرجاء ملئ جميع الحقول الإجبارية"
  try:
    args['weight_kg'] = int(args['weight_kg'])
  except (ValueError, TypeError):
    return "خطأ: الوزن غير صحيح"
  if not args['weight_kg'] > 0:
    return "خطأ: يجب أن يكون الوزن أكبر من صفر"
  try:
    price = float(args['price_per_kg'])
  except (ValueError, TypeError):
    return "خطأ: سعر الكيلو غير صحيح"
  if not price > 0:
    return "خطأ: يجب أن يكون سعر الكيلو أكبر من صفر"
  if not is_date(args['sell_date']):
    return "خطأ: تاريخ غير صحيح"
  return None

def check_crop_cost_form(args):
  if not (args.get('description', '').strip() and args.get('cost', '').strip() and args.get('cost_date', '').strip()):
    return "خطأ: الرجاء ملئ جميع الحقول الإجبارية"
  try:
    cost = float(args['cost'])
  except (ValueError, TypeError):
    return "خطأ: قيمة المصروف غير صحيحة"
  if not cost > 0:
    return "خطأ: يجب أن تكون قيمة المصروف أكبر من صفر"
  if not is_date(args['cost_date']):
    return "خطأ: تاريخ غير صحيح"
  return None

# ---- lots ----
@app.route('/crop/<int:crop_id>/lots/add', methods=["POST"])
def crop_lot_add(crop_id):
  args = dict(request.form)
  if not get_crop(crop_id):
    flash(json.dumps({"msg": "خطأ: المحصول غير موجود"}), "error")
    return redirect("/crop")
  args['crop_id'] = crop_id
  error = check_crop_lot_form(args)
  if error:
    flash(json.dumps({"msg": error}), "error")
    return redirect(f"/crop/{crop_id}/lots")
  add_crop_lot_record(args)
  flash(json.dumps({"msg": "أُضيفت الدفعة"}), "success")
  return redirect(f"/crop/{crop_id}/lots")

@app.route('/crop/<int:crop_id>/lots/<int:id>/edit', methods=["POST"])
def crop_lot_edit(crop_id, id):
  args = dict(request.form)
  lot = find_crop_lot(crop_id, id)
  if not lot:
    flash(json.dumps({"msg": "خطأ: الدفعة غير موجودة"}), "error")
    return redirect(f"/crop/{crop_id}/lots")
  args['id'] = id
  error = check_crop_lot_form(args)
  if error:
    flash(json.dumps({"msg": error}), "error")
    return redirect(f"/crop/{crop_id}/lots")
  sold_kg = lot['weight_kg'] - crop_lot_remaining_kg(lot)
  if args['weight_kg'] < sold_kg:
    flash(json.dumps({"msg": f"خطأ: الوزن أقل من الكمية المباعة مسبقاً ({sold_kg} كغ)"}), "error")
    return redirect(f"/crop/{crop_id}/lots")
  edit_crop_lot_record(args)
  flash(json.dumps({"msg": "عُدِّلت الدفعة"}), "info")
  return redirect(f"/crop/{crop_id}/lots")

@app.route('/crop/<int:crop_id>/lots/<int:id>/delete', methods=["POST"])
def crop_lot_delete(crop_id, id):
  if not find_crop_lot(crop_id, id):
    flash(json.dumps({"msg": "خطأ: الدفعة غير موجودة"}), "error")
    return redirect(f"/crop/{crop_id}/lots")
  if get_crop_lot_sell(id) or get_crop_lot_costs(id):
    flash(json.dumps({"msg": "خطأ: احذف مبيعات ومصاريف الدفعة أولاً"}), "error")
    return redirect(f"/crop/{crop_id}/lots")
  delete_crop_lot_record(id)
  flash(json.dumps({"msg": "حُذِفت الدفعة"}), "warning")
  return redirect(f"/crop/{crop_id}/lots")

# ---- sells ----
@app.route('/crop/<int:crop_id>/lots/<int:lot_id>/sells/add', methods=["POST"])
def crop_lot_sell_add(crop_id, lot_id):
  args = dict(request.form)
  lot = find_crop_lot(crop_id, lot_id)
  if not lot:
    flash(json.dumps({"msg": "خطأ: الدفعة غير موجودة"}), "error")
    return redirect(f"/crop/{crop_id}/lots")
  args['lot_id'] = lot_id
  error = check_crop_sell_form(args)
  if error:
    flash(json.dumps({"msg": error}), "error")
    return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")
  remaining = crop_lot_remaining_kg(lot)
  if args['weight_kg'] > remaining:
    flash(json.dumps({"msg": f"خطأ: الكمية المتبقية في الدفعة {remaining} كغ فقط"}), "error")
    return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")
  add_crop_lot_sell_record(args)
  flash(json.dumps({"msg": "أُضيفت عملية البيع"}), "success")
  return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")

@app.route('/crop/<int:crop_id>/lots/<int:lot_id>/sells/<int:id>/edit', methods=["POST"])
def crop_lot_sell_edit(crop_id, lot_id, id):
  args = dict(request.form)
  lot = find_crop_lot(crop_id, lot_id)
  if not lot:
    flash(json.dumps({"msg": "خطأ: الدفعة غير موجودة"}), "error")
    return redirect(f"/crop/{crop_id}/lots")
  sell = get_crop_lot_sell_by_id(id)
  if not sell or sell['lot_id'] != lot_id:
    flash(json.dumps({"msg": "خطأ: عملية البيع غير موجودة"}), "error")
    return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")
  args['id'] = id
  error = check_crop_sell_form(args)
  if error:
    flash(json.dumps({"msg": error}), "error")
    return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")
  remaining = crop_lot_remaining_kg(lot, exclude_sell_id=id)    # without the sale being edited
  if args['weight_kg'] > remaining:
    flash(json.dumps({"msg": f"خطأ: الكمية المتاحة للبيع {remaining} كغ فقط"}), "error")
    return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")
  edit_crop_lot_sell_record(args)
  flash(json.dumps({"msg": "عُدِّلت عملية البيع"}), "info")
  return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")

@app.route('/crop/<int:crop_id>/lots/<int:lot_id>/sells/<int:id>/delete', methods=["POST"])
def crop_lot_sell_delete(crop_id, lot_id, id):
  if not find_crop_lot(crop_id, lot_id):
    flash(json.dumps({"msg": "خطأ: الدفعة غير موجودة"}), "error")
    return redirect(f"/crop/{crop_id}/lots")
  sell = get_crop_lot_sell_by_id(id)
  if not sell or sell['lot_id'] != lot_id:
    flash(json.dumps({"msg": "خطأ: عملية البيع غير موجودة"}), "error")
    return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")
  delete_crop_lot_sell_record(id)
  flash(json.dumps({"msg": "حُذِفت عملية البيع"}), "warning")
  return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")

# ---- costs ----
@app.route('/crop/<int:crop_id>/lots/<int:lot_id>/costs/add', methods=["POST"])
def crop_lot_cost_add(crop_id, lot_id):
  args = dict(request.form)
  if not find_crop_lot(crop_id, lot_id):
    flash(json.dumps({"msg": "خطأ: الدفعة غير موجودة"}), "error")
    return redirect(f"/crop/{crop_id}/lots")
  if get_crop_lot_sell(lot_id):
    flash(json.dumps({"msg": "خطأ: لا يمكن إضافة مصاريف بعد تسجيل أول عملية بيع"}), "error")
    return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")
  args['lot_id'] = lot_id
  error = check_crop_cost_form(args)
  if error:
    flash(json.dumps({"msg": error}), "error")
    return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")
  add_crop_lot_costs_record(args)
  flash(json.dumps({"msg": "أُضيف المصروف"}), "success")
  return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")

@app.route('/crop/<int:crop_id>/lots/<int:lot_id>/costs/<int:id>/edit', methods=["POST"])
def crop_lot_cost_edit(crop_id, lot_id, id):
  args = dict(request.form)
  if not find_crop_lot(crop_id, lot_id):
    flash(json.dumps({"msg": "خطأ: الدفعة غير موجودة"}), "error")
    return redirect(f"/crop/{crop_id}/lots")
  cost = get_crop_lot_costs_by_id(id)
  if not cost or cost['lot_id'] != lot_id:
    flash(json.dumps({"msg": "خطأ: المصروف غير موجود"}), "error")
    return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")
  args['id'] = id
  error = check_crop_cost_form(args)
  if error:
    flash(json.dumps({"msg": error}), "error")
    return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")
  edit_crop_lot_costs_record(args)
  flash(json.dumps({"msg": "عُدِّل المصروف"}), "info")
  return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")

@app.route('/crop/<int:crop_id>/lots/<int:lot_id>/costs/<int:id>/delete', methods=["POST"])
def crop_lot_cost_delete(crop_id, lot_id, id):
  if not find_crop_lot(crop_id, lot_id):
    flash(json.dumps({"msg": "خطأ: الدفعة غير موجودة"}), "error")
    return redirect(f"/crop/{crop_id}/lots")
  cost = get_crop_lot_costs_by_id(id)
  if not cost or cost['lot_id'] != lot_id:
    flash(json.dumps({"msg": "خطأ: المصروف غير موجود"}), "error")
    return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")
  delete_crop_lot_costs_record(id)
  flash(json.dumps({"msg": "حُذِف المصروف"}), "warning")
  return redirect(f"/crop/{crop_id}/lots/{lot_id}/info")

PROJECT_RECORD_RULES = {
  'carpenter': {
    'required': ('carpenter_name', 'payment', 'record_date'),
    'positive': ('payment',), 'dates': ('record_date',),
    'labels': {'payment': 'الأجر'},
  },
  'gravel': {
    'required': ('quantity_m', 'price_per_m', 'record_date', 'supplier'),
    'positive': ('quantity_m', 'price_per_m'), 'dates': ('record_date',),
    'labels': {'quantity_m': 'الكمية', 'price_per_m': 'السعر'},
  },
  'cement': {
    'required': ('quantity_bags', 'price_per_bag', 'record_date', 'supplier'),
    'integers': ('quantity_bags',), 'positive': ('price_per_bag',), 'dates': ('record_date',),
    'labels': {'quantity_bags': 'عدد الأكياس', 'price_per_bag': 'السعر'},
  },
  'steel': {
    'required': ('weight_kg', 'price_per_kg', 'record_date', 'supplier'),
    'integers': ('weight_kg',), 'positive': ('price_per_kg',), 'dates': ('record_date',),
    'labels': {'weight_kg': 'الوزن', 'price_per_kg': 'السعر'},
  },
  'block': {
    'required': ('quantity_pieces', 'block_type', 'price_per_piece', 'record_date'),
    'integers': ('quantity_pieces',), 'positive': ('price_per_piece',), 'dates': ('record_date',),
    'labels': {'quantity_pieces': 'عدد القطع', 'price_per_piece': 'السعر'},
  },
  'crane': {
    'required': ('roof_level', 'cost', 'record_date'),
    'integers': ('roof_level',),
    'positive': ('cost',), 
    'dates': ('record_date',),
    'labels': {'roof_level': 'الطابق', 'cost': 'التكلفة'},
  },
  'expense': {
    'required': ('description', 'cost', 'record_date'),
    'positive': ('cost',), 'dates': ('record_date',),
    'labels': {'cost': 'التكلفة'},
  },
  'result': {
    'required': ('description',), 'positive': (), 'dates': (),
    'labels': {},
  },
}
MAX_SQLITE_INTEGER = 9_223_372_036_854_775_807

@app.route('/projects')
def projects():
  project_section = get_projects_dict()
  project_rows = project_section['content'] if project_section['status'] == 'success' else []
  return render_template('projects.html', title='المشاريع', projects=project_rows)

@app.route('/projects/add', methods=["POST"])
def project_add():
  args = dict(request.form)
  if not args.get('name', '').strip():
    flash(json.dumps({"msg": "خطأ: اسم المشروع مطلوب"}), "error")
    return redirect('/projects')
  args['name'] = args['name'].strip()
  add_project(args)
  flash(json.dumps({"msg": "أُضيف المشروع"}), "success")
  return redirect('/projects')

@app.route('/projects/<int:project_id>/info')
def project_info(project_id):
  project = get_project_info_dict(project_id)
  if not project:
    flash(json.dumps({"msg": "خطأ: المشروع غير موجود"}), "error")
    return redirect('/projects')
  return render_template('project_info.html', title=project['name'], project=project)

@app.route('/projects/<int:project_id>/records/<kind>/<int:record_id>/info')
def project_record_info(project_id, kind, record_id):
  record_info = get_project_record_info_dict(project_id, kind, record_id)
  if not record_info:
    flash(json.dumps({"msg": "خطأ: السجل غير موجود"}), "error")
    return redirect(f"/projects/{project_id}/info")
  title = record_info['record'].get('description') or record_info['section']['title']
  return render_template(
    'project_record_info.html',
    title=title,
    record_info=record_info,
  )

@app.route('/projects/<int:project_id>/edit', methods=["POST"])
def project_edit(project_id):
  project = get_project(project_id)
  if not project:
    flash(json.dumps({"msg": "خطأ: المشروع غير موجود"}), "error")
    return redirect('/projects')
  name = request.form.get('name', '').strip()
  if not name:
    flash(json.dumps({"msg": "خطأ: اسم المشروع مطلوب"}), "error")
    return redirect(f"/projects/{project_id}/info")
  edit_project({'id': project_id, 'name': name, 'notes': request.form.get('notes', '').strip()})
  flash(json.dumps({"msg": "عُدِّل المشروع"}), "info")
  return redirect(f"/projects/{project_id}/info")

@app.route('/projects/<int:project_id>/delete', methods=["POST"])
def project_delete(project_id):
  if not get_project(project_id):
    flash(json.dumps({"msg": "خطأ: المشروع غير موجود"}), "error")
    return redirect('/projects')
  delete_project(project_id)
  flash(json.dumps({"msg": "حُذِف المشروع وجميع سجلاته"}), "warning")
  return redirect('/projects')

def check_project_record(kind, args):
  rules = PROJECT_RECORD_RULES.get(kind)
  if not rules:
    return "خطأ: نوع السجل غير معروف"
  if any(not args.get(field, '').strip() for field in rules['required']):
    return "خطأ: الرجاء ملء جميع الحقول الإجبارية"
  for field in rules.get('integers', ()):
    try:
      args[field] = int(args[field])
    except (ValueError, TypeError):
      return f"خطأ: قيمة {rules['labels'][field]} غير صحيحة"
    if args[field] <= 0:
      return f"خطأ: يجب أن تكون {rules['labels'][field]} أكبر من صفر"
  for field in rules.get('positive', ()):
    try:
      value = float(args[field])
      cents = money_to_db(args[field]) if field in PROJECT_RECORD_CONFIG[kind][2] else None
    except (ValueError, TypeError, ArithmeticError):
      return f"خطأ: قيمة {rules['labels'][field]} غير صحيحة"
    if not math.isfinite(value) or value <= 0 or (
      cents is not None and (cents <= 0 or cents > MAX_SQLITE_INTEGER)
    ):
      return f"خطأ: يجب أن تكون {rules['labels'][field]} أكبر من صفر"
  for field in rules.get('dates', ()):
    if not is_date(args[field]):
      return "خطأ: تاريخ غير صحيح"
  if kind == 'crane':
    if args['roof_level'] not in range(1, 5):
      return "خطأ: الطابق يجب أن يكون بين 1 و4"
    if is_crane_level_exsists(args['roof_level']):
      return "خطأ: أُنجز الطابق مسبقاً"
  return None

@app.route('/projects/<int:project_id>/records/<kind>/add', methods=["POST"])
def project_record_add(project_id, kind):
  if not get_project(project_id):
    flash(json.dumps({"msg": "خطأ: المشروع غير موجود"}), "error")
    return redirect('/projects')
  args = dict(request.form)
  error = check_project_record(kind, args)
  if error:
    flash(json.dumps({"msg": error}), "error")
    return redirect(f"/projects/{project_id}/info")
  args['project_id'] = project_id
  if kind == 'result':
    args.update({'buyer_name': None, 'sell_price': None, 'sell_date': None})
  add_project_record(kind, args)
  flash(json.dumps({"msg": "أُضيف السجل"}), "success")
  return redirect(f"/projects/{project_id}/info")

@app.route('/projects/<int:project_id>/records/<kind>/<int:record_id>/delete', methods=["POST"])
def project_record_delete(project_id, kind, record_id):
  if not get_project(project_id):
    flash(json.dumps({"msg": "خطأ: المشروع غير موجود"}), "error")
    return redirect('/projects')
  if kind not in PROJECT_RECORD_CONFIG or not delete_project_record(kind, record_id, project_id):
    flash(json.dumps({"msg": "خطأ: السجل غير موجود"}), "error")
    return redirect(f"/projects/{project_id}/info")
  flash(json.dumps({"msg": "حُذِف السجل"}), "warning")
  return redirect(f"/projects/{project_id}/info")

@app.route('/projects/<int:project_id>/records/result/<int:result_id>/sell', methods=["POST"])
def project_result_sell(project_id, result_id):
  result = get_project_result_by_id(result_id)
  if not result or result['project_id'] != project_id:
    flash(json.dumps({"msg": "خطأ: النتيجة غير موجودة"}), "error")
    return redirect(f"/projects/{project_id}/info")
  if result['sell_price']:
    flash(json.dumps({"msg": "خطأ: تم تسجيل بيع هذه النتيجة مسبقاً"}), "error")
    return redirect(f"/projects/{project_id}/records/result/{result_id}/info")

  buyer_name = request.form.get('buyer_name', '').strip()
  sell_price = request.form.get('sell_price', '').strip()
  sell_date = request.form.get('sell_date', '').strip()
  if not buyer_name:
    flash(json.dumps({"msg": "خطأ: اسم المشتري مطلوب عند البيع"}), "error")
    return redirect(f"/projects/{project_id}/records/result/{result_id}/info")
  try:
    sale_value = float(sell_price)
    sale_cents = money_to_db(sell_price)
    if (
      not math.isfinite(sale_value)
      or sale_value <= 0
      or sale_cents <= 0
      or sale_cents > MAX_SQLITE_INTEGER
    ):
      raise ValueError
  except (ValueError, TypeError, ArithmeticError):
    flash(json.dumps({"msg": "خطأ: قيمة البيع غير صحيحة"}), "error")
    return redirect(f"/projects/{project_id}/records/result/{result_id}/info")
  if not is_date(sell_date):
    flash(json.dumps({"msg": "خطأ: تاريخ البيع غير صحيح"}), "error")
    return redirect(f"/projects/{project_id}/records/result/{result_id}/info")

  if not add_project_result_sale({
    'id': result_id,
    'project_id': project_id,
    'buyer_name': buyer_name,
    'sell_price': sell_price,
    'sell_date': sell_date,
  }):
    flash(json.dumps({"msg": "خطأ: تعذر تسجيل البيع"}), "error")
    return redirect(f"/projects/{project_id}/records/result/{result_id}/info")
  flash(json.dumps({"msg": "سُجِّل بيع النتيجة"}), "success")
  return redirect(f"/projects/{project_id}/records/result/{result_id}/info")

@app.route('/projects/<int:project_id>/results/<int:result_id>/payments/add', methods=["POST"])
def project_result_payment_add(project_id, result_id):
  project = get_project(project_id)
  result = get_project_result_by_id(result_id)
  if not project or not result or result['project_id'] != project_id:
    flash(json.dumps({"msg": "خطأ: نتيجة المشروع غير موجودة"}), "error")
    return redirect(f"/projects/{project_id}/info")
  result_info_url = f"/projects/{project_id}/records/result/{result_id}/info"
  amount = request.form.get('payment', '').strip()
  payment_date = request.form.get('payment_date', '').strip()
  try:
    amount_value = float(amount)
    payment_cents = money_to_db(amount)
    if (
      not math.isfinite(amount_value)
      or amount_value <= 0
      or payment_cents <= 0
      or payment_cents > MAX_SQLITE_INTEGER
    ):
      raise ValueError
  except (ValueError, TypeError, ArithmeticError):
    flash(json.dumps({"msg": "خطأ: قيمة الدفعة غير صحيحة"}), "error")
    return redirect(result_info_url)
  if not is_date(payment_date):
    flash(json.dumps({"msg": "خطأ: تاريخ الدفعة غير صحيح"}), "error")
    return redirect(result_info_url)
  if not result['sell_price']:
    flash(json.dumps({"msg": "خطأ: أضف سعر البيع لنتيجة المشروع قبل تسجيل الدفعات"}), "error")
    return redirect(result_info_url)
  payments = get_project_result_payments(result_id)
  remaining = max(0, result['sell_price'] - sum(payment['payment'] for payment in payments))
  if payment_cents > remaining:
    flash(json.dumps({"msg": f"خطأ: المبلغ المتبقي للتحصيل {remaining / 100:,.2f}$ فقط"}), "error")
    return redirect(result_info_url)
  add_project_result_payment({
    'project_result_id': result_id,
    'payment': amount,
    'payment_date': payment_date,
    'notes': request.form.get('notes', '').strip(),
  })
  flash(json.dumps({"msg": "سُجِّلت الدفعة"}), "success")
  return redirect(result_info_url)

@app.route('/projects/<int:project_id>/results/<int:result_id>/payments/<int:payment_id>/delete', methods=["POST"])
def project_result_payment_delete(project_id, result_id, payment_id):
  project = get_project(project_id)
  result = get_project_result_by_id(result_id)
  if not project or not result or result['project_id'] != project_id:
    flash(json.dumps({"msg": "خطأ: نتيجة المشروع غير موجودة"}), "error")
    return redirect(f"/projects/{project_id}/info")
  result_info_url = f"/projects/{project_id}/records/result/{result_id}/info"
  payment = get_project_result_payments_by_id(payment_id)
  if not payment or payment['project_result_id'] != result_id:
    flash(json.dumps({"msg": "خطأ: الدفعة غير موجودة"}), "error")
  elif delete_project_result_payment(payment_id, result_id):
    flash(json.dumps({"msg": "حُذِفت الدفعة"}), "warning")
  return redirect(result_info_url)

RECEIPTS = {
  "property_payment": ("receipts/property_payment.html", Properties().get_property_payment_receipt_by_id),
  # "project_payment":  ("receipts/project_payment.html",  get_project_payment_receipt),
  # "crop_sell":        ("receipts/crop_sell.html",        get_crop_sell_receipt),
}

@app.route("/receipt/<kind>/<int:record_id>")
def receipt(kind, record_id):
  if kind not in RECEIPTS:
    abort(404)
  template, loader = RECEIPTS[kind]
  data = loader(record_id)          # reads from the DB, returns a dict or None
  if not data:
    abort(404)
  return render_template(template, r=data)

# ---- Receipt check (used by the "فحص الوصل" popup) ----
# add to the imports at the top of app.py:   import re   and   jsonify  (from flask import ... jsonify)

@app.route("/api/receipt/<code>")
def api_receipt(code):
  def _money_text(cents):
    return f"{cents / 100:,.2f}$"
  m = re.fullmatch(r"(pro|prj)-(\d+)-(\d+)", code.strip().lower())
  if not m:
    return jsonify(ok=False, error="صيغة الرمز غير صحيحة، مثال: pro-1-23 أو prj-3-7")
  kind, owner_id, payment_id = m.group(1), int(m.group(2)), int(m.group(3))
  not_found = jsonify(ok=False, error="لا يوجد وصل بهذا الرمز")

  if kind == "pro":                       # property payment
    payment = get_property_sell_payment_by_id(payment_id)
    prop = get_property(owner_id)
    if not payment or not prop or payment['property_id'] != owner_id:
      return not_found
    fields = [
      {"label": "العقار", "value": prop.get('description') or "—"},
      {"label": "اسم المشتري", "value": prop.get('buyer_name') or "—"},
    ]
    if prop.get('sell_price') is not None:
      fields.append({"label": "قيمة البيع", "value": _money_text(prop['sell_price'])})
    fields.append({"label": "ملاحظات", "value": payment.get('notes') or "—"})
    return jsonify(
      ok=True, kind=kind, code=f"pro-{owner_id}-{payment_id}",
      title="إيصال دفعة عقار", date=payment['payment_date'],
      amount=_money_text(payment['payment']), fields=fields,
      url=f"/property/{owner_id}/info", open_label="فتح العقار",
    )

  # project result payment
  payment = get_project_result_payments_by_id(payment_id)
  if not payment:
    return not_found
  result = get_project_result_by_id(payment['project_result_id'])
  project = get_project(owner_id)
  if not result or not project or result['project_id'] != owner_id:
    return not_found
  fields = [
    {"label": "المشروع", "value": project['name']},
    {"label": "النتيجة", "value": result.get('description') or "—"},
    {"label": "اسم المشتري", "value": result.get('buyer_name') or "—"},
  ]
  if result.get('sell_price') is not None:
    fields.append({"label": "قيمة البيع", "value": _money_text(result['sell_price'])})
  fields.append({"label": "ملاحظات", "value": payment.get('notes') or "—"})
  return jsonify(
    ok=True, kind=kind, code=f"prj-{owner_id}-{payment_id}",
    title="إيصال دفعة مشروع", date=payment['payment_date'],
    amount=_money_text(payment['payment']), fields=fields,
    url=f"/projects/{owner_id}/records/result/{result['id']}/info", open_label="فتح المشروع",
  )

if __name__ == '__main__':
  if getattr(sys, "frozen", False):
    # packaged program: server in the background + tray icon
    import webbrowser, pystray
    from PIL import Image
    url = "http://127.0.0.1:5005"
    threading.Thread(
      target=lambda: app.run(host='127.0.0.1', port=5005, debug=False, use_reloader=False, threaded=True),
      daemon=True
    ).start()
    threading.Timer(1, lambda: webbrowser.open(url)).start()
    try:
      img = Image.open(resource_path("static/img/logo.png"))
    except Exception:
      img = Image.new("RGB", (64, 64), "#206bc4")
    pystray.Icon(
      "Trades", img, "تجاراتي" if sys.platform == "win32" else "Accounting",
      menu=pystray.Menu(
        pystray.MenuItem("فتح البرنامج", lambda: webbrowser.open(url), default=True),
        pystray.MenuItem("إغلاق", lambda icon, item: (icon.stop(), os._exit(0))),
      ),
    ).run()
  else:
    # normal development run
    app.run(host='127.0.0.1', port=5005)
