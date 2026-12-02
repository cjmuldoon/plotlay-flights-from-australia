# Australia's international flight routes from BITRE's International Airline Activity city pairs (CC BY 3.0 AU):
# passengers on scheduled international flights between each Australian city and each foreign city, by month, from
# January 2009 to the latest month published. Writes
#   data/routes_12m.csv      one row per city pair: the latest 12 months, both directions added up, with airport codes
#   data/routes_by_year.csv  route, year, passengers, foreign city, country, Australian city and departure airport, for
#                            the complete calendar years (2009 to the last full year)
#   data/numbers_py.json     the totals the page and video quote
# Cities are drawn at their main international airport (codes below): BITRE reports cities, not airports.
#   python3 -I py/01_routes.py raw/citypairs.xlsx data
import csv, json, sys, collections, datetime
import openpyxl

AUS = {'Adelaide': 'ADL', 'Brisbane': 'BNE', 'Cairns': 'CNS', 'Canberra': 'CBR', 'Darwin': 'DRW', 'Gold Coast': 'OOL',
       'Hobart': 'HBA', 'Melbourne': 'MEL', 'Newcastle': 'NTL', 'Perth': 'PER', 'Sunshine Coast': 'MCY', 'Sydney': 'SYD',
       'Avalon': 'AVV', 'Toowoomba Wellcamp': 'WTB', 'Townsville': 'TSV', 'Broome': 'BME', 'Port Hedland': 'PHE', 'Norfolk Island': 'NLK'}
FOREIGN = {'Abu Dhabi': 'AUH', 'Anchorage': 'ANC', 'Apia': 'APW', 'Auckland': 'AKL', 'Bandar Seri Begawan': 'BWN',
    'Bangalore': 'BLR', 'Bangkok': 'BKK', 'Beijing': 'PEK', 'Brussels': 'BRU', 'Cebu': 'CEB', 'Chengdu': 'TFU',
    'Chicago': 'ORD', 'Chongqing': 'CKG', 'Christchurch': 'CHC', 'Colombo': 'CMB', 'Dallas': 'DFW', 'Denpasar': 'DPS',
    'Dili': 'DIL', 'Doha': 'DOH', 'Dubai': 'DXB', 'Dunedin': 'DUD', 'Espiritu Santo': 'SON', 'Guangzhou': 'CAN',
    'Haikou': 'HAK', 'Hamilton': 'HLZ', 'Hangzhou': 'HGH', 'Hanoi': 'HAN', 'Ho Chi Minh City': 'SGN', 'Hong Kong': 'HKG',
    'Honiara': 'HIR', 'Honolulu': 'HNL', 'Houston': 'IAH', 'Istanbul': 'IST', 'Jakarta': 'CGK', 'Jinan': 'TNA',
    'Johannesburg': 'JNB', 'Kota Kinabalu': 'BKI', 'Kuala Lumpur': 'KUL', 'Kuching': 'KCH', 'London': 'LHR',
    'Los Angeles': 'LAX', 'Louisville': 'SDF', 'Luzon Island': 'CRK', 'Manila': 'MNL', 'Mauritius': 'MRU', 'Munda': 'MUA',
    'Nadi': 'NAN', 'Nanjing': 'NKG', 'Nauru': 'INU', 'New Delhi': 'DEL', 'New York': 'JFK', 'Noumea': 'NOU',
    'Oakland': 'OAK', 'Osaka': 'KIX', 'Palau': 'ROR', 'Paris': 'CDG', 'Phuket': 'HKT', 'Port Moresby': 'POM',
    'Port Vila': 'VLI', 'Qingdao': 'TAO', 'Queenstown': 'ZQN', 'Rarotonga': 'RAR', 'Riyadh': 'RUH', 'Rome': 'FCO',
    'San Francisco': 'SFO', 'Santiago': 'SCL', 'Sapporo': 'CTS', 'Seoul': 'ICN', 'Shanghai': 'PVG', 'Shenzhen': 'SZX',
    'Singapore': 'SIN', 'Taipei': 'TPE', 'Tarawa': 'TRW', 'Tianjin': 'TSN', 'Tokyo': 'NRT', 'Tongatapu': 'TBU',
    'Toronto': 'YYZ', 'Vancouver': 'YVR', 'Wellington': 'WLG', 'Wuhan': 'WUH', "Xi'an": 'XIY', 'Xiamen': 'XMN',
    'Zhengzhou': 'CGO',
    # (cities served in earlier years, so every year's total is complete)
    'Abuja': 'ABV', 'Al Ain': 'AAN', 'Al-Fujairah': 'FJR', 'Almaty': 'ALA', 'Amsterdam': 'AMS', 'Ankara': 'ESB',
    'Astana': 'NQZ', 'Bahrain': 'BAH', 'Baku': 'GYD', 'Batam': 'BTH', 'Bombay': 'BOM', 'Buenos Aires': 'EZE',
    'Calgary': 'YYC', 'Can Tho': 'VCA', 'Changchun': 'CGQ', 'Changsha': 'CSX', 'Cincinnati': 'CVG', 'Cologne': 'CGN',
    'DRESDEN': 'DRS', 'Da Nang': 'DAD', 'Dhaka': 'DAC', 'Durban': 'DUR', 'Fairbanks': 'FAI', 'Frankfurt': 'FRA',
    'Fukuoka': 'FUK', 'Fuzhou': 'FOC', 'Gaborone': 'GBE', 'General Santos': 'GES', 'Gimhae': 'PUS', 'Guam': 'GUM',
    'Guiyang': 'KWE', 'Harbin': 'HRB', 'Hohhot': 'HET', 'Jeju': 'CJU', 'Kita Kyushu': 'KKJ', 'Kunming': 'KMG',
    'Lanzhou': 'LHW', 'Lima': 'LIM', 'Lombok': 'LOP', 'Luxembourg': 'LUX', 'Macau': 'MFM', 'Manchester': 'MAN',
    'Medan': 'KNO', 'Miami': 'MIA', 'Milwaukee': 'MKE', 'Montevideo': 'MVD', 'Nagoya': 'NGO', 'Nanning': 'NNG',
    'Ningbo': 'NGB', 'Papeete': 'PPT', 'Phnom Penh': 'PNH', 'Rabaul': 'RAB', 'Rio de Janeiro': 'GIG', 'Rotorua': 'ROT',
    'Sharjah': 'SHJ', 'Shenyang': 'SHE', 'Shimkent': 'CIT', 'St Denis de la Reunion': 'RUN', 'Subic Bay': 'SFS',
    'Surabaya': 'SUB', 'Suva': 'SUV', 'Taiyuan': 'TYN', 'Toledo': 'TOL', 'Van Don': 'VDO', 'Vientiane': 'VTE'}

src, out = sys.argv[1], sys.argv[2]
ws = openpyxl.load_workbook(src, read_only=True)['Data']
num = lambda v: v if isinstance(v, (int, float)) else 0
rows = []
for i, r in enumerate(ws.iter_rows(values_only=True)):
    if i == 0 or not isinstance(r[0], datetime.datetime): continue
    rows.append({'m': r[0].date(), 'aus': r[1], 'for': r[2], 'country': r[3], 'pin': num(r[4]), 'pout': num(r[7]), 'pax': num(r[10])})
months = sorted({r['m'] for r in rows})
last12 = months[-12:]
missing = sorted({r['aus'] for r in rows if r['aus'] not in AUS} | {r['for'] for r in rows if r['for'] not in FOREIGN})
pairs = collections.OrderedDict()
for r in rows:
    if r['m'] not in last12 or r['pax'] <= 0: continue
    if r['aus'] not in AUS or r['for'] not in FOREIGN: continue
    k = (r['aus'], r['for'])
    x = pairs.setdefault(k, {'pax': 0, 'in': 0, 'out': 0, 'country': r['country']})
    x['pax'] += r['pax']; x['in'] += r['pin']; x['out'] += r['pout']
lst = sorted(pairs.items(), key=lambda kv: -kv[1]['pax'])
with open(f'{out}/routes_12m.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['australian_city', 'foreign_city', 'country', 'from', 'to', 'passengers', 'passengers_arriving', 'passengers_leaving'])
    for (a, b), x in lst: w.writerow([a, b, x['country'], AUS[a], FOREIGN[b], x['pax'], x['in'], x['out']])
# calendar years complete: up to the last December published
last_full = max(m.year for m in months if m.month == 12)
by = collections.Counter(); yt = collections.Counter(); yr_routes = collections.defaultdict(set); names = {}
for r in rows:
    if r['m'].year > last_full or r['pax'] <= 0 or r['aus'] not in AUS or r['for'] not in FOREIGN: continue
    k = f"{AUS[r['aus']]}-{FOREIGN[r['for']]}"
    by[(k, r['m'].year)] += r['pax']; yt[r['m'].year] += r['pax']; yr_routes[r['m'].year].add(k)
    names[k] = (r['for'], r['country'], r['aus'])
# (each route with its foreign city, country and Australian city, for the rankings by year)
with open(f'{out}/routes_by_year.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['route', 'year', 'passengers', 'foreign_city', 'country', 'australian_city', 'departure'])
    for (k, y), v in sorted(by.items(), key=lambda kv: (kv[0][1], kv[0][0])): fc, co, au = names[k]; w.writerow([k, y, v, fc, co, au, f'{au} ({AUS[au]})'])
# the rankings each year: top 10 foreign cities and top 5 Australian airports, each with its share of the year's
# passengers and the change in share on the year before, in percentage points
def ranks(col, n):
    out_ = {}
    years = sorted(yt)
    for i, y in enumerate(years):
        tot = collections.Counter()
        for (k, yy), v in by.items():
            if yy == y: tot[names[k][col]] += v
        prev = collections.Counter()
        if i:
            for (k, yy), v in by.items():
                if yy == years[i - 1]: prev[names[k][col]] += v
        T, P = sum(tot.values()), sum(prev.values())
        out_[str(y)] = [{'name': nm, 'passengers': v, 'share': round(100 * v / T, 2), 'pts': round(100 * v / T - 100 * prev[nm] / P, 2) if i else None} for nm, v in tot.most_common(n)]
    return out_
by_city = collections.Counter(); by_country = collections.Counter()
for (a, b), x in lst: by_city[a] += x['pax']; by_country[x['country']] += x['pax']
total = sum(x['pax'] for _, x in lst)
nums = {
    'source': 'BITRE, International Airline Activity, city pairs 2009 to current (file of Aug 2026), CC BY 3.0 AU',
    'months': [str(last12[0]), str(last12[-1])], 'first_month': str(months[0]), 'last_month': str(months[-1]),
    'routes_12m': len(lst), 'passengers_12m': total, 'foreign_cities_12m': len({b for (a, b) in pairs}),
    'australian_cities_12m': len({a for (a, b) in pairs}), 'countries_12m': len(by_country),
    'top': [{'route': f'{a} to {b}', 'key': f'{AUS[a]}-{FOREIGN[b]}', 'passengers': x['pax']} for (a, b), x in lst[:10]],
    'by_city': by_city.most_common(), 'by_country': by_country.most_common(12),
    'years': {str(y): {'passengers': yt[y], 'routes': len(yr_routes[y])} for y in sorted(yt)}, 'last_full_year': last_full,
    'unmapped': missing,
    'rank_destinations': ranks(0, 10), 'rank_departures': ranks(2, 5),
}
json.dump(nums, open(f'{out}/numbers_py.json', 'w'), indent=1, default=str)
print(json.dumps({k: nums[k] for k in ('months', 'routes_12m', 'passengers_12m', 'foreign_cities_12m', 'countries_12m', 'last_full_year', 'unmapped')}, default=str))
print(nums['top'][:5]); print({y: v['passengers'] for y, v in nums['years'].items()})
