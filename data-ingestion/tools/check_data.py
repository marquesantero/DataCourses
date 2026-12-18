"""Verify local materials and calculate expected metrics without Databricks."""
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re

DATA = Path(__file__).resolve().parents[1] / 'data'
EXPECTED_RESULTS = {
    'l001': (9, 8, 3, 5, 5, 5, Decimal('195.00')),
    'l002': (8, 16, 6, 9, 6, 5, Decimal('280.00')),
    'l003': (7, 23, 7, 12, 8, 6, Decimal('230.00')),
}


def check_manifest():
    manifest = json.loads((DATA / 'manifest.json').read_text(encoding='utf-8'))
    for item in manifest:
        content = (DATA / item['file']).read_bytes()
        if len(content) != item['bytes'] or hashlib.sha256(content).hexdigest() != item['sha256']:
            raise ValueError(f"File does not match the manifest: {item['file']}")
    return len(manifest)


def convert(row_num):
    try:
        event = json.loads(row_num)
    except json.JSONDecodeError:
        return None, 'INVALID_JSON'
    if not isinstance(event, dict):
        return None, 'JSON_NOT_OBJECT'
    order_key, seq = event.get('order_id'), event.get('seq_no')
    if type(order_key) is not int or order_key < 1 or not str(event.get('event_id') or '').strip():
        return None, 'INVALID_KEY'
    op = event.get('operation')
    if type(seq) is not int or seq < 1 or op not in ('I', 'U', 'D'):
        return None, 'INVALID_CDC'
    try:
        event_ts = datetime.fromisoformat(event['created_at'])
    except (KeyError, TypeError, ValueError):
        return None, 'INVALID_TIMESTAMP'
    status, channel = event.get('status'), event.get('channel')
    if status not in ('PAID', 'PENDING', 'CANCELED', 'REFUNDED') or channel not in ('APP', 'WEB'):
        return None, 'INVALID_DOMAIN'
    raw = str(event.get('amount') or '')
    try:
        amount = Decimal(raw)
        if not re.fullmatch(r'-?[0-9]+([.][0-9]{1,2})?', raw) or amount < 0:
            raise ValueError('Amount outside the contract')
    except (InvalidOperation, ValueError):
        return None, 'INVALID_AMOUNT'
    return ((order_key, seq), (op, event_ts, channel, status, amount)), None


def calculate():
    ledger, current_rows = {}, {}
    total_bronze = total_rejected = 0
    for batch, expected in EXPECTED_RESULTS.items():
        raw_rows = [(f.name, row_num) for f in sorted((DATA / 'input/orders' / batch).glob('*.jsonl'))
                  for row_num in f.read_text(encoding='utf-8').splitlines()]
        bronze = sorted(set(raw_rows))
        total_bronze += len(bronze)
        typed = [convert(row_num) for _, row_num in bronze]
        images_by_version = defaultdict(set)
        for record, error_code in typed:
            if not error_code:
                business_key, image = record
                images_by_version[business_key].add(image)

        reasons = Counter()
        new_rows = {}
        for record, error_code in typed:
            if error_code:
                reasons[error_code] += 1
                continue
            business_key, image = record
            if business_key in ledger:
                reasons['REPLAY' if ledger[business_key] == image else 'CONFLICT_HISTORY'] += 1
            elif len(images_by_version[business_key]) > 1:
                reasons['CONFLICT_IN_BATCH'] += 1
            else:
                reasons['NEW'] += 1
                new_rows[business_key] = image

        ledger.update(new_rows)
        for (order_key, seq), image in new_rows.items():
            if order_key not in current_rows or seq > current_rows[order_key][0]:
                current_rows[order_key] = (seq, image)
        total_rejected += sum(n for m, n in reasons.items() if m not in ('NEW', 'REPLAY'))
        active = [img for _, img in current_rows.values() if img[0] != 'D']
        revenue = sum((img[-1] for img in active if img[3] == 'PAID'), Decimal('0.00'))
        measured = len(raw_rows), total_bronze, total_rejected, len(ledger), len(current_rows), len(active), revenue
        if measured != expected:
            raise AssertionError(f'{batch}: expected {expected}, observed {measured}')
        print(f'{batch}: cumulative Bronze={total_bronze}, quarantine={total_rejected}, '
              f'versions={len(ledger)}, physical={len(current_rows)}, active={len(active)}, revenue={revenue}')
        print('  Decisions for this batch:', dict(sorted(reasons.items())))


if __name__ == '__main__':
    print(f'Manifest verified: {check_manifest()} files.')
    calculate()
