"""Generate the traffic demand files for the 2x2 and 3x3 grids.

Vehicles enter from the fringe edges as a Poisson process (random but reproducible with a seed). Each vehicle
picks a destination fringe edge: 60% straight across the grid, 40% any other exit (so there are turns).
The demand is described by two numbers: vehicles/hour on each East-West entry and on each North-South entry.

Extra scenario "surge" (used only for testing generalisation): normal demand plus a burst of extra traffic
on all entries between t = 1200 s and t = 2400 s. The rate per entry in that window is 750 veh/h on 2x2
(above the "rush" level of 650) and 600 veh/h on 3x3 (equal to "rush").

Usage:  python sumo/make_routes.py          # writes sumo/routes/*.rou.xml  (3x3 files get the prefix g3_)
"""
import os, random, sys
import sumolib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "routes")
HORIZON = 3600

# veh/hour per entry edge: (east-west entries, north-south entries). Calibrated with fixed-time control
# (results/calibration.csv for 2x2, results/calibration_3x3.csv for 3x3).
DEMANDS = {
    2: {"light": (200, 200), "normal": (400, 400), "rush": (650, 650), "uneven": (900, 250)},
    3: {"light": (150, 150), "normal": (300, 300), "rush": (600, 600), "uneven": (850, 200)},
}
SURGE = {2: ((400, 400), (350, 350)), 3: ((300, 300), (300, 300))}   # (base rate, EXTRA rate added during the surge window)
SURGE_WINDOW = (1200, 2400)
TEST_SEEDS = [0, 1, 2, 10, 11]


def net_path(grid):
    return os.path.join(HERE, f"grid{grid}x{grid}.net.xml")


def route_path(demand, seed, grid=2):
    return os.path.join(OUT, f"{'g3_' if grid == 3 else ''}{demand}_s{seed}.rou.xml")


def _fringe(net):
    """Entry edges (start at a non-signalised fringe node) and exit edges, by fringe-node name (e.g. 'left0')."""
    ins, outs = {}, {}
    for e in net.getEdges():
        f, t = e.getFromNode(), e.getToNode()
        if f.getType() != "traffic_light" and t.getType() == "traffic_light":
            ins[f.getID()] = e.getID()
        if t.getType() != "traffic_light" and f.getType() == "traffic_light":
            outs[t.getID()] = e.getID()
    return ins, outs


def _opposite(name):
    for a, b in (("left", "right"), ("bottom", "top")):
        if name.startswith(a):
            return b + name[len(a):]
        if name.startswith(b):
            return a + name[len(b):]


def make(demand, seed, path, rates=None, grid=2):
    net = sumolib.net.readNet(net_path(grid))
    ins, outs = _fringe(net)
    rng = random.Random(seed)
    if demand == "surge":
        base, extra = SURGE[grid]
        profile = [(0, HORIZON, base[0], base[1])]
        profile.append((*SURGE_WINDOW, extra[0], extra[1]))
    else:
        ew, ns = rates if rates else DEMANDS[grid][demand]
        profile = [(0, HORIZON, ew, ns)]
    trips = []
    order = sorted(ins, key=lambda n: (not n.startswith(("left", "right")), n))   # East-West entries first
    for name in order:
        is_ew = name.startswith(("left", "right"))
        for t0, t1, ew, ns in profile:                      # one Poisson process per time window
            rate = ew if is_ew else ns
            t = t0 + rng.expovariate(rate / 3600.0)
            while t < t1:
                dest = _opposite(name) if rng.random() < 0.6 else rng.choice([d for d in order if d != name])
                trips.append((t, name, dest))
                t += rng.expovariate(rate / 3600.0)
    trips.sort()
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w") as f:
        f.write('<routes>\n  <vType id="car" accel="2.6" decel="4.5" length="5" maxSpeed="13.9" sigma="0.5"/>\n')
        n = 0
        for t, o, d in trips:
            path_e, _ = net.getShortestPath(net.getEdge(ins[o]), net.getEdge(outs[d]))
            if not path_e:
                continue
            edges = " ".join(e.getID() for e in path_e)
            f.write(f'  <vehicle id="v{n}" type="car" depart="{t:.1f}" departLane="best" departSpeed="max">'
                    f'<route edges="{edges}"/></vehicle>\n')
            n += 1
        f.write("</routes>\n")
    return n


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    grids = [int(a) for a in sys.argv[1:]] or [2, 3]
    for g in grids:
        for d in list(DEMANDS[g]) + ["surge"]:
            for s in [0, 1, 2, 10, 11, 100, 101, 102, 103, 104, 200]:   # 0-2 test, 10-11 XAI, 100-104 training, 200 validation
                n = make(d, s, route_path(d, s, g), grid=g)
            print(f"{g}x{g}", d, "vehicles in last file:", n)
