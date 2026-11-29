"""
api.py - the functions the website calls.

The browser runs this file with Pyodide (Python inside the browser), so the
BFS / Dijkstra / nearest-station code is real Python even on GitHub Pages.
Every function takes a dict and returns a dict that can be turned into JSON.
"""
import json

from metro_data import (STATIONS, AREAS, STATIONS_AR, AREAS_AR, LINE_COLORS, MIN_PER_STATION,
                        TRANSFER_MIN, TICKET_TIERS)
from metro_algorithms import (SERVICES, STATION_LINES, INTERCHANGES, MODES, line_of,
                              find_route, compare_bfs_dijkstra, nearest_stations, access_options)

MAX_WALK_KM = 3.0


def route_to_dict(r):
    return {"algorithm": r.algorithm, "stations": r.stations, "legs": r.legs,
            "n_stations": r.n_stations, "transfers": r.transfers,
            "transfer_stations": r.transfer_stations, "minutes": r.minutes, "price": r.price}


def maps_link(origin, dest):
    """Google Maps directions link (it knows the real microbus / bus lines)."""
    return ("https://www.google.com/maps/dir/?api=1&origin=%s,%s&destination=%s,%s&travelmode=transit"
            % (origin[0], origin[1], dest[0], dest[1]))


def resolve(pick_by, name, direction="to_station"):
    """Area -> nearest station (or Station -> itself)."""
    if pick_by == "Station":
        if name not in STATIONS:
            raise ValueError("Unknown station: %s" % name)
        return {"label": name, "station": name, "km": 0, "walk": 0, "far": False, "point": None,
                "access": [], "access_min": 0, "maps": None}
    if name not in AREAS:
        raise ValueError("Unknown area: %s" % name)
    st, km, walk = nearest_stations(AREAS[name], 1)[0]
    opts = access_options(km)
    a, b = AREAS[name], STATIONS[st]
    return {"label": name, "station": st, "km": km, "walk": walk, "far": km > MAX_WALK_KM,
            "point": AREAS[name], "access": opts, "access_min": min(o["minutes"] for o in opts),
            "maps": maps_link(a, b) if direction == "to_station" else maps_link(b, a)}


def network(_=None):
    return {
        "stations": STATIONS, "areas": AREAS, "station_ar": STATIONS_AR, "area_ar": AREAS_AR,
        "colors": LINE_COLORS, "interchanges": INTERCHANGES,
        "station_lines": {s: sorted(l) for s, l in STATION_LINES.items()},
        "services": {svc: {"line": line_of(svc), "stations": order} for svc, order in SERVICES.items()},
        "modes": MODES,
        "config": {"min_per_station": MIN_PER_STATION, "transfer_min": TRANSFER_MIN,
                   "tiers": TICKET_TIERS},
    }


def route(d):
    a = resolve(d["pick_by"], d["start"], "to_station")
    b = resolve(d["pick_by"], d["end"], "from_station")
    mode = d.get("mode", "fastest")
    if mode not in MODES:
        raise ValueError("Unknown route type")
    r = find_route(a["station"], b["station"], mode)
    return {"start": a, "end": b, "mode": MODES[mode], "route": route_to_dict(r),
            "same_station": a["station"] == b["station"]}


def compare(d):
    a = resolve(d["pick_by"], d["start"], "to_station")
    b = resolve(d["pick_by"], d["end"], "from_station")
    if a["station"] == b["station"]:
        return {"start": a, "end": b, "same_station": True}
    bfs_r, dij_r, why = compare_bfs_dijkstra(a["station"], b["station"])
    info = {"same": bfs_r.stations == dij_r.stations, "dt": bfs_r.minutes - dij_r.minutes,
            "ds": dij_r.n_stations - bfs_r.n_stations, "dx": bfs_r.transfers - dij_r.transfers}
    return {"start": a, "end": b, "same_station": False, "bfs": route_to_dict(bfs_r),
            "dijkstra": route_to_dict(dij_r), "why": why, "why_info": info}


def nearest(d):
    area = d["area"]
    if area not in AREAS:
        raise ValueError("Unknown area")
    res = nearest_stations(AREAS[area], 3)
    return {"area": area, "point": AREAS[area], "far": res[0][1] > MAX_WALK_KM,
            "stations": [{"name": n, "lines": sorted(STATION_LINES[n]), "km": km, "walk": w}
                         for n, km, w in res]}


_ALLOWED = {"network": network, "route": route, "compare": compare, "nearest": nearest}


def dispatch(name, payload_json):
    """Entry point used by the browser: JSON string in, JSON string out."""
    try:
        result = _ALLOWED[name](json.loads(payload_json))
    except (KeyError, ValueError) as e:
        result = {"error": str(e)}
    return json.dumps(result)
