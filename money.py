from decimal import Decimal, ROUND_HALF_UP

def money_to_db(value):
  return int((Decimal(str(value).strip()) * 100).quantize(Decimal(1), rounding=ROUND_HALF_UP))

def money_from_db(cents):
  return f'{Decimal(cents) / 100:.2f}'


