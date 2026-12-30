# Could an AED drone fly in Orlando? Hourly weather, 2024

One row for each hour of 2024 at Orlando International Airport, with the weather and whether a made-up AED drone could have flown. No such program is being described: the weather is real and the drone is not.

**Result:** 7,948 of 8,736 hours (91.0%) were good to fly. Rain applied in 411 hours, wind in 264, thunderstorms in 137, low clouds in 105 and poor visibility in 92. An hour can count under more than one reason.

## Files

| File | What it is |
|---|---|
| `orlando_2024_hourly.csv` | The data, 8,750 rows |
| `simulation.html` | The animation. Download it and open it in a browser to play or scrub through it |
| `check_dataset.py` | Downloads NOAA's raw files, applies the limits again and compares every row |

## Limits

| Stays home when | Source |
|---|---|
| Raining or drizzling | [Swedish AED drone study](https://academic.oup.com/eurheartj/article/43/15/1478/6358076), Eur Heart J 2022;43:1478 |
| Wind is 8 m/s (18 mph) or more | Same study |
| Visibility is under 3 miles | [FAA rule, 14 CFR 107.51](https://www.law.cornell.edu/cfr/text/14/107.51) |
| Cloud ceiling is under 700 ft | Same rule: stay 500 ft below clouds, plus a 200 ft flying height [reported for Duke's drones](https://corporate.dukehealth.org/news/drones-now-deliver-aeds-during-real-911-calls-first-its-kind-us-study) |
| Thunderstorm | Added by the author as common sense |

## How much the limits matter

| Change | Good to fly |
|---|---|
| As published here | 91.0% |
| Gusts count as wind (wind then leads, with 920 hours) | 84.2% |
| Wind limit of 27 mph, the DJI Matrice 350 rating | 93.3% |
| Rain allowed | 94.2% |
| Any cloud layer under 700 ft counts, not only a broken or overcast one | 90.2% |
| Same limits in 2021, 2022 and 2023 | 90.7%, 89.8%, 91.2% |

## Good to know

- Each row is one reading, usually at 53 minutes past the hour. Weather between readings is missed.
- 34 hours have no report and 14 more lack a wind, visibility or ceiling value (`usable` = no). Neither is counted.
- Wind is measured near the ground at the airport. It is usually stronger at 200 ft.
- An empty `ceiling_ft` means no ceiling was reported. Empty `gust_mph` means no gusts.
- A real drone near this airport would also need airspace approval, which is not modeled.

## Columns

`time_utc`, `time_local`, `wind_mph`, `gust_mph`, `wind_from_deg`, `visibility_miles`, `ceiling_ft`, `raining`, `thunderstorm`: the reading. `rain_rule`, `wind_rule`, `cloud_rule`, `visibility_rule`, `storm_rule`: yes if that limit was broken. `stays_home`: yes if any was. `raw_report`: the original airport report.

In a few reports during Hurricane Milton the wind in `raw_report` is garbled, so wind comes from NOAA's coded value.

## Source

NOAA Global Hourly (Integrated Surface Database), station 72205012815, from the [NOAA open data bucket](https://noaa-global-hourly-pds.s3.amazonaws.com/2024/72205012815.csv).

The simulation and scripts were built with Claude.
