"""Build a public catalog from a local Colliers download manifest.

The published Atlas contains report metadata and public source-page links only.
Downloaded PDFs remain outside the repository and are never copied into the site.
"""
from __future__ import annotations

import csv
import json
import os
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(os.environ.get("COLLIERS_REPORTS_DIR", r"C:\Users\Adonis\Desktop\collierreport\research_downloads")) / "manifest.csv"
OUT = ROOT / "public" / "data" / "catalog.json"

CITY_COORDS = {
    "atlanta": (33.749, -84.388), "austin": (30.267, -97.743), "boston": (42.361, -71.058),
    "charleston-sc": (32.777, -79.931), "charlotte": (35.227, -80.843), "chicago": (41.878, -87.630),
    "cincinnati": (39.103, -84.512), "cleveland": (41.499, -81.694), "columbus": (39.961, -82.999),
    "dallas": (32.777, -96.797), "denver": (39.739, -104.990), "detroit-ann-arbor": (42.331, -83.046),
    "houston": (29.760, -95.370), "indianapolis": (39.768, -86.158), "jacksonville": (30.332, -81.656),
    "kansas-city": (39.099, -94.578), "las-vegas": (36.170, -115.140), "los-angeles": (34.052, -118.244),
    "miami": (25.762, -80.192), "minneapolis-st-paul": (44.977, -93.265), "nashville": (36.163, -86.782),
    "new-york": (40.713, -74.006), "norfolk": (36.851, -76.286), "orlando": (28.538, -81.379),
    "philadelphia": (39.952, -75.165), "phoenix": (33.448, -112.074), "pittsburgh": (40.441, -79.996),
    "reno": (39.529, -119.814), "san-antonio": (29.425, -98.494), "san-diego": (32.716, -117.161),
    "san-francisco": (37.775, -122.419), "seattle": (47.606, -122.332), "st-louis": (38.627, -90.199),
    "tampa": (27.951, -82.458), "washington-dc": (38.907, -77.037), "west-michigan": (42.963, -85.668),
}
US_CENTROID = (39.8283, -98.5795)
GLOBAL = (0.0, 0.0)

def title_case_slug(value: str) -> str:
    return re.sub(r"\b([a-z])", lambda m: m.group(1).upper(), value.replace("-", " "))

def market_from_url(url: str) -> str:
    parts = [part for part in urlparse(url).path.split("/") if part]
    try:
        return parts[parts.index("research") + 1]
    except (ValueError, IndexError):
        return "united-states"

def period(title: str, url: str) -> str:
    text = f"{title} {url.replace('-', ' ')}"
    patterns = (r"(?:q|quarter)[ -]?([1-4]).{0,20}?(20\d{2})", r"(20\d{2}).{0,20}?(?:q|quarter)[ -]?([1-4])")
    for pattern in patterns:
        match = re.search(pattern, text, re.I)
        if match:
            first, second = match.groups()
            return f"{second}-Q{first}" if first in "1234" else f"{first}-Q{second}"
    year = re.search(r"\b(20\d{2})\b", text)
    return year.group(1) if year else ""

def property_types(title: str) -> list[str]:
    text = title.lower()
    matches = []
    rules = (("industrial", "Industrial and Logistics"), ("logistics", "Industrial and Logistics"),
             ("office", "Office"), ("retail", "Retail"), ("multifamily", "Multifamily"),
             ("apartment", "Multifamily"), ("hotel", "Hotel"), ("hospitality", "Hotel"),
             ("healthcare", "Healthcare"), ("life science", "Life Sciences"), ("data center", "Data Center"),
             ("land", "Land"), ("capital markets", "Capital Markets"))
    for token, label in rules:
        if token in text and label not in matches:
            matches.append(label)
    return matches or ["Mixed property"]

def scope(slug: str, title: str) -> tuple[str, str, tuple[float, float]]:
    if any(token in slug for token in ("global", "emea", "apac", "canada", "europe")):
        return "Global / Multi-region", "Global", GLOBAL
    coordinate = CITY_COORDS.get(slug, US_CENTROID)
    return "Americas", "United States", coordinate

rows = []
with SOURCE.open(encoding="utf-8-sig", newline="") as handle:
    for index, row in enumerate(csv.DictReader(handle)):
        if row.get("status") != "ok" or not row.get("filename"):
            continue
        slug = market_from_url(row["click_uri"])
        region, country, (lat, lng) = scope(slug, row["title"])
        rows.append({
            "id": row.get("z95xid") or str(index), "title": row["title"].strip(), "date": "",
            "period": period(row["title"], row["click_uri"]), "region": region, "country": country,
            "market": title_case_slug(slug), "propertyTypes": property_types(row["title"]),
            "summary": "Colliers research report. Open the original source for complete methodology and report detail.",
            "detailUrl": row["click_uri"], "pdfUrl": row["click_uri"],
            "localPdf": Path(row["filename"]).name, "lat": lat, "lng": lng,
        })

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps({"reports": rows, "meta": {
    "reportCount": len(rows), "markets": len({row["market"] for row in rows}),
    "countries": len({row["country"] for row in rows}), "periods": sorted({row["period"] for row in rows if row["period"]}),
}}, ensure_ascii=False), encoding="utf-8")
print(f"Wrote {len(rows)} reports. Property types: {dict(Counter(item for row in rows for item in row['propertyTypes']))}")
