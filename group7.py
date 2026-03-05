import math

# --- Helper Functions ---
def dms_to_decimal(degrees, minutes, seconds):
    return degrees + minutes / 60.0 + seconds / 3600.0

def decimal_to_dms(decimal_deg):
    degrees = int(decimal_deg)
    minutes_decimal = (decimal_deg - degrees) * 60
    minutes = int(minutes_decimal)
    seconds = (minutes_decimal - minutes) * 60
    return degrees, minutes, seconds

def format_dms(decimal_deg):
    deg, min, sec = decimal_to_dms(decimal_deg)
    return f"{deg}°{min}'{sec:.1f}\""

def calculate_join_bearing(northing1, easting1, northing2, easting2):
    dN = northing2 - northing1
    dE = easting2 - easting1
    bearing_rad = math.atan2(dE, dN)
    bearing_deg = math.degrees(bearing_rad)
    if bearing_deg < 0:
        bearing_deg += 360.0
    distance = math.hypot(dE, dN)
    return bearing_deg, distance

def rec_polar_to_rect(distance, bearing_deg):
    brad = math.radians(bearing_deg)
    dN = distance * math.cos(brad)
    dE = distance * math.sin(brad)
    return dN, dE

def input_dms(angle_name):
    while True:
        try:
            raw = input(f"Enter {angle_name} in D M S separated by spaces (e.g. 129 33 21): ").strip()
            parts = raw.split()
            if len(parts) != 3:
                print("Enter exactly three values: degrees, minutes, seconds.")
                continue
            deg, min, sec = map(float, parts)
            if deg < 0 or min < 0 or sec < 0:
                print("Non-negative values only.")
                continue
            return dms_to_decimal(deg, min, sec)
        except ValueError:
            print("Invalid input. Enter numeric values.")

def input_coordinate(station_name, coord_name):
    while True:
        try:
            val = float(input(f"Enter {coord_name} for station {station_name}: "))
            return val
        except ValueError:
            print("Invalid input. Enter a numeric value.")

def main():
    print("Surveying Intersection Program — USER INPUT MODE")
    print("=" * 90)

    UNKNOWN_NAME = input("Enter the name of the unknown station: ").strip()
    if not UNKNOWN_NAME:
        UNKNOWN_NAME = "P"

    # --- Input known stations coordinates (5 stations now) ---
    stations = {}
    for st in ['A', 'B', 'C', 'D', 'E']:
        print(f"\nEnter coordinates for Station {st}:")
        easting = input_coordinate(st, "Easting")
        northing = input_coordinate(st, "Northing")
        stations[st] = {'name': st, 'easting': easting, 'northing': northing}

    # --- Bearings ---
    while True:
        has_bearing = input("\nDo you have the bearings to the unknown station? (yes/no): ").strip().lower()
        if has_bearing in ['yes', 'no']:
            break
        else:
            print("Answer 'yes' or 'no'.")

    if has_bearing == 'yes':
        bearing_AP = input_dms("Bearing A→P")
        bearing_BP = input_dms("Bearing B→P")
        alpha_deg = beta_deg = None
    else:
        alpha_deg = input_dms("α at Station A")
        beta_deg = input_dms("β at Station B")
        bearing_AB, _ = calculate_join_bearing(
            stations['A']['northing'], stations['A']['easting'],
            stations['B']['northing'], stations['B']['easting']
        )
        bearing_BA = (bearing_AB + 180.0) % 360.0
        bearing_AP = (bearing_AB - alpha_deg) % 360.0
        bearing_BP = (bearing_BA + beta_deg) % 360.0

    # --- ΔN and ΔE ---
    delta_N = stations['B']['northing'] - stations['A']['northing']
    delta_E = stations['B']['easting'] - stations['A']['easting']

    # --- Determine top/bottom bearing ---
    if bearing_BP >= bearing_AP:
        top, bot = stations['B'], stations['A']
        top_lbl, bot_lbl = "B", "A"
        top_bear, bot_bear = bearing_BP, bearing_AP
    else:
        top, bot = stations['A'], stations['B']
        top_lbl, bot_lbl = "A", "B"
        top_bear, bot_bear = bearing_AP, bearing_BP

    # --- Distance computations ---
    change_brg_deg = (bearing_BP - bearing_AP)
    change_brg_rad = math.radians(change_brg_deg)
    brgAP_rad = math.radians(bearing_AP)
    brgBP_rad = math.radians(bearing_BP)
    sin_change = math.sin(change_brg_rad)

    if abs(sin_change) < 1e-12:
        dAP = dBP = float('nan')
    else:
        dAP = ((delta_N * math.sin(brgBP_rad)) - (delta_E * math.cos(brgBP_rad))) / sin_change
        dBP = ((delta_N * math.sin(brgAP_rad)) - (delta_E * math.cos(brgAP_rad))) / sin_change

    rec_dN_upper, rec_dE_upper = rec_polar_to_rect(dAP, bearing_AP) if not math.isnan(dAP) else (float('nan'), float('nan'))
    rec_dN_lower, rec_dE_lower = rec_polar_to_rect(dBP, bearing_BP) if not math.isnan(dBP) else (float('nan'), float('nan'))

    final_northing_upper = stations['A']['northing'] + rec_dN_upper if not math.isnan(rec_dN_upper) else float('nan')
    final_easting_upper = stations['A']['easting'] + rec_dE_upper if not math.isnan(rec_dE_upper) else float('nan')
    final_northing_lower = stations['B']['northing'] + rec_dN_lower if not math.isnan(rec_dN_lower) else float('nan')
    final_easting_lower = stations['B']['easting'] + rec_dE_lower if not math.isnan(rec_dE_lower) else float('nan')

    # --- Output Table ---
    print("\n" + "=" * 90)
    print("INTERSECTION COMPUTATION TABLE")
    print("=" * 90)
    print(f"+ {'Station':<12} | {'Northing':<12} | {'Easting':<12} |")
    print("-"*45)

    print(f"| {UNKNOWN_NAME:<12} | {final_northing_upper:<12.2f} | {final_easting_upper:<12.2f} |")
    print(f"| {UNKNOWN_NAME:<12} | {final_northing_lower:<12.2f} | {final_easting_lower:<12.2f} |")

    # --- Include all 5 stations in summary output ---
    print("\nKnown Stations:")
    for st in ['A','B','C','D','E']:
        s = stations[st]
        print(f"{st}: Northing = {s['northing']:.2f}, Easting = {s['easting']:.2f}")

    print("\n✅ Computation complete with 5 stations now included.")

if __name__ == "__main__":
    main()