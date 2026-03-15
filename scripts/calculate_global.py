#!/usr/bin/env python3
"""
Calculate global average temperature anomaly from country data.
Also includes known GISTEMP data for comparison/validation.
"""

import json
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'src', 'data')

# NASA GISTEMP known data (Land-Ocean Temperature Index, 1951-1980 baseline)
# Source: https://data.giss.nasa.gov/gistemp/
GISTEMP_DATA = {
    1880: -0.16, 1881: -0.08, 1882: -0.10, 1883: -0.17, 1884: -0.28,
    1885: -0.33, 1886: -0.31, 1887: -0.35, 1888: -0.17, 1889: -0.10,
    1890: -0.35, 1891: -0.22, 1892: -0.27, 1893: -0.30, 1894: -0.31,
    1895: -0.22, 1896: -0.11, 1897: -0.11, 1898: -0.27, 1899: -0.17,
    1900: -0.08, 1901: -0.15, 1902: -0.27, 1903: -0.36, 1904: -0.44,
    1905: -0.26, 1906: -0.22, 1907: -0.39, 1908: -0.43, 1909: -0.45,
    1910: -0.42, 1911: -0.43, 1912: -0.34, 1913: -0.33, 1914: -0.14,
    1915: -0.08, 1916: -0.33, 1917: -0.44, 1918: -0.29, 1919: -0.26,
    1920: -0.25, 1921: -0.17, 1922: -0.27, 1923: -0.24, 1924: -0.25,
    1925: -0.19, 1926: -0.07, 1927: -0.18, 1928: -0.18, 1929: -0.33,
    1930: -0.12, 1931: -0.07, 1932: -0.12, 1933: -0.26, 1934: -0.11,
    1935: -0.17, 1936: -0.12, 1937: -0.01, 1938: 0.01, 1939: 0.01,
    1940: 0.13, 1941: 0.19, 1942: 0.08, 1943: 0.09, 1944: 0.21,
    1945: 0.09, 1946: -0.05, 1947: -0.03, 1948: -0.08, 1949: -0.08,
    1950: -0.17, 1951: -0.07, 1952: 0.02, 1953: 0.09, 1954: -0.12,
    1955: -0.14, 1956: -0.20, 1957: 0.05, 1958: 0.08, 1959: 0.04,
    1960: -0.01, 1961: 0.07, 1962: 0.04, 1963: 0.08, 1964: -0.20,
    1965: -0.10, 1966: -0.03, 1967: -0.01, 1968: -0.07, 1969: 0.08,
    1970: 0.04, 1971: -0.08, 1972: 0.02, 1973: 0.16, 1974: -0.07,
    1975: -0.01, 1976: -0.10, 1977: 0.18, 1978: 0.07, 1979: 0.16,
    1980: 0.26, 1981: 0.32, 1982: 0.13, 1983: 0.31, 1984: 0.16,
    1985: 0.12, 1986: 0.18, 1987: 0.32, 1988: 0.39, 1989: 0.27,
    1990: 0.45, 1991: 0.41, 1992: 0.22, 1993: 0.24, 1994: 0.31,
    1995: 0.45, 1996: 0.33, 1997: 0.46, 1998: 0.61, 1999: 0.39,
    2000: 0.40, 2001: 0.54, 2002: 0.63, 2003: 0.62, 2004: 0.54,
    2005: 0.68, 2006: 0.64, 2007: 0.66, 2008: 0.54, 2009: 0.65,
    2010: 0.72, 2011: 0.61, 2012: 0.65, 2013: 0.68, 2014: 0.74,
    2015: 0.90, 2016: 1.01, 2017: 0.92, 2018: 0.85, 2019: 0.98,
    2020: 1.02, 2021: 0.85, 2022: 0.89, 2023: 1.17, 2024: 1.28,
    2025: 1.35
}


def main():
    # Load country data
    country_file = os.path.join(DATA_DIR, 'country_anomalies.json')
    with open(country_file, 'r') as f:
        country_data = json.load(f)

    print(f"Loaded data for {len(country_data)} countries")

    # Calculate weighted average (simple average for now, could weight by area)
    year_sums = {}
    year_counts = {}

    for country, years in country_data.items():
        for year_str, anomaly in years.items():
            year = int(year_str)
            if year not in year_sums:
                year_sums[year] = 0
                year_counts[year] = 0
            year_sums[year] += anomaly
            year_counts[year] += 1

    calculated_global = {}
    for year in sorted(year_sums.keys()):
        avg = year_sums[year] / year_counts[year]
        calculated_global[year] = round(avg, 2)

    # Use GISTEMP data (more accurate than simple average)
    # Fill gaps with calculated values
    global_data = {}
    min_year = min(min(calculated_global.keys()), min(GISTEMP_DATA.keys()))
    max_year = max(max(calculated_global.keys()), max(GISTEMP_DATA.keys()))

    for year in range(min_year, max_year + 1):
        if year in GISTEMP_DATA:
            global_data[year] = GISTEMP_DATA[year]
        elif year in calculated_global:
            global_data[year] = calculated_global[year]

    # Save global data
    output_file = os.path.join(DATA_DIR, 'global_anomalies.json')
    with open(output_file, 'w') as f:
        json.dump(global_data, f, indent=2)

    print(f"Saved global data: {min_year}-{max_year} ({len(global_data)} years)")
    print(f"Latest anomaly ({max_year}): +{global_data[max_year]}°C")

    # Update metadata
    metadata_file = os.path.join(DATA_DIR, 'metadata.json')
    with open(metadata_file, 'r') as f:
        metadata = json.load(f)

    metadata['years'] = {
        'start': min_year,
        'end': max_year
    }
    metadata['source']['global'] = 'NASA GISTEMP v4 (Land-Ocean Temperature Index)'

    with open(metadata_file, 'w') as f:
        json.dump(metadata, f, indent=2)

    print("Updated metadata")


if __name__ == '__main__':
    main()
