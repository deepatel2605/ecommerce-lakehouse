"""Independent local checks for CSV inputs. No Spark or customer details exported."""
import csv
import json
import sys
from collections import Counter
from decimal import Decimal
from math import ceil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FX = json.loads((ROOT/'config/fx.json').read_text(), parse_float=Decimal)


def amount(row):
    qty = int(row['quantity'].replace('Two','2'))
    gross = qty * Decimal(row['unit_price'].replace('$',''))
    discount = ceil(gross * Decimal(row['discount_pct'].strip('%')) / 100)
    tax = Decimal(row['tax_amount'].strip('$'))
    return ceil((gross - discount + tax) * FX[row['unit_price_currency'].strip().upper()])


def audit(folder):
    files = sorted((Path(folder)/'order_items/landing').glob('*.csv'))
    if not files:
        raise FileNotFoundError('Expected order_items/landing/*.csv')
    seen, channels = set(), Counter()
    total = duplicates = 0
    for file in files:
        with file.open(encoding='utf-8-sig') as stream:
            for row in csv.DictReader(stream):
                key = row['order_id'], row['item_seq']
                if not all(key):
                    raise ValueError('Missing line key')
                if key in seen:
                    duplicates += 1
                    continue
                seen.add(key)
                total += amount(row)
                channels[row['channel']] += 1
    return dict(files=len(files), lines=len(seen), duplicates=duplicates,
                channels=dict(channels), net_inr=total)


if __name__ == '__main__':
    print(json.dumps(audit(sys.argv[1] if len(sys.argv)>1 else ROOT/'data/sample'), indent=2))
