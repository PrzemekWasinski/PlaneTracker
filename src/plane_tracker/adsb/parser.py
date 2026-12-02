import time
from datetime import datetime



def read_number(value, convert=float):
    if value is None:
        return "-"
    try:
        return convert(value)
    except (TypeError, ValueError):
        return "-"


def parse_aircraft(aircraft):
    hex_code = aircraft.get("hex", "").upper().strip()
    if not hex_code:
        return None

    lat = aircraft.get("lat")
    lon = aircraft.get("lon")
    if lat is None or lon is None:
        lat = "-"
        lon = "-"
    else:
        try:
            lat = float(lat)
            lon = float(lon)
        except (TypeError, ValueError):
            lat = "-"
            lon = "-"

    altitude = aircraft.get("alt_baro")
    if altitude is None:
        altitude = aircraft.get("alt_geom")

    flight = aircraft.get("flight")
    if flight is None:
        flight = "-"
    else:
        flight = str(flight).strip() or "-"

    return {
        'icao': hex_code,
        'flight': flight,
        'squawk': aircraft.get('squawk') or '-',
        'category': aircraft.get('category') or '-',
        'emergency': aircraft.get('emergency') or '-',
        'altitude': read_number(altitude, int),
        'alt_geom': read_number(aircraft.get('alt_geom'), int),
        'baro_rate': read_number(aircraft.get('baro_rate'), int),
        'geom_rate': read_number(aircraft.get('geom_rate'), int),
        'speed': read_number(aircraft.get('gs')),
        'ias': read_number(aircraft.get('ias'), int),
        'tas': read_number(aircraft.get('tas'), int),
        'mach': read_number(aircraft.get('mach')),
        'track': read_number(aircraft.get('track')),
        'track_rate': read_number(aircraft.get('track_rate')),
        'mag_heading': read_number(aircraft.get('mag_heading')),
        'true_heading': read_number(aircraft.get('true_heading')),
        'nav_heading': read_number(aircraft.get('nav_heading')),
        'nav_altitude_fms': read_number(aircraft.get('nav_altitude_fms'), int),
        'nav_altitude_mcp': read_number(aircraft.get('nav_altitude_mcp'), int),
        'nav_qnh': read_number(aircraft.get('nav_qnh')),
        'nav_modes': str(aircraft.get('nav_modes') or '-'),
        'roll': read_number(aircraft.get('roll')),
        'oat': read_number(aircraft.get('oat'), int),
        'tat': read_number(aircraft.get('tat'), int),
        'wd': read_number(aircraft.get('wd'), int),
        'ws': read_number(aircraft.get('ws'), int),
        'rssi': read_number(aircraft.get('rssi')),
        'seen': read_number(aircraft.get('seen')),
        'seen_pos': read_number(aircraft.get('seen_pos')),
        'messages': read_number(aircraft.get('messages'), int),
        'lat': lat,
        'lon': lon,
        'manufacturer': '-',
        'registration': '-',
        'owner': '-',
        'model': '-',
        'icao_type_code': '-',
        'code_mode_s': '-',
        'operator_flag': '-',
        'spotted_at': datetime.now().strftime('%H:%M:%S'),
        'last_update_time': time.time(),
    }

