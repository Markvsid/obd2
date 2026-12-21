"""Combine KiCad grouped BOM with reviewed selections. Run after check.py --inventory."""
import csv
import os
import hashlib
import re
from collections import Counter
from pathlib import Path

base = Path(__file__).resolve().parent
audit = base / 'audit'
libdir = Path(os.getenv('KICAD10_FOOTPRINT_DIR', '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints'))


def read(file):
    with file.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def key(row):
    return row['Value'], row['Footprint']


def index(files):
    result = {}
    for file in files:
        for row in read(audit / file):
            if key(row) in result:
                raise ValueError(f'Duplicate key {key(row)}')
            result[key(row)] = row
    return result


def expand(group):
    for token in group.split(','):
        if '-' not in token:
            yield token
            continue
        prefix, start, end = re.fullmatch(r'([A-Z]+)(\d+)-\1(\d+)', token).groups()
        for i in range(int(start), int(end) + 1):
            yield prefix + str(i)


def chip_geometry(row):
    # For two-terminal rectangular chips compare minimum end metallization
    # against both pads. Dimensions are in mm. No allowance for assembly offset.
    lib, part = row['Footprint'].split(':')
    text = ((base if lib == 'VCI' else libdir) / (lib + '.pretty') / (part + '.kicad_mod')).read_text()
    pads = re.findall(r'\(pad "([12])" smd \w+\s+\(at ([-.\d]+) 0\)\s+\(size ([.\d]+) ([.\d]+)\)', text)
    if len(pads) != 2:
        raise ValueError(part)
    length, width, end = (float(row[k]) for k in ('Length', 'Width', 'MinEnd'))
    dl, dw = (float(row[k]) for k in ('LengthTol', 'WidthTol'))
    metrics = []
    for pin, x, w, h in pads:
        x, w, h = abs(float(x)), float(w), float(h)
        # Centered parts. Both extremes bound overlap as a function of length.
        for tip in ((length-dl)/2, (length+dl)/2):
            overlap = min(tip, x+w/2) - max(tip-end, x-w/2)
            metrics.append((overlap, x+w/2-tip, round(h-width-dw,6)))
    overlap, toe, side = map(min, zip(*metrics))
    status = 'Tolerance checked' if overlap > 0 and toe >= 0 and side >= 0 else 'Review'
    return status, (f'Body {length:g} +/-{dl:g} x {width:g} +/-{dw:g}, end min {end:g}, '
                    f'pads {w:g} x {h:g}, pitch {2*x:g}, min overlap {overlap:.3f}, '
                    f'min toe {toe:.3f}, total side margin {side:.3f} mm')


def review(row, part):
    if row['OffBoard']:
        return 'Off board', 'See T1.md for harness validation', ''
    if part.get('Length'):
        status, note = chip_geometry(part)
        return status, note, part['Source']
    if part['Manufacturer'] in ('Coilcraft', 'ECS', 'C&B RESI'):
        return 'Drawing checked', part['Notes'], part['Source']
    check = packages.get(key(row))
    if not check:
        return 'Open', part['Notes'], part['Source']
    if check.get('MPN') and check['MPN'] != part['MPN']:
        return 'Open', 'Review references another ordering code', check['Source']
    return check['Status'], check['Notes'], check['Source']


parts = index(['Active.csv', 'Passives.csv'])
packages = index(['PackageReview.csv'])
for name in ['Recheck.csv', 'ICCheck.csv', 'Corrections.csv']:
    if (audit / name).exists():
        packages.update(index([name]))
inventory = {r['Reference']: r for r in read(audit / 'Components.csv')}
used = set()
output = []
for row in read(base / 'BOM.csv'):
    refs = list(expand(row['References']))
    if len(refs) != int(row['Quantity']):
        raise ValueError(row)
    for ref in refs:
        item = inventory[ref]
        if ref in used or key(item) != key(row) or bool(row['DNP']) != bool(int(item['DNP'])):
            raise ValueError(f'Stale BOM or duplicate {ref}')
        if any(item[k] != row[k] for k in ('Manufacturer','MPN')):
            raise ValueError(f'BOM diverges from netlist at {ref}')
        used.add(ref)
    if refs[0].startswith('TP'):
        if row['Footprint'] != 'TestPoint:TestPoint_Pad_D1.0mm':
            raise ValueError(row)
        continue
    part = parts[key(row)]
    if not all(part[k] for k in ('Manufacturer','MPN','Source')):
        raise ValueError(f'Incomplete selection for {refs}')
    for field in ('Manufacturer','MPN'):
        if row[field] != part[field]:
            raise ValueError(f'{refs} {field} mismatch between KiCad and selection')
    status, evidence, link = review(row, part)
    output.append(dict(**row,
                       Selection=part['Status'], Package=status, Source=part['Source'],
                       SelectionNotes=part['Notes'], PackageEvidence=evidence, PackageSource=link))
if set(inventory) - used != {'R790','R791','TP1600','TP1601'}:
    raise ValueError('Unexpected BOM exclusions')
# Detect local or KiCad library changes since the footprint review.
locked = {r['Footprint']: r['SHA256'] for r in read(audit / 'Footprints.csv')}
seen = set()
for row in inventory.values():
    fp = row['Footprint']
    if row['Sheet'] == '/Optional cable/' or fp in seen:
        continue
    lib, name = fp.split(':')
    file = (base if lib == 'VCI' else libdir) / (lib+'.pretty') / (name+'.kicad_mod')
    digest = hashlib.sha256(file.read_bytes()).hexdigest()
    if locked.get(fp) != digest:
        raise ValueError(f'Review footprint changes before updating the digest for {fp}')
    seen.add(fp)
if seen != set(locked):
    raise ValueError('Footprint inventory has changed')
print(len(seen), 'footprint files match the reviewed revision')
with (base / 'Purchasing.csv').open('w',newline='') as stream:
    writer = csv.DictWriter(stream, output[0].keys(), lineterminator='\n')
    writer.writeheader()
    writer.writerows(output)
for scope, data in [('All',output),('Fitted PCB',[r for r in output if not r['DNP'] and not r['OffBoard']])]:
    print(scope,len(data),'groups,',sum(int(r['Quantity']) for r in data),'placements')
    for field in ('Selection','Package'):
        print(field,Counter(r[field] for r in data))
