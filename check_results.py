"""Recompute a small diagnostic from the published project data. Python 3.9+."""
import csv
import json
from pathlib import Path

path = Path(__file__).with_name("predictions.csv")
with path.open(encoding="utf-8", newline="") as f:
    data = list(csv.DictReader(f))

assert len(data)==1440
samples = {r['sample'] for r in data}
print('Model / batch      Review   Missed')
for model in ['Forest','Logistic']:
    for batch in ['clean','shifted']:
        rows = [r for r in data if r['model']==model and r['batch']==batch]
        assert len(rows)==len(samples)==360 and {r['sample'] for r in rows}==samples
        reviews = sum(int(r['review']) for r in rows)
        missed = sum(r['truth'] != r['prediction'] and r['review']=='0' for r in rows)
        print(f'{model:8} {batch:8} {reviews:5} {missed:8}')
        if batch=='shifted':
            assert missed == {'Logistic':85,'Forest':6}[model]
