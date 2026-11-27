from db import *
from dicts import *


print({k: v for k, v in get_app_options().items()})
print((get_app_options()))

def print_table(rows, headers=None, max_width=30, null="–"):
  """Print a list of dicts as an aligned terminal table."""
  if not rows:
    print("(no rows)")
    return

  if headers is None:
    headers = list(rows[0].keys())

  def cell(v):
    return null if v is None else str(v)

  def pad(s, width):
    if len(s) > width:                       # truncate
      s = s[: width - 1] + "…"
      while len(s) > width:
        s = s[:-1]
    return s + " " * (width - len(s))        # pad right

  # column widths
  widths = []
  for h in headers:
    w = len(str(h))
    for r in rows:
      w = max(w, len(cell(r.get(h, ""))))
    widths.append(min(w, max_width))

  sep = "-+-".join("-" * w for w in widths)

  print(" | ".join(pad(str(h), w) for h, w in zip(headers, widths)))
  print(sep)
  for r in rows:
      print(" | ".join(pad(cell(r.get(h, "")), w) for h, w in zip(headers, widths)))
