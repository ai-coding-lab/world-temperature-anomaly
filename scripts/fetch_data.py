#!/usr/bin/env python3
"""
Fetch and process temperature anomaly data from NASA GISTEMP and Berkeley Earth.
Converts to JSON format for the web application.
"""

import json
import urllib.request
import csv
import io
import os
from collections import defaultdict

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'src', 'data')

# NASA GISTEMP global temperature anomaly data URL
GISTEMP_GLOBAL_URL = "https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv"

# Berkeley Earth country data from compgeolab repository
BERKELEY_COUNTRY_BASE_URL = "https://raw.githubusercontent.com/compgeolab/temperature-data/main/data/processed"

# List of countries with data available
COUNTRIES = [
    "Afghanistan", "Albania", "Algeria", "Angola", "Argentina", "Armenia",
    "Australia", "Austria", "Azerbaijan", "Bangladesh", "Belarus", "Belgium",
    "Benin", "Bolivia", "Bosnia And Herzegovina", "Botswana", "Brazil",
    "Bulgaria", "Burkina Faso", "Burma", "Burundi", "Cambodia", "Cameroon",
    "Canada", "Central African Republic", "Chad", "Chile", "China", "Colombia",
    "Congo (Democratic Republic Of The)", "Congo", "Costa Rica", "Croatia",
    "Cuba", "Cyprus", "Czechia", "Denmark", "Dominican Republic", "Ecuador",
    "Egypt", "El Salvador", "Equatorial Guinea", "Eritrea", "Estonia",
    "Ethiopia", "Fiji", "Finland", "France", "Gabon", "Gambia", "Georgia",
    "Germany", "Ghana", "Greece", "Guatemala", "Guinea", "Guyana", "Haiti",
    "Honduras", "Hungary", "Iceland", "India", "Indonesia", "Iran", "Iraq",
    "Ireland", "Israel", "Italy", "Ivory Coast", "Jamaica", "Japan", "Jordan",
    "Kazakhstan", "Kenya", "Kuwait", "Kyrgyzstan", "Laos", "Latvia", "Lebanon",
    "Lesotho", "Liberia", "Libya", "Lithuania", "Luxembourg", "Madagascar",
    "Malawi", "Malaysia", "Mali", "Mauritania", "Mexico", "Moldova", "Mongolia",
    "Montenegro", "Morocco", "Mozambique", "Namibia", "Nepal", "Netherlands",
    "New Zealand", "Nicaragua", "Niger", "Nigeria", "North Korea", "North Macedonia",
    "Norway", "Oman", "Pakistan", "Panama", "Papua New Guinea", "Paraguay",
    "Peru", "Philippines", "Poland", "Portugal", "Qatar", "Romania", "Russia",
    "Rwanda", "Saudi Arabia", "Senegal", "Serbia", "Sierra Leone", "Slovakia",
    "Slovenia", "Somalia", "South Africa", "South Korea", "South Sudan", "Spain",
    "Sri Lanka", "Sudan", "Suriname", "Sweden", "Switzerland", "Syria",
    "Taiwan", "Tajikistan", "Tanzania", "Thailand", "Togo", "Trinidad And Tobago",
    "Tunisia", "Turkey", "Turkmenistan", "Uganda", "Ukraine", "United Arab Emirates",
    "United Kingdom", "United States", "Uruguay", "Uzbekistan", "Venezuela",
    "Vietnam", "Yemen", "Zambia", "Zimbabwe"
]

# ISO 3166-1 alpha-3 country code mapping
COUNTRY_TO_ISO3 = {
    "Afghanistan": "AFG", "Albania": "ALB", "Algeria": "DZA", "Angola": "AGO",
    "Argentina": "ARG", "Armenia": "ARM", "Australia": "AUS", "Austria": "AUT",
    "Azerbaijan": "AZE", "Bangladesh": "BGD", "Belarus": "BLR", "Belgium": "BEL",
    "Benin": "BEN", "Bolivia": "BOL", "Bosnia And Herzegovina": "BIH",
    "Botswana": "BWA", "Brazil": "BRA", "Bulgaria": "BGR", "Burkina Faso": "BFA",
    "Burma": "MMR", "Burundi": "BDI", "Cambodia": "KHM", "Cameroon": "CMR",
    "Canada": "CAN", "Central African Republic": "CAF", "Chad": "TCD",
    "Chile": "CHL", "China": "CHN", "Colombia": "COL",
    "Congo (Democratic Republic Of The)": "COD", "Congo": "COG",
    "Costa Rica": "CRI", "Croatia": "HRV", "Cuba": "CUB", "Cyprus": "CYP",
    "Czechia": "CZE", "Denmark": "DNK", "Dominican Republic": "DOM",
    "Ecuador": "ECU", "Egypt": "EGY", "El Salvador": "SLV",
    "Equatorial Guinea": "GNQ", "Eritrea": "ERI", "Estonia": "EST",
    "Ethiopia": "ETH", "Fiji": "FJI", "Finland": "FIN", "France": "FRA",
    "Gabon": "GAB", "Gambia": "GMB", "Georgia": "GEO", "Germany": "DEU",
    "Ghana": "GHA", "Greece": "GRC", "Guatemala": "GTM", "Guinea": "GIN",
    "Guyana": "GUY", "Haiti": "HTI", "Honduras": "HND", "Hungary": "HUN",
    "Iceland": "ISL", "India": "IND", "Indonesia": "IDN", "Iran": "IRN",
    "Iraq": "IRQ", "Ireland": "IRL", "Israel": "ISR", "Italy": "ITA",
    "Ivory Coast": "CIV", "Jamaica": "JAM", "Japan": "JPN", "Jordan": "JOR",
    "Kazakhstan": "KAZ", "Kenya": "KEN", "Kuwait": "KWT", "Kyrgyzstan": "KGZ",
    "Laos": "LAO", "Latvia": "LVA", "Lebanon": "LBN", "Lesotho": "LSO",
    "Liberia": "LBR", "Libya": "LBY", "Lithuania": "LTU", "Luxembourg": "LUX",
    "Madagascar": "MDG", "Malawi": "MWI", "Malaysia": "MYS", "Mali": "MLI",
    "Mauritania": "MRT", "Mexico": "MEX", "Moldova": "MDA", "Mongolia": "MNG",
    "Montenegro": "MNE", "Morocco": "MAR", "Mozambique": "MOZ", "Namibia": "NAM",
    "Nepal": "NPL", "Netherlands": "NLD", "New Zealand": "NZL",
    "Nicaragua": "NIC", "Niger": "NER", "Nigeria": "NGA", "North Korea": "PRK",
    "North Macedonia": "MKD", "Norway": "NOR", "Oman": "OMN", "Pakistan": "PAK",
    "Panama": "PAN", "Papua New Guinea": "PNG", "Paraguay": "PRY", "Peru": "PER",
    "Philippines": "PHL", "Poland": "POL", "Portugal": "PRT", "Qatar": "QAT",
    "Romania": "ROU", "Russia": "RUS", "Rwanda": "RWA", "Saudi Arabia": "SAU",
    "Senegal": "SEN", "Serbia": "SRB", "Sierra Leone": "SLE", "Slovakia": "SVK",
    "Slovenia": "SVN", "Somalia": "SOM", "South Africa": "ZAF",
    "South Korea": "KOR", "South Sudan": "SSD", "Spain": "ESP",
    "Sri Lanka": "LKA", "Sudan": "SDN", "Suriname": "SUR", "Sweden": "SWE",
    "Switzerland": "CHE", "Syria": "SYR", "Taiwan": "TWN", "Tajikistan": "TJK",
    "Tanzania": "TZA", "Thailand": "THA", "Togo": "TGO",
    "Trinidad And Tobago": "TTO", "Tunisia": "TUN", "Turkey": "TUR",
    "Turkmenistan": "TKM", "Uganda": "UGA", "Ukraine": "UKR",
    "United Arab Emirates": "ARE", "United Kingdom": "GBR",
    "United States": "USA", "Uruguay": "URY", "Uzbekistan": "UZB",
    "Venezuela": "VEN", "Vietnam": "VNM", "Yemen": "YEM", "Zambia": "ZMB",
    "Zimbabwe": "ZWE"
}


def fetch_url(url):
    """Fetch content from URL."""
    print(f"Fetching: {url}")
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=30) as response:
            return response.read().decode('utf-8')
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None


def parse_gistemp_global(csv_content):
    """Parse NASA GISTEMP global temperature anomaly CSV."""
    data = {}
    lines = csv_content.strip().split('\n')

    # Skip header lines (first line is title, second is column headers)
    reader = csv.reader(lines[1:])
    header = next(reader)

    for row in reader:
        if len(row) < 14:
            continue
        try:
            year = int(row[0])
            # J-D column (index 13) is January-December annual average
            annual_avg = row[13].strip()
            if annual_avg and annual_avg != '***':
                data[year] = float(annual_avg)
        except (ValueError, IndexError):
            continue

    return data


def fetch_country_data(country_name):
    """Fetch temperature data for a single country from Berkeley Earth/compgeolab."""
    # Convert country name to filename format
    filename = country_name.lower().replace(' ', '-').replace('(', '').replace(')', '')
    url = f"{BERKELEY_COUNTRY_BASE_URL}/{filename}.csv"

    content = fetch_url(url)
    if not content:
        return None

    # Parse CSV: year, month, decimal_year, temperature, uncertainty
    data = defaultdict(list)
    lines = content.strip().split('\n')
    reader = csv.reader(lines[1:])  # Skip header

    for row in reader:
        try:
            year = int(row[0])
            temp = float(row[3])
            data[year].append(temp)
        except (ValueError, IndexError):
            continue

    # Calculate annual averages
    annual_data = {}
    for year, temps in data.items():
        if len(temps) >= 6:  # Require at least 6 months of data
            annual_data[year] = round(sum(temps) / len(temps), 2)

    return annual_data


def calculate_anomalies(data, baseline_start=1951, baseline_end=1980):
    """Calculate anomalies relative to baseline period."""
    # Calculate baseline average
    baseline_temps = [data[y] for y in range(baseline_start, baseline_end + 1) if y in data]
    if not baseline_temps:
        return data  # Return as-is if no baseline data

    baseline_avg = sum(baseline_temps) / len(baseline_temps)

    # Calculate anomalies
    anomalies = {}
    for year, temp in data.items():
        anomalies[year] = round(temp - baseline_avg, 2)

    return anomalies


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 1. Fetch NASA GISTEMP global data
    print("\n=== Fetching NASA GISTEMP Global Data ===")
    gistemp_content = fetch_url(GISTEMP_GLOBAL_URL)
    global_anomalies = {}
    if gistemp_content:
        global_anomalies = parse_gistemp_global(gistemp_content)
        print(f"Parsed {len(global_anomalies)} years of global data")

    # Save global data
    global_data_path = os.path.join(OUTPUT_DIR, 'global_anomalies.json')
    with open(global_data_path, 'w') as f:
        json.dump(global_anomalies, f, indent=2)
    print(f"Saved global data to {global_data_path}")

    # 2. Fetch country data
    print("\n=== Fetching Country Data ===")
    country_anomalies = {}

    for country in COUNTRIES:
        iso3 = COUNTRY_TO_ISO3.get(country)
        if not iso3:
            print(f"No ISO3 code for {country}, skipping")
            continue

        data = fetch_country_data(country)
        if data:
            # Berkeley Earth data is already anomalies from their baseline
            # We'll use it as-is (baseline ~1951-1980)
            country_anomalies[iso3] = data
            print(f"  {country} ({iso3}): {len(data)} years")
        else:
            print(f"  {country} ({iso3}): No data")

    # Save country data
    country_data_path = os.path.join(OUTPUT_DIR, 'country_anomalies.json')
    with open(country_data_path, 'w') as f:
        json.dump(country_anomalies, f)
    print(f"\nSaved country data to {country_data_path}")
    print(f"Total countries with data: {len(country_anomalies)}")

    # 3. Create metadata
    years = sorted(set(global_anomalies.keys()))
    metadata = {
        "source": {
            "global": "NASA GISTEMP v4 (GLB.Ts+dSST)",
            "country": "Berkeley Earth via compgeolab/temperature-data"
        },
        "baseline": "1951-1980",
        "years": {
            "start": min(years) if years else 1880,
            "end": max(years) if years else 2024
        },
        "countries": len(country_anomalies)
    }

    metadata_path = os.path.join(OUTPUT_DIR, 'metadata.json')
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    print(f"Saved metadata to {metadata_path}")

    print("\n=== Data fetch complete ===")


if __name__ == '__main__':
    main()
