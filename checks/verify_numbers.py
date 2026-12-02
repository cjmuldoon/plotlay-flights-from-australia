# Independent check of every number on the page and in the video: re-reads BITRE's workbook directly (no city to
# airport mapping, no Plotlay) and compares with numbers.json and the example's tables. Prints OK or the differences.
#   python3 -I checks/verify_numbers.py raw/citypairs.xlsx numbers.json
import sys, json, collections, datetime, openpyxl
wb = openpyxl.load_workbook(sys.argv[1], read_only=True, data_only=True); N = json.load(open(sys.argv[2]))
ws = None
for s in wb.worksheets:
    rows = list(s.iter_rows(values_only=True))
    for i, r in enumerate(rows[:30]):
        cells = [str(c).strip().lower() if c is not None else '' for c in r]
        if 'australianport' in cells and 'paxin' in cells:
            ws, head, body = s, cells, rows[i + 1:]; break
    if ws: break
assert ws, 'no city pairs sheet'
col = lambda *ns: next(i for i, c in enumerate(head) if any(n in c.replace(' ', '').replace('_', '') for n in ns))
im, ia, ifo, iin, iout = col('month'), col('australianport', 'australiancity'), col('foreignport', 'foreigncity'), col('passengersin', 'paxin'), col('passengersout', 'paxout')
year, last12, pairs12, aus12, pair = collections.Counter(), 0, set(), collections.Counter(), collections.Counter()
months = sorted({r[im] for r in body if isinstance(r[im], (datetime.date, datetime.datetime))})
lastm = months[-1]; firstm = months[-12]
for r in body:
    m = r[im]
    if not isinstance(m, (datetime.date, datetime.datetime)): continue
    num = lambda x: x if isinstance(x, (int, float)) else 0; v = num(r[iin]) + num(r[iout]); year[m.year] += v
    if m >= firstm:
        last12 += v
        if v: pairs12.add((r[ia], r[ifo])); aus12[r[ia]] += v; pair[(r[ia], r[ifo])] += v
diffs = []
def eq(name, a, b):
    print(f'{name}: workbook {a:,}  numbers.json {b:,}' if isinstance(a, int) else f'{name}: workbook {a}  numbers.json {b}'); a != b and diffs.append(name)
eq('months', [firstm.strftime('%Y-%m-01'), lastm.strftime('%Y-%m-01')], N['months'])
eq('passengers, latest 12 months', last12, N['passengers_12m'])
eq('city pairs, latest 12 months', len(pairs12), N['routes_12m'])
eq('Australian cities, latest 12 months', len(aus12), N['australian_cities_12m'])
for y in ('2009', '2019', '2020', '2021', '2025'): eq(f'passengers {y}', year[int(y)], N['years'][y]['passengers'])
top = pair.most_common(5); print('top 5 pairs:', [(f'{a}-{b}', v) for (a, b), v in top])
eq('Sydney to Singapore', pair[('Sydney', 'Singapore')], 1756692); eq('Melbourne to Singapore', pair[('Melbourne', 'Singapore')], 1755401)
eq('Sydney to London', pair[('Sydney', 'London')], 231739); eq('Perth to London', pair[('Perth', 'London')], 146308)
print('OK' if not diffs else f'DIFFERENT: {diffs}')
