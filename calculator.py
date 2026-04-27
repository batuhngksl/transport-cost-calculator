"""
Transport Cost Calculator
=========================
Road freight cost estimator for cross-border raw material logistics.
Originally built for DRI shipments on the Turkey–Iran corridor.

Usage:
    python calculator.py --distance-one-way 1470 --capacity 24
    python calculator.py --help
"""

import argparse


# ── Default parameters (from real operational data) ──────────────────────────

DEFAULTS = {
    "distance_one_way_km": 1470,       # km, one-way route distance
    "truck_capacity_tons": 24,         # tons, full truck load
    "fuel_consumption_full": 3.0,      # km per liter (full truck)
    "fuel_consumption_empty": 4.5,     # km per liter (empty return)
    "fuel_price_try": 60.0,            # TRY per liter (Turkey)
    "fuel_price_iran": 2.0,            # TRY per liter (Iran — subsidized)
    "iran_distance_km": 505,           # km within Iran
    "turkey_distance_km": 965,         # km within Turkey
    "insurance_monthly_try": 20000,    # TRY/month (full truck coverage)
    "trips_per_month": 2,              # round trips per month
    "tire_cost_annual_try": 420000,    # TRY/year
    "annual_km": 120000,               # estimated annual km
    "maintenance_annual_try": 100000,  # TRY/year total maintenance
    "maintenance_overhaul_try": 40000, # TRY additional for major overhaul
    "driver_cost_monthly_try": 150000, # TRY/month for 2 round trips
    "hgs_tolls_try": 520,             # TRY per round trip
}


def calculate_fuel_cost(params: dict) -> float:
    """Calculate round-trip fuel cost (Turkey + Iran legs separately)."""
    d_tr = params["turkey_distance_km"]
    d_ir = params["iran_distance_km"]
    full = params["fuel_consumption_full"]
    empty = params["fuel_consumption_empty"]
    p_tr = params["fuel_price_try"]
    p_ir = params["fuel_price_iran"]

    # Outbound: full truck — Turkey leg + Iran leg
    outbound_tr = (d_tr / full) * p_tr
    outbound_ir = (d_ir / full) * p_ir

    # Return: empty truck — Iran leg + Turkey leg
    return_ir = (d_ir / empty) * p_ir
    return_tr = (d_tr / empty) * p_tr

    return outbound_tr + outbound_ir + return_ir + return_tr


def calculate_insurance(params: dict) -> float:
    """Prorated insurance cost per trip."""
    return params["insurance_monthly_try"] / params["trips_per_month"]


def calculate_tires(params: dict) -> float:
    """Prorated tire cost per round trip."""
    round_trip_km = params["distance_one_way_km"] * 2
    cost_per_km = params["tire_cost_annual_try"] / params["annual_km"]
    return round_trip_km * cost_per_km


def calculate_maintenance(params: dict) -> float:
    """Prorated maintenance cost per round trip."""
    round_trip_km = params["distance_one_way_km"] * 2
    total_maintenance = params["maintenance_annual_try"] + params["maintenance_overhaul_try"]
    cost_per_km = total_maintenance / params["annual_km"]
    return round_trip_km * cost_per_km


def calculate_driver(params: dict) -> float:
    """Driver cost prorated per trip."""
    return params["driver_cost_monthly_try"] / params["trips_per_month"]


def run_calculation(params: dict) -> dict:
    """Run full cost calculation and return breakdown."""
    fuel = calculate_fuel_cost(params)
    insurance = calculate_insurance(params)
    tires = calculate_tires(params)
    maintenance = calculate_maintenance(params)
    driver = calculate_driver(params)
    hgs = params["hgs_tolls_try"]

    total = fuel + insurance + tires + maintenance + driver + hgs
    capacity = params["truck_capacity_tons"]
    round_trip_km = params["distance_one_way_km"] * 2

    return {
        "fuel": fuel,
        "insurance": insurance,
        "tires": tires,
        "maintenance": maintenance,
        "driver": driver,
        "hgs": hgs,
        "total": total,
        "cost_per_ton": total / capacity,
        "cost_per_km": total / round_trip_km,
        "round_trip_km": round_trip_km,
        "capacity": capacity,
        "distance_one_way": params["distance_one_way_km"],
    }


def print_report(result: dict):
    """Print formatted cost report."""
    sep = "=" * 52
    print(f"\n{sep}")
    print(f"  TRANSPORT COST ESTIMATE — Round Trip")
    print(f"{sep}")
    print(f"  Route Distance (one-way) : {result['distance_one_way']:,.0f} km")
    print(f"  Round Trip Distance      : {result['round_trip_km']:,.0f} km")
    print(f"  Truck Capacity           : {result['capacity']} tons")
    print(f"  {'-'*48}")
    print(f"  Fuel Cost                : {result['fuel']:>12,.2f} TRY")
    print(f"  Insurance                : {result['insurance']:>12,.2f} TRY")
    print(f"  Tire Cost                : {result['tires']:>12,.2f} TRY")
    print(f"  Maintenance              : {result['maintenance']:>12,.2f} TRY")
    print(f"  Driver & Other           : {result['driver']:>12,.2f} TRY")
    print(f"  HGS (Tolls)              : {result['hgs']:>12,.2f} TRY")
    print(f"  {'-'*48}")
    print(f"  Total Round Trip Cost    : {result['total']:>12,.2f} TRY")
    print(f"  Cost per Ton             : {result['cost_per_ton']:>12,.2f} TRY/ton")
    print(f"  Cost per km              : {result['cost_per_km']:>12,.2f} TRY/km")
    print(f"{sep}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Road freight cost calculator for cross-border logistics."
    )
    parser.add_argument("--distance-one-way", type=float, help="One-way distance in km")
    parser.add_argument("--capacity", type=float, help="Truck capacity in tons")
    parser.add_argument("--fuel-price-try", type=float, help="Fuel price in Turkey (TRY/liter)")
    parser.add_argument("--fuel-price-iran", type=float, help="Fuel price in Iran (TRY/liter)")
    parser.add_argument("--driver-cost-monthly", type=float, help="Monthly driver cost (TRY)")
    parser.add_argument("--insurance-monthly", type=float, help="Monthly insurance cost (TRY)")
    parser.add_argument("--trips-per-month", type=int, help="Round trips per month")

    args = parser.parse_args()
    params = DEFAULTS.copy()

    # Override defaults with user args
    if args.distance_one_way:
        params["distance_one_way_km"] = args.distance_one_way
        # Rough split: 65% Turkey, 35% Iran
        params["turkey_distance_km"] = round(args.distance_one_way * 0.655)
        params["iran_distance_km"] = round(args.distance_one_way * 0.345)
    if args.capacity:
        params["truck_capacity_tons"] = args.capacity
    if args.fuel_price_try:
        params["fuel_price_try"] = args.fuel_price_try
    if args.fuel_price_iran:
        params["fuel_price_iran"] = args.fuel_price_iran
    if args.driver_cost_monthly:
        params["driver_cost_monthly_try"] = args.driver_cost_monthly
    if args.insurance_monthly:
        params["insurance_monthly_try"] = args.insurance_monthly
    if args.trips_per_month:
        params["trips_per_month"] = args.trips_per_month

    result = run_calculation(params)
    print_report(result)


if __name__ == "__main__":
    main()
