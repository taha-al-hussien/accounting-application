from datetime import datetime
def is_month(m):
  try:
    _ = datetime.strptime(m , "%Y-%m").date()
    return True
  except Exception:
    return False
  
def is_date(d):
  try:
    _ = datetime.strptime(d , "%Y-%m-%d").date()
    return True
  except Exception:
    return False
