#!/usr/bin/env python3
"""
Convert absolute temperature data to anomalies (relative to 1951-1980 baseline).
"""

import json
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'src', 'data')
BASELINE_START = 1951
BASELINE_END = 1980


def calculate_anomalies(country_data):
    """Calculate anomalies for each country relative to 1951-1980 baseline."""
    anomalies = {}

    for country_id, years_data in country_data.items():
        # Calculate baseline average (1951-1980)
        baseline_temps = []
        for year in range(BASELINE_START, BASELINE_END + 1):
            year_str = str(year)
            if year_str in years_data:
                baseline_temps.append(years_data[year_str])

        if len(baseline_temps) < 15:  # Require at least 15 years of baseline data
            print(f"  {country_id}: Insufficient baseline data ({len(baseline_temps)} years), skipping")
            continue

        baseline_avg = sum(baseline_temps) / len(baseline_temps)

        # Calculate anomalies
        country_anomalies = {}
        for year_str, temp in years_data.items():
            anomaly = round(temp - baseline_avg, 2)
            country_anomalies[year_str] = anomaly

        anomalies[country_id] = country_anomalies

        # Print sample for verification
        sample_years = ['1880', '1950', '1970', '2020']
        samples = [f"{y}: {country_anomalies.get(y, 'N/A')}" for y in sample_years]
        print(f"  {country_id}: baseline={baseline_avg:.2f}°C, {', '.join(samples)}")

    return anomalies


def main():
    # Load current country data
    country_file = os.path.join(DATA_DIR, 'country_anomalies.json')
    with open(country_file, 'r') as f:
        country_data = json.load(f)

    print(f"Converting {len(country_data)} countries to anomalies...")
    print(f"Baseline period: {BASELINE_START}-{BASELINE_END}\n")

    # Convert to anomalies
    anomalies = calculate_anomalies(country_data)

    # Save converted data
    with open(country_file, 'w') as f:
        json.dump(anomalies, f)

    print(f"\nSaved {len(anomalies)} countries with anomaly data")

    # Verify a few countries
    print("\nVerification (should show negative values in early years, positive in recent):")
    for country in ['RUS', 'USA', 'BRA', 'AUS', 'JPN']:
        if country in anomalies:
            data = anomalies[country]
            early = data.get('1900', data.get('1910', 'N/A'))
            recent = data.get('2020', data.get('2019', 'N/A'))
            print(f"  {country}: 1900s={early}, 2020={recent}")


if __name__ == '__main__':
    main()
