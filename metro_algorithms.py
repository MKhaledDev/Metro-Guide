"""
metro_algorithms.py
-------------------
The "brain" of the Metro Guide. No GUI code here, so it can be tested alone.

Algorithms (same ideas as the lectures):
  * BFS      -> fewest stations (unweighted graph)
  * Dijkstra -> fastest route (weighted graph, with a penalty for every transfer)

Graph model
  - Station graph (for BFS):   node = station, every edge = 1 station.
  - Service graph (Dijkstra):  node = (station, service). Moving to the next
    station on the same service costs MIN_PER_STATION minutes. Changing
    service at the same station costs TRANSFER_MIN minutes (the transfer
    penalty). A "service" is one train route (Line 3 has 2 services because
    it splits after Kit Kat).
"""
import heapq
import math
from collections import deque
from dataclasses import dataclass, field

from metro_data import (STATIONS, LINES, MIN_PER_STATION, TRANSFER_MIN,
                        TICKET_TIERS, WALK_SPEED_KMH, ROAD_FACTOR, CAR_SPEED_KMH,
                        TAXI_FLAG, TAXI_PER_KM)

INF = float("inf")


# ----------------------------------------------------------------------------
# 1) Build the graph from metro_data.py
# ----------------------------------------------------------------------------
def line_of(service):
    """'Line 3 [to Kit Kat]' -> 'Line 3'"""
    return service.split(" [")[0]


def _build_services():
    services = {}
    for line, segs in LINES.items():
        if len(segs) == 1:
            services[line] = segs[0]
        else:                                   # Y-shaped line: trunk + branches
            trunk = segs[0]
            for branch in segs[1:]:
                assert branch[0] == trunk[-1]
                services[f"{line} [to {branch[-1]}]"] = trunk + branch[1:]
    return services


SERVICES = _build_services()                    # service -> ordered stations
ADJ = {s: set() for s in STATIONS}              # station graph (for BFS)
EDGE_SERVICES = {}                              # {a,b} -> services using it
SERVICE_ADJ = {svc: {s: [] for s in order} for svc, order in SERVICES.items()}
STATION_SERVICES = {s: set() for s in STATIONS}

for _svc, _order in SERVICES.items():
    for _i, _st in enumerate(_order):
        assert _st in STATIONS, f"Unknown station {_st}"
        STATION_SERVICES[_st].add(_svc)
        if _i + 1 < len(_order):
            _a, _b = _order[_i], _order[_i + 1]
            ADJ[_a].add(_b)
            ADJ[_b].add(_a)
            EDGE_SERVICES.setdefault(frozenset((_a, _b)), set()).add(_svc)
            SERVICE_ADJ[_svc][_a].append(_b)
            SERVICE_ADJ[_svc][_b].append(_a)

STATION_LINES = {s: {line_of(v) for v in svcs} for s, svcs in STATION_SERVICES.items()}
INTERCHANGES = sorted(s for s, ls in STATION_LINES.items() if len(ls) > 1)


# ----------------------------------------------------------------------------
# 2) Route object + helpers (price / time / transfers)
# ----------------------------------------------------------------------------
def ticket_price(n_stations):
    """Price depends on the number of stations travelled."""
    for max_st, price in TICKET_TIERS:
        if n_stations <= max_st:
            return price
    return TICKET_TIERS[-1][1]


@dataclass
class Route:
    algorithm: str
    stations: list                              # all stations in order
    hop_services: list                          # service used for each hop
    legs: list = field(default_factory=list)    # one leg = one ride without changing
    n_stations: int = 0                         # stations travelled (hops)
    transfers: int = 0
    transfer_stations: list = field(default_factory=list)
    minutes: int = 0
    price: int = 0


def make_route(algorithm, stations, hop_services):
    legs = []
    for i, svc in enumerate(hop_services):
        if legs and legs[-1]["service"] == svc:
            legs[-1]["stations"].append(stations[i + 1])
        else:
            legs.append({"service": svc, "line": line_of(svc),
                         "stations": [stations[i], stations[i + 1]]})
    for leg in legs:                            # direction ("towards ...")
        order = SERVICES[leg["service"]]
        i0, i1 = order.index(leg["stations"][0]), order.index(leg["stations"][-1])
        leg["toward"] = order[-1] if i1 > i0 else order[0]
    n = len(stations) - 1
    transfers = max(len(legs) - 1, 0)
    return Route(
        algorithm=algorithm, stations=stations, hop_services=hop_services, legs=legs,
        n_stations=n, transfers=transfers,
        transfer_stations=[leg["stations"][0] for leg in legs[1:]],
        minutes=n * MIN_PER_STATION + transfers * TRANSFER_MIN,
        price=ticket_price(n) if n > 0 else 0,
    )


def assign_services(path):
    """BFS only gives stations. For every hop pick the service so that the
    number of line changes is minimal (small dynamic programming)."""
    options = [sorted(EDGE_SERVICES[frozenset(h)]) for h in zip(path, path[1:])]
    best = [{s: (0, None) for s in options[0]}]
    for i in range(1, len(options)):
        layer = {}
        for s in options[i]:
            layer[s] = min(((best[i - 1][p][0] + (p != s), p) for p in options[i - 1]))
        best.append(layer)
    svc = min(best[-1], key=lambda s: best[-1][s][0])
    result = [svc]
    for i in range(len(options) - 1, 0, -1):
        svc = best[i][svc][1]
        result.append(svc)
    return result[::-1]


# ----------------------------------------------------------------------------
# 3) BFS  (fewest stations)
# ----------------------------------------------------------------------------
def bfs(start, goal):
    """Breadth-first search with a queue. Returns the shortest path measured in
    number of stations and how many stations were visited."""
    queue = deque([start])
    visited = {start}
    parent = {start: None}
    explored = 0
    while queue:
        node = queue.popleft()
        explored += 1
        if node == goal:
            break
        for nb in sorted(ADJ[node]):
            if nb not in visited:
                visited.add(nb)
                parent[nb] = node
                queue.append(nb)
    path, cur = [], goal
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    return path[::-1], explored


# ----------------------------------------------------------------------------
# 4) Dijkstra (fastest, transfer penalty)
# ----------------------------------------------------------------------------
def dijkstra(start, goal, station_w=MIN_PER_STATION, transfer_w=TRANSFER_MIN):
    """Dijkstra with a priority queue (heapq) on nodes = (station, service)."""
    dist, prev, heap = {}, {}, []
    for svc in STATION_SERVICES[start]:
        dist[(start, svc)] = 0
        heapq.heappush(heap, (0, start, svc))
    end_state = None
    while heap:
        d, node, svc = heapq.heappop(heap)
        if d > dist.get((node, svc), INF):
            continue
        if node == goal:
            end_state = (node, svc)
            break
        moves = [((nb, svc), d + station_w) for nb in SERVICE_ADJ[svc][node]]
        moves += [((node, other), d + transfer_w)       # change line here
                  for other in STATION_SERVICES[node] if other != svc]
        for state, nd in moves:
            if nd < dist.get(state, INF):
                dist[state] = nd
                prev[state] = (node, svc)
                heapq.heappush(heap, (nd, state[0], state[1]))
    states = []
    cur = end_state
    while cur is not None:
        states.append(cur)
        cur = prev.get(cur)
    states.reverse()
    stations, hop_services = [states[0][0]], []
    for (a, _), (b, svc_b) in zip(states, states[1:]):
        if a != b:                                       # a real move (not a transfer)
            stations.append(b)
            hop_services.append(svc_b)
    return stations, hop_services, dist[end_state], len({s for s in dist})


# ----------------------------------------------------------------------------
# 5) Route options
# ----------------------------------------------------------------------------
MODES = {
    "bfs": "Fewest stations (BFS)",
    "fastest": "Fastest (Dijkstra)",
    "fewest_transfers": "Fewest transfers (Dijkstra)",
    "cheapest": "Cheapest (Dijkstra)",
}


def find_route(start, goal, mode="fastest"):
    if start == goal:
        return make_route(MODES[mode], [start], [])
    if mode == "bfs":
        path, _ = bfs(start, goal)
        return make_route(MODES[mode], path, assign_services(path))
    # Dijkstra with different weights = different "meaning of best"
    weights = {
        "fastest": (MIN_PER_STATION, TRANSFER_MIN),   # real minutes
        "fewest_transfers": (MIN_PER_STATION, 1000),  # a transfer is "very expensive"
        "cheapest": (1, 0.01),                        # fewer stations = lower tier
    }[mode]
    stations, hops, _, _ = dijkstra(start, goal, *weights)
    return make_route(MODES[mode], stations, hops)


def compare_bfs_dijkstra(start, goal):
    """Same trip with both algorithms + a plain-language explanation."""
    b = find_route(start, goal, "bfs")
    d = find_route(start, goal, "fastest")
    b.algorithm, d.algorithm = "BFS", "Dijkstra"
    if b.stations == d.stations:
        why = ("Both algorithms returned the **same route**. On this trip the path with the "
               "fewest stations is also the fastest one, so the transfer penalty changes nothing.")
    else:
        dt, ds, dx = b.minutes - d.minutes, d.n_stations - b.n_stations, b.transfers - d.transfers
        why = ("The routes are **different** because the two algorithms measure \"best\" differently:\n\n"
               "- **BFS** treats every edge as 1 and only minimizes the *number of stations*. "
               "It does not know that changing lines costs time.\n"
               f"- **Dijkstra** uses real minutes ({MIN_PER_STATION} min per station + "
               f"{TRANSFER_MIN} min per transfer).\n\n")
        if dt > 0 and ds > 0:
            why += (f"Here Dijkstra travels {ds} more station(s) but saves {dx} transfer(s), "
                    f"so the trip is **{dt} min faster**.")
        elif dt > 0:
            why += (f"Both routes pass through the same number of stations, but Dijkstra needs "
                    f"{dx} fewer transfer(s), so it is **{dt} min faster**. BFS counts the two "
                    f"routes as equal and just returns the first one it finds.")
        elif dt == 0:
            why += "Both routes take the same time, but they go through different stations."
        else:
            why += "BFS happens to be equal or faster here, but it was not designed to optimize time."
    return b, d, why


# ----------------------------------------------------------------------------
# 6) Nearest station (pick area manually)
# ----------------------------------------------------------------------------
def haversine_km(p, q):
    (lat1, lon1), (lat2, lon2) = p, q
    r = 6371.0
    dlat, dlon = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def nearest_stations(point, k=3):
    """Return the k closest stations as (name, distance_km, walk_minutes)."""
    ranked = sorted((haversine_km(point, xy), name) for name, xy in STATIONS.items())[:k]
    return [(name, round(km, 2), round(km / WALK_SPEED_KMH * 60)) for km, name in ranked]


# ----------------------------------------------------------------------------
# 7) Getting to / from the station (transport options + price ranges)
# ----------------------------------------------------------------------------
def _round5(x):
    return int(5 * round(x / 5))


def access_options(km):
    """Ways to cover `km` (straight-line) between an area and its station.
    Returns a list of dicts: mode, minutes, price_min, price_max (EGP).
      - walk        : free, only for short distances
      - microbus    : ESTIMATE (the real fare is fixed per line, posted on the vehicle)
      - taxi        : Cairo white-taxi tariff (flag fall incl. 1st km + EGP per extra km)
      - ride_hailing: ESTIMATE = taxi price x 1.0 .. 1.6 (Uber / Careem / inDrive)
    """
    road = max(km * ROAD_FACTOR, 0.1)
    # cars are slow in the city centre and faster on long highway trips
    speed = CAR_SPEED_KMH if road <= 8 else CAR_SPEED_KMH * 1.5 if road <= 20 else CAR_SPEED_KMH * 2
    options = []
    if road <= 2.0:
        options.append({"mode": "walk", "minutes": max(1, round(road / WALK_SPEED_KMH * 60)),
                        "price_min": 0, "price_max": 0})
    if road >= 1.0:
        lo, hi = ((5, 10) if road < 4 else (8, 15) if road < 8 else (12, 20) if road < 15 else (15, 30))
        options.append({"mode": "microbus", "minutes": round(road / speed * 60) + 8,
                        "price_min": lo, "price_max": hi})
    taxi = TAXI_FLAG + max(road - 1, 0) * TAXI_PER_KM
    t_min = round(road / speed * 60) + 4
    if road >= 0.7:
        options.append({"mode": "taxi", "minutes": t_min,
                        "price_min": _round5(taxi), "price_max": _round5(taxi * 1.25)})
        options.append({"mode": "ride_hailing", "minutes": t_min + 3,
                        "price_min": _round5(taxi), "price_max": _round5(taxi * 1.6)})
    return options


if __name__ == "__main__":      # quick console test
    for mode in MODES:
        r = find_route("Helwan", "Adly Mansour", mode)
        print(f"{r.algorithm:30s} stations={r.n_stations:2d} transfers={r.transfers} "
              f"time={r.minutes}min price={r.price} EGP")
