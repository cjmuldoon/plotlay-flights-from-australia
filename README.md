# Where Australia flies

Every scheduled international city pair flown from an Australian city since January 2009, from BITRE's International Airline Activity figures, drawn along great circles on an Equal Earth map in [Plotlay](https://www.getplotlay.com). **Live version, with the video:** [getplotlay.com/showcase/flights-from-australia](https://www.getplotlay.com/showcase/flights-from-australia/)

![Every international city pair flown from Australia in 2025 on the Equal Earth projection, wider and darker for more passengers, with the top 10 overseas cities and top 5 Australian airports of the year](visuals/hero_16x9.jpg)

**45,618,736 passengers on scheduled international flights to and from Australia in the 12 months September 2025 to August 2026, on 199 city pairs between 12 Australian cities and 73 cities in 37 countries.** Sydney to Singapore (1,756,692) and Melbourne to Singapore (1,755,401) were the busiest pairs. In 2021 the total fell to 1,555,361; in 2025 it was 44,848,534, above 2019's 42,508,455.

[![Open in Plotlay](https://img.shields.io/badge/Open_in-Plotlay-1d4f91)](https://app.plotlay.io/?example=flights-from-australia&as=client)

| Australian city | Passengers, Sep 2025 to Aug 2026 |
|---|---:|
| Sydney | 17,364,256 |
| Melbourne | 12,327,016 |
| Brisbane | 7,183,277 |
| Perth | 5,541,047 |
| Adelaide | 1,236,596 |
| Gold Coast | 786,390 |
| Cairns | 679,746 |
| Darwin | 286,321 |
| Sunshine Coast | 87,020 |
| Newcastle | 63,777 |
| Canberra | 42,279 |
| Hobart | 21,011 |

## The top 10 and the top 5, 2025

Share of the year's passengers, and the change in share on 2024 in percentage points. A change in points is against the rest, not growth: Singapore's own passengers rose in 2025 while its share fell.

| # | Overseas city | Share | Change, points |
|---:|---|---:|---:|
| 1 | Singapore | 14.4% | -0.5 |
| 2 | Denpasar | 9.2% | -0.2 |
| 3 | Auckland | 9.2% | -0.5 |
| 4 | Dubai | 5.4% | +0.0 |
| 5 | Hong Kong | 5.2% | +0.6 |
| 6 | Kuala Lumpur | 4.4% | -0.1 |
| 7 | Doha | 4.0% | +0.4 |
| 8 | Tokyo | 3.8% | -0.1 |
| 9 | Bangkok | 3.1% | +0.3 |
| 10 | Nadi | 2.7% | -0.2 |

| # | Australian airport | Share | Change, points |
|---:|---|---:|---:|
| 1 | Sydney | 38.5% | -1.2 |
| 2 | Melbourne | 27.4% | -0.4 |
| 3 | Brisbane | 15.5% | +0.6 |
| 4 | Perth | 12.0% | +0.4 |
| 5 | Adelaide | 2.6% | +0.3 |

In 2021, with the border closed, the year carried 1,555,361 passengers and its shares swing: Auckland 25.1% (up 13.7 points, the trans-Tasman bubble), Perth down 4.7 points to 5.8%. Every year is in `data/numbers_py.json` (`rank_destinations`, `rank_departures`).

| Calendar year | Passengers | City pairs flown |
|---|---:|---:|
| 2009 | 24,406,900 | 156 |
| 2010 | 26,790,315 | 154 |
| 2011 | 28,155,009 | 159 |
| 2012 | 29,608,992 | 161 |
| 2013 | 31,344,516 | 155 |
| 2014 | 33,133,088 | 154 |
| 2015 | 34,866,649 | 159 |
| 2016 | 37,616,753 | 175 |
| 2017 | 39,615,707 | 185 |
| 2018 | 41,575,313 | 191 |
| 2019 | 42,508,455 | 190 |
| 2020 | 9,302,204 | 192 |
| 2021 | 1,555,361 | 110 |
| 2022 | 19,078,758 | 142 |
| 2023 | 35,778,040 | 177 |
| 2024 | 41,357,825 | 191 |
| 2025 | 44,848,534 | 199 |

## What's here

| File | What |
|---|---|
| [`data/routes_12m.csv`](data/routes_12m.csv) | One row per city pair, the latest 12 months: Australian city, foreign city, country, the airport codes used to draw it, passengers both ways, arriving and leaving |
| [`data/routes_by_year.csv`](data/routes_by_year.csv) | Passengers by city pair (airport codes, `SYD-SIN`) and calendar year, 2009 to 2025, with the overseas city, country, Australian city and airport, which the rankings sum |
| [`data/chart_top.csv`](data/chart_top.csv), [`data/chart_years.csv`](data/chart_years.csv) | The two charts' data |
| [`data/numbers.json`](data/numbers.json), [`data/numbers_py.json`](data/numbers_py.json) | Every number on the page and in the video; the totals `01_routes.py` writes, which `02_project.mjs` reads |
| [`scripts/01_routes.py`](scripts/01_routes.py) | BITRE's workbook to the tables, with the city to airport codes (needs openpyxl) |
| [`scripts/02_project.mjs`](scripts/02_project.mjs) | The Plotlay example: routes from the table, the linked years, the Equal Earth map pictures with their two rankings (run against a Plotlay checkout) |
| [`checks/verify_numbers.py`](checks/verify_numbers.py) | Re-reads the workbook directly and compares every quoted number; its output is [`checks/numbers.txt`](checks/numbers.txt) |
| [`visuals/`](visuals) | The map pictures, the hand drawn version, two charts, the app and the video |

To rebuild: download `international_airline_activity_citypairs_2009tocurrent_0826.xlsx` from BITRE into `raw/citypairs.xlsx`, then `python3 scripts/01_routes.py raw/citypairs.xlsx data` and `python3 checks/verify_numbers.py raw/citypairs.xlsx data/numbers.json`.

## Method

- Passengers in and out are added for each Australian city, foreign city and month. The latest 12 months are September 2025 to August 2026; calendar years stop at 2025, the last full year.
- BITRE names cities, not airports. Each city is drawn at its main international airport (Tokyo at NRT, London at LHR, New York at JFK); the codes are in `01_routes.py`. Positions come from OurAirports.
- Each line is the great circle between the two airports, worked out in Plotlay (a slerp between the two points, about every 1.5 degrees), with its length in km.
- Colour and width are five classes of passengers: up to 50,000, 200,000, 500,000, 1,000,000 and over.
- The rankings sum each year's passengers by overseas city and by Australian city. Share is of all passengers that year; the change is in percentage points of share on the year before.

## Read it carefully

- Passengers on scheduled international flights only: no charters, no domestic legs. Each passenger counts once each way.
- City pairs are where passengers boarded and left the flight (uplift and discharge), not where their journey began or ended. Figures follow the flight number, so Sydney to London through Singapore on one flight number counts as Sydney to London, and a change of airline in Singapore counts as Sydney to Singapore. Hub cities carry many passengers going further.
- The great circle is the shortest way between the airports, not the path flown.
- 2009 to 2025 calendar years and the 12 months to August 2026 come from the file published with data to August 2026; BITRE revises recent months now and then.
