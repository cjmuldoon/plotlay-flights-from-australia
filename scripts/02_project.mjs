// The flights from Australia showcase's in-app example (templates/flights-from-australia), built with Plotlay's own
// engine: every international city pair flown from an Australian city since 2009 (BITRE International Airline Activity,
// CC BY 3.0 AU) made into a routes layer with Routes from a table (core/routes.js): one line per pair along the great
// circle between the cities' main airports (OurAirports, public domain), the passengers of each calendar year linked as
// a long table so the time slider steps 2009 to 2025, and the latest 12 months linked as a second table. Coloured and
// widened by passengers. A points layer of the airports. Map pictures on Equal Earth (core/worldproj.js) with the top 10
// overseas cities and top 5 Australian airports of the year beside the map (core/rankings.js).
//   node scripts/02_project.mjs <plotlay repo> <build dir>
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const [PL, B] = process.argv.slice(2);
const imp = (f) => import(pathToFileURL(path.join(PL, f)).href);
const A = await imp('src/core/agent.js'), D = await imp('src/core/datalayers.js'), J = await imp('src/core/datajoin.js'), S = await imp('src/core/datastyle.js'), V = await imp('src/core/views.js'), R = await imp('src/core/routes.js'), CS = await imp('src/core/charts.js');
const csv = (f) => { const [h, ...rs] = fs.readFileSync(path.join(B, f), 'utf8').trim().split(/\r?\n/).map((l) => l.split(',')); return rs.map((r) => Object.fromEntries(h.map((k, i) => [k, r[i]]))); };
const N = JSON.parse(fs.readFileSync(path.join(B, 'data/numbers_py.json'), 'utf8'));
const SOURCE = 'Passengers: Bureau of Infrastructure and Transport Research Economics (BITRE), International Airline Activity, city pairs, CC BY 3.0 AU';
const byYear = csv('data/routes_by_year.csv'), m12 = csv('data/routes_12m.csv');
const LY = N.last_full_year, FY = 2009;
const p = A.newProject({ name: `Flights from Australia: ${(N.passengers_12m / 1e6).toFixed(1)} million passengers in a year`, lat: -10, lng: 140, basemap: 'paper' });
// every route flown in any year since 2009, one line each (its passengers over the years as the value, then replaced
// by the linked tables)
// (the routes of the years and of the latest 12 months: a few began in 2026)
const keys = [...new Set([...byYear.map((r) => r.route), ...m12.map((r) => `${r.from}-${r.to}`)])];
const made = R.addRoutes(p, { rows: keys.map((k) => ({ from: k.split('-')[0], to: k.split('-')[1] })), from: 'from', to: 'to', name: 'International routes', ends: true });
const dl = D.findDataLayer(p, made.layer_id), el = D.findDataLayer(p, made.ends_layer);
dl.attribution = `${SOURCE}. Airports: OurAirports (public domain)`;
el.attribution = 'Airports: OurAirports (public domain)';
// (the value over all the years is no number anyone asks for: the tables carry the years)
for (const a of D.shapesOf(p, dl)) { delete a.data.props.passengers; delete a.data.props.rows; }
for (const a of D.shapesOf(p, el)) { delete a.data.props.passengers; }
dl.fields = dl.fields.filter((f) => f.name !== 'passengers' && f.name !== 'rows'); el.fields = el.fields.filter((f) => f.name !== 'passengers');
const yt = J.tableFromObjects(byYear.map((r) => ({ route: r.route, year: `${r.year}-12-31`, passengers: +r.passengers, foreign_city: r.foreign_city, country: r.country, australian_city: r.australian_city, departure: r.departure })), { name: 'Passengers each year' });
const bY = 'b_flightsyears', b12 = 'b_flights12m';
const ly = J.linkDataset(p, { layer: dl.id, table: yt, blob: bY, name: 'Passengers each year', key: 'route', form: 'long', date: 'year', values: ['passengers'], period: 'year', source: SOURCE });
const t12 = J.tableFromObjects(m12.map((r) => ({ route: `${r.from}-${r.to}`, australian_city: r.australian_city, foreign_city: r.foreign_city, country: r.country, passengers: +r.passengers, arriving: +r.passengers_arriving, leaving: +r.passengers_leaving })), { name: `Passengers, ${N.months[0].slice(0, 7)} to ${N.months[1].slice(0, 7)}` });
const l12 = J.linkDataset(p, { layer: dl.id, table: t12, blob: b12, name: 'The latest 12 months', key: 'route', values: ['passengers', 'arriving', 'leaving'], source: SOURCE });
const tables = { [ly.dataset.id]: yt, [l12.dataset.id]: t12 };
S.setDataStyle(p, { layer: dl.id, by: `data:${ly.dataset.id}:passengers`, date: String(LY), method: 'manual', breaks: [50000, 200000, 500000, 1000000], palette: 'custom', custom: { type: 'seq', colours: ['#e9a23b', '#e0702c', '#c7402d', '#962039', '#4f1043'] }, widthBy: { min: 1, max: 6 }, opacity: 0.92, labels: 'none', filter: { hide: ['No data'] } }, tables);
dl.style.title = 'Passengers in the year, both ways';
S.setColumnLabels(p, { layer: dl.id, labels: [{ column: 'passengers', dataset: ly.dataset.id, label: 'Passengers in the year' }, { column: 'foreign_city', dataset: ly.dataset.id, label: 'Overseas city' }, { column: 'australian_city', dataset: ly.dataset.id, label: 'Australian city' }, { column: 'departure', dataset: ly.dataset.id, label: 'Australian airport' }, { column: 'country', dataset: ly.dataset.id, label: 'Country' }, { column: 'passengers', dataset: l12.dataset.id, label: 'Passengers, latest 12 months' }, { column: 'arriving', dataset: l12.dataset.id, label: 'Arriving in Australia' }, { column: 'leaving', dataset: l12.dataset.id, label: 'Leaving Australia' }, { column: 'km', label: 'Great circle distance (km)' }] });
S.setDataStyle(p, { layer: el.id, by: 'field:routes', method: 'manual', breaks: [2, 5, 10], palette: 'blues', labels: 'name' }, {});
el.style.title = 'Routes from or to the airport';
// map pictures: Equal Earth with the Pacific near the middle, the years on the time slider, and two rankings beside it:
// the top 10 overseas cities and the top 5 Australian airports, each with its share of the year's passengers and the
// change in share on the year before (core/rankings.js). Square for a phone and its video, wide for a page.
const RK = [
    { dataset: ly.dataset.id, by: 'foreign_city', value: 'passengers', n: 10, title: 'Top 10 overseas cities', change: 'points' },
    { dataset: ly.dataset.id, by: 'australian_city', value: 'passengers', n: 5, title: 'Top 5 Australian airports', change: 'points' },
];
const EE = { projection: { kind: 'equal-earth', lon: 130 }, ends: true, rankings: RK };
CS.addChart(p, { type: 'map', source: `layer:${dl.id}`, title: 'Flights from Australia', subtitle: 'Passengers by city pair, both ways: the wider and darker, the more', credit: SOURCE, size: '1:1', theme: 'film', map: { ...EE, legend: false } });
CS.addChart(p, { type: 'map', source: `layer:${dl.id}`, title: `Every international route from Australia, ${LY}`, subtitle: 'Passengers on scheduled flights, both ways, by city pair', credit: SOURCE, size: '16:9', theme: 'film', map: { ...EE, legend: true } });
p.view = { center: [-5, 145], zoom: 3 };
const view = (name, note, center, zoom) => V.addView(p, { name, note, mode: 'plan', plan: { center, zoom, basemap: 'paper' } });
view('Asia and the Pacific', `Singapore, Auckland and Denpasar: the busiest pairs, ${N.top.slice(0, 3).map((t) => t.route).join(', ')}`, [-5, 135], 3.4);
view('Across the Pacific', 'Sydney, Melbourne and Brisbane to Los Angeles, San Francisco, Dallas, Houston, Vancouver and Santiago', [-5, -170], 2.6);
view('To Europe and the Gulf', 'Perth to London and Paris, and the Gulf hubs', [15, 80], 2.6);
delete p.cloud;
const out = path.join(PL, 'templates', 'flights-from-australia'); fs.mkdirSync(out, { recursive: true });
const rnd = (x) => (Array.isArray(x) ? x.map(rnd) : typeof x === 'number' && !Number.isInteger(x) ? Math.round(x * 1e4) / 1e4 : x);
for (const a of p.annotations) if (a.coords) a.coords = rnd(a.coords);
fs.writeFileSync(path.join(out, 'passengers-each-year-table.txt'), J.packTable(yt));
fs.writeFileSync(path.join(out, 'passengers-12-months-table.txt'), J.packTable(t12));
fs.writeFileSync(path.join(out, 'project.json'), JSON.stringify({ format: 'map-overlay-project', version: 1, project: p, blobs: { [bY]: 'passengers-each-year-table.txt', [b12]: 'passengers-12-months-table.txt' } }));
const Nn = { ...N, routes_ever: made.routes, airports: D.shapesOf(p, el).length, matched_years: ly.dataset.report?.matched, unmatched_years: ly.dataset.report?.unmatched, matched_12m: l12.dataset.report?.matched, unmatched_12m: l12.dataset.report?.unmatched };
const km = Object.fromEntries(D.shapesOf(p, dl).map((a) => [a.data.key, a.data.props.km]));
Nn.longest_12m = m12.map((r) => ({ key: `${r.from}-${r.to}`, route: `${r.australian_city} to ${r.foreign_city}`, km: km[`${r.from}-${r.to}`], passengers: +r.passengers })).sort((a, b) => b.km - a.km).slice(0, 5);
fs.writeFileSync(path.join(B, 'numbers.json'), JSON.stringify(Nn, null, 1));
console.log('routes', made.routes, 'airports', Nn.airports, 'unknown', made.unknown, 'years matched', Nn.matched_years, Nn.unmatched_years, '12m', Nn.matched_12m, Nn.unmatched_12m, 'size', fs.statSync(path.join(out, 'project.json')).size, 'longest', JSON.stringify(Nn.longest_12m.slice(0, 3)));
