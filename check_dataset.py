"""Recheck orlando_2024_hourly.csv against NOAA's raw files and print the totals.

Run:  python check_dataset.py      (standard library only, downloads about 13 MB)
"""
import csv, io, re, urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NOAA = "https://noaa-global-hourly-pds.s3.amazonaws.com/{}/72205012815.csv"  # Orlando International Airport
LOCAL = ZoneInfo("America/New_York")

# The limits
MAX_WIND_MS = 8        # Swedish AED drone study: no flights at 8 m/s (18 mph) or more, or in rain
MIN_VISIBILITY_MI = 3  # FAA, 14 CFR 107.51(c)
MIN_CEILING_FT = 700   # FAA, 14 CFR 107.51(d): 500 ft below cloud, plus a 200 ft flying height

def number(text, missing, scale=1.0):
    return None if not text or float(text) >= missing else float(text) / scale

def field(row, name, i):
    parts = (row.get(name) or "").split(",")
    return parts[i] if len(parts) > i else ""

def weather_codes(report):
    """Present-weather groups such as -RA or +TSRA, between the station name and the remarks."""
    body = re.split(r"\sRMK", report)[0]
    pattern = r"[-+]?(VC)?(MI|PR|BC|DR|BL|SH|TS|FZ)?((DZ|RA|SN|SG|IC|PL|GR|GS|UP|BR|FG|FU|VA|DU|SA|HZ|PY|SQ|FC)+)?"
    return [w for w in body.split() if w not in "-+" and re.fullmatch(pattern, w)]

hours = {}
for year in (2024, 2025):  # the last hours of Dec 31 local time sit in the 2025 file
    with urllib.request.urlopen(NOAA.format(year), timeout=120) as r:
        for row in csv.DictReader(io.TextIOWrapper(r, "utf-8")):
            if row["REPORT_TYPE"].strip() != "FM-15":  # routine hourly reports only
                continue
            utc = datetime.fromisoformat(row["DATE"]).replace(tzinfo=timezone.utc)
            local = utc.astimezone(LOCAL)
            if local.year != 2024:
                continue
            key = utc.strftime("%Y-%m-%d %H")
            if key in hours and hours[key]["utc"].minute == 53:  # keep the scheduled :53 report
                continue
            report = re.search(r"KMCO\s+(.*)", row["REM"] or "")
            codes = weather_codes(report[1]) if report else []
            wind = number(field(row, "WND", 3), 9999, 10)
            sight = number(field(row, "VIS", 0), 999999, 1609.344)
            ceiling = number(field(row, "CIG", 0), 99999, 0.3048)
            hours[key] = {"utc": utc, "local": local, "rules": {
                "rain": any(re.search("RA|DZ|UP", c) for c in codes),
                "wind": wind is not None and wind >= MAX_WIND_MS,
                "cloud": ceiling is not None and round(ceiling, -2) < MIN_CEILING_FT,
                "visibility": sight is not None and sight < MIN_VISIBILITY_MI - 0.01,
                "storm": any("TS" in c for c in codes)},
                "usable": None not in (wind, sight, ceiling)}

good = [h for h in hours.values() if h["usable"]]
home = [h for h in good if any(h["rules"].values())]
print(f"{len(good):,} usable hours, {len(home)} stay home, {100 * (1 - len(home) / len(good)):.1f}% good to fly")
print("Hours each rule applied:", dict(Counter(k for h in home for k, v in h["rules"].items() if v).most_common()))

published = Path(__file__).with_name("orlando_2024_hourly.csv")
if published.exists():
    rows = {r["time_utc"]: r for r in csv.DictReader(published.open()) if r["usable"] == "yes"}
    same = sum(rows.get(h["utc"].strftime("%Y-%m-%d %H:%M"), {}).get("stays_home") == ("yes" if any(h["rules"].values()) else "no") for h in good)
    print(f"{same:,} of {len(rows):,} published rows match this rebuild")
