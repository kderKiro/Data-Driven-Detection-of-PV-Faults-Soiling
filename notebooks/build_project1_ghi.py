"""Build Project 1 daily GHI forecasting data from NASA POWER."""

from __future__ import annotations

import csv
import json
import math
import time
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


SITES = {
    "Alger": ("North", 36.7538, 3.0588),
    "Oran": ("North", 35.6971, -0.6308),
    "Annaba": ("North", 36.9000, 7.7667),
    "Bejaia": ("North", 36.7509, 5.0567),
    "Constantine": ("North", 36.3650, 6.6147),
    "Chlef": ("North", 36.1653, 1.3345),
    "Tlemcen": ("North", 34.8888, -1.3160),
    "Skikda": ("North", 36.8762, 6.9092),
    "Adrar": ("Sahara", 27.8743, -0.2939),
    "Tamanrasset": ("Sahara", 22.7850, 5.5228),
    "Ghardaia": ("Sahara", 32.4909, 3.6735),
    "Bechar": ("Sahara", 31.6167, -2.2167),
    "Ouargla": ("Sahara", 31.9520, 5.3250),
    "El Oued": ("Sahara", 33.3683, 6.8674),
    "Illizi": ("Sahara", 26.5050, 8.4800),
    "Djanet": ("Sahara", 24.5550, 9.4840),
    "Batna": ("Highlands", 35.5550, 6.1741),
    "Setif": ("Highlands", 36.1898, 5.4108),
    "Djelfa": ("Highlands", 34.6704, 3.2500),
    "Medea": ("Highlands", 36.2675, 2.7500),
    "Laghouat": ("Highlands", 33.8000, 2.8650),
}

API_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
API_START = date(2014, 12, 29)
API_END = date(2024, 12, 31)
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "data" / "project1_ghi"
CSV_COLUMNS = [
    "date",
    "site",
    "region",
    "ghi_j",
    "ghi_lag_1",
    "ghi_lag_2",
    "day_of_year_sin",
    "day_of_year_cos",
    "cible",
]


def fetch_daily_ghi(site: str, latitude: float, longitude: float) -> dict[date, float]:
    params = urlencode(
        {
            "parameters": "ALLSKY_SFC_SW_DWN",
            "community": "RE",
            "longitude": longitude,
            "latitude": latitude,
            "start": API_START.strftime("%Y%m%d"),
            "end": API_END.strftime("%Y%m%d"),
            "format": "JSON",
        }
    )
    request = Request(
        f"{API_URL}?{params}",
        headers={"User-Agent": "PV-GHI-forecasting-notebook/1.0"},
    )
    with urlopen(request, timeout=60) as response:
        payload = json.load(response)

    values = payload["properties"]["parameter"]["ALLSKY_SFC_SW_DWN"]
    daily = {}
    for day, value in values.items():
        if value == payload["header"]["fill_value"]:
            raise ValueError(f"NASA POWER returned a fill value for {site} on {day}")
        daily[date.fromisoformat(f"{day[:4]}-{day[4:6]}-{day[6:8]}")] = float(value)

    expected_days = (API_END - API_START).days + 1
    if len(daily) != expected_days:
        raise ValueError(
            f"Expected {expected_days} daily values for {site}, received {len(daily)}"
        )
    print(f"Downloaded {site}: {len(daily)} daily values")
    return daily


def build_rows(site: str, region: str, daily: dict[date, float]) -> list[dict[str, object]]:
    rows = []
    day = API_START + timedelta(days=2)
    last_feature_day = API_END - timedelta(days=1)
    while day <= last_feature_day:
        doy = day.timetuple().tm_yday
        angle = 2 * math.pi * (doy - 1) / 365.2425
        rows.append(
            {
                "date": day.isoformat(),
                "site": site,
                "region": region,
                "ghi_j": daily[day],
                "ghi_lag_1": daily[day - timedelta(days=1)],
                "ghi_lag_2": daily[day - timedelta(days=2)],
                "day_of_year_sin": math.sin(angle),
                "day_of_year_cos": math.cos(angle),
                "cible": daily[day + timedelta(days=1)],
            }
        )
        day += timedelta(days=1)
    return rows


def write_rows(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    all_rows = []
    for site, (region, latitude, longitude) in SITES.items():
        daily = fetch_daily_ghi(site, latitude, longitude)
        all_rows.extend(build_rows(site, region, daily))
        time.sleep(0.15)

    all_rows = [
        row for row in all_rows if "2015-01-03" <= row["date"] <= "2024-12-30"
    ]
    all_rows.sort(key=lambda row: (row["date"], row["site"]))
    train = [row for row in all_rows if row["date"] < "2020-12-31"]
    val = [row for row in all_rows if "2020-12-31" <= row["date"] < "2022-12-31"]
    test = [row for row in all_rows if "2022-12-31" <= row["date"] < "2024-12-31"]

    write_rows(OUTPUT_DIR / "train.csv", train)
    write_rows(OUTPUT_DIR / "val.csv", val)
    write_rows(OUTPUT_DIR / "test.csv", test)

    metadata = {
        "source": "NASA POWER Daily API",
        "api_url": API_URL,
        "parameter": "ALLSKY_SFC_SW_DWN",
        "units": "kWh/m^2/day",
        "time_standard": "Local Solar Time (NASA POWER)",
        "api_data_period": [API_START.isoformat(), API_END.isoformat()],
        "target_definition": "cible is the next day's GHI; each row is dated day J and ghi_j is day J GHI.",
        "features": [
            "ghi_j",
            "ghi_lag_1",
            "ghi_lag_2",
            "day_of_year_sin",
            "day_of_year_cos",
        ],
        "split": {
            "train_row_dates": "2015-01-03 through 2020-12-30",
            "validation_row_dates": "2020-12-31 through 2022-12-30",
            "test_row_dates": "2022-12-31 through 2024-12-30",
            "note": "The one-day lead means these row-date ranges predict targets through 2020-12-31, 2022-12-31, and 2024-12-31, respectively.",
        },
        "sites": {
            site: {
                "region": region,
                "latitude": latitude,
                "longitude": longitude,
            }
            for site, (region, latitude, longitude) in SITES.items()
        },
        "row_counts": {"train": len(train), "validation": len(val), "test": len(test)},
    }
    (OUTPUT_DIR / "metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    print(f"Wrote Project 1 GHI data to {OUTPUT_DIR}")
    print(f"Rows: train={len(train)}, validation={len(val)}, test={len(test)}")


if __name__ == "__main__":
    main()
