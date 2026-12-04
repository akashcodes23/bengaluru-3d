import json
import math
import glob
import os
from collections import Counter
from shapely.geometry import Polygon
from shapely.ops import unary_union

with open("data/config.json") as f:
    cfg = json.load(f)

ORIGIN_LON = cfg["origin"]["lon"]
ORIGIN_LAT = cfg["origin"]["lat"]
M_LON = 111319.49079327358 * math.cos(math.radians(ORIGIN_LAT))
M_LAT = 110574.0

def to_local(lon, lat):
    return (lon - ORIGIN_LON) * M_LON, (lat - ORIGIN_LAT) * M_LAT

def sample_terrain(cx, cy, lx, ly):
    cf = f"web/data/c_{cx}_{cy}.json"
    tf = f"web/data/t_{cx}_{cy}.json"
    t = None
    if os.path.exists(cf):
        with open(cf) as f:
            raw = json.load(f)
        if isinstance(raw, dict) and "t" in raw:
            t = raw["t"]
    if t is None and os.path.exists(tf):
        with open(tf) as f:
            t = json.load(f)
    if not t:
        return 900.0
    w = t["width"]
    heights = t["heights"]
    scale = w - 1
    u = max(0.0, min(1.0, (lx - cx * 1000.0) / 1000.0))
    v = max(0.0, min(1.0, (ly - cy * 1000.0) / 1000.0))
    fx = u * scale
    fy = v * scale
    x0 = int(math.floor(fx))
    y0 = int(math.floor(fy))
    x1 = min(scale, x0 + 1)
    y1 = min(scale, y0 + 1)
    tx = fx - x0
    ty = fy - y0
    at = lambda c, r: heights[r * w + c]
    a = at(x0, y0) * (1 - tx) + at(x1, y0) * tx
    b = at(x0, y1) * (1 - tx) + at(x1, y1) * tx
    return a * (1 - ty) + b * ty

# ==========================================
# 7B: Place-Name Labels (OSM place=suburb|neighbourhood|locality)
# ==========================================
with open("data/cache/osm_places.json") as f:
    raw_places = json.load(f).get("elements", [])

raw_counts = Counter()
candidates = []
for el in raw_places:
    tags = el.get("tags", {})
    ptype = tags.get("place", "")
    if ptype not in ("town", "village", "suburb", "neighbourhood", "locality"):
        continue
    raw_counts[ptype] += 1
    name = (tags.get("name") or "").strip()
    if not name:
        continue
    lat = el.get("lat") or el.get("center", {}).get("lat")
    lon = el.get("lon") or el.get("center", {}).get("lon")
    if lat is None or lon is None:
        continue
    lx, ly = to_local(lon, lat)
    # Tier mapping: town (4), suburb -> locality (3), village (2), neighbourhood (2), locality -> microhood (1)
    tier_map = {"town": ("town", 4), "suburb": ("locality", 3), "village": ("village", 2), "neighbourhood": ("neighbourhood", 2), "locality": ("microhood", 1)}
    tier, prio = tier_map[ptype]
    candidates.append({
        "id": f"osm:{el['type']}/{el['id']}",
        "name": name,
        "name_kn": (tags.get("name:kn") or "").strip() or None,
        "osm_place": ptype,
        "tier": tier,
        "priority": prio,
        "lat": round(lat, 6),
        "lon": round(lon, 6),
        "x": round(lx, 1),
        "y": round(ly, 1),
    })

# Sort by priority descending so higher priority survives 150m deduplication
candidates.sort(key=lambda c: (-c["priority"], c["name"]))
deduped = []
for c in candidates:
    too_close = False
    for k in deduped:
        if math.hypot(c["x"] - k["x"], c["y"] - k["y"]) < 150.0:
            too_close = True
            break
    if not too_close:
        cx = int(math.floor(c["x"] / 1000.0))
        cy = int(math.floor(c["y"] / 1000.0))
        c["ground_z"] = round(sample_terrain(cx, cy, c["x"], c["y"]), 2)
        deduped.append(c)

if len(deduped) > 4000:
    deduped = deduped[:4000]
deduped_counts = Counter(c["osm_place"] for c in deduped)
kn_count = sum(1 for c in deduped if c["name_kn"])
print("=== 7B Place Labels Summary ===")
print("Raw OSM counts:", dict(raw_counts))
print("Deduped (150m) counts:", dict(deduped_counts), "total:", len(deduped), "with name:kn:", kn_count)

with open("web/data/place_labels.json", "w") as f:
    json.dump(deduped, f, ensure_ascii=False)

# ==========================================
# 7C: Lake Names (OSM >= 50% area overlap with Overture lakes >= 10,000 m2)
# ==========================================
with open("data/cache/osm_water_named.json") as f:
    osm_water_els = json.load(f).get("elements", [])

osm_water_polys = []
for el in osm_water_els:
    tags = el.get("tags", {})
    name = (tags.get("name") or "").strip()
    if not name:
        continue
    name_kn = (tags.get("name:kn") or "").strip() or None
    geom_pts = []
    if el.get("type") == "way" and "geometry" in el:
        geom_pts = [[to_local(p["lon"], p["lat"]) for p in el["geometry"]]]
    elif el.get("type") == "relation" and "members" in el:
        for m in el["members"]:
            if m.get("role") == "outer" and "geometry" in m:
                geom_pts.append([to_local(p["lon"], p["lat"]) for p in m["geometry"]])
    polys = []
    for ring in geom_pts:
        if len(ring) >= 4:
            p = Polygon(ring).buffer(0)
            if not p.is_empty and p.area > 100:
                polys.append(p)
    if polys:
        u = unary_union(polys)
        osm_water_polys.append({
            "osm_id": f"osm:{el['type']}/{el['id']}",
            "name": name,
            "name_kn": name_kn,
            "poly": u,
            "bounds": u.bounds,
        })

print(f"\n=== 7C Lake Names Matching (OSM polygons: {len(osm_water_polys)}) ===")
c_files = sorted(glob.glob("web/data/c_*.json"))
matched_lakes = []
rejected_lakes = []

for cf in c_files:
    ck = os.path.basename(cf)[2:-5]
    cx, cy = map(int, ck.split("_"))
    with open(cf) as f:
        raw = json.load(f)
    gd = raw.get("g", {}) if isinstance(raw, dict) and "g" in raw else raw
    w_polys = gd.get("water", {}).get("polygons", [])
    for idx, wp in enumerate(w_polys):
        ring_flat = wp.get("p", [])
        if len(ring_flat) < 6:
            continue
        coords = [(ring_flat[i], ring_flat[i+1]) for i in range(0, len(ring_flat), 2)]
        ov_poly = Polygon(coords).buffer(0)
        if ov_poly.area < 10000.0:
            continue
        ob = ov_poly.bounds
        best_match = None
        best_share = 0.0
        for ow in osm_water_polys:
            wb = ow["bounds"]
            if wb[2] < ob[0] or wb[0] > ob[2] or wb[3] < ob[1] or wb[1] > ob[3]:
                continue
            inter = ov_poly.intersection(ow["poly"]).area
            share = inter / ov_poly.area
            if share > best_share:
                best_share = share
                best_match = ow
        if best_match and best_share >= 0.50:
            c = ov_poly.centroid
            gz = round(sample_terrain(cx, cy, c.x, c.y), 2)
            rec = {
                "chunk": ck,
                "polyIndex": idx,
                "name": best_match["name"],
                "name_kn": best_match["name_kn"],
                "osm_id": best_match["osm_id"],
                "overlap_share": round(best_share, 4),
                "area_m2": round(ov_poly.area, 1),
                "x": round(c.x, 1),
                "y": round(c.y, 1),
                "ground_z": gz,
            }
            matched_lakes.append(rec)
        elif best_match and best_share > 0.01:
            rejected_lakes.append({
                "chunk": ck,
                "polyIndex": idx,
                "candidate_name": best_match["name"],
                "osm_id": best_match["osm_id"],
                "overlap_share": round(best_share, 4),
                "area_m2": round(ov_poly.area, 1),
            })

print(f"Matched lakes (>= 50% overlap): {len(matched_lakes)}")
for m in matched_lakes:
    print(f"  MATCH  | {m['chunk']}#{m['polyIndex']:2d} | area={m['area_m2']:9.1f}m2 | overlap={m['overlap_share']*100:5.1f}% | {m['osm_id']:18s} | {m['name']}")

print(f"\nRejected candidates (1% < overlap < 50%): {len(rejected_lakes)}")
for r in rejected_lakes[:30]:
    print(f"  REJECT | {r['chunk']}#{r['polyIndex']:2d} | area={r['area_m2']:9.1f}m2 | overlap={r['overlap_share']*100:5.1f}% | {r['osm_id']:18s} | {r['candidate_name']}")

target_6 = ["Madivala", "Varthur", "Ulsoor", "Sankey", "Hebbal", "Bellandur"]
print("\n=== Target 6 Lakes Status ===")
for tname in target_6:
    hits = [m for m in matched_lakes if tname.lower() in m["name"].lower() or (tname == "Madivala" and "madiwala" in m["name"].lower())]
    if hits:
        print(f"  {tname:10s}: NAMED ({len(hits)} chunk polygon(s): {hits[0]['name']}, {hits[0]['osm_id']}, overlap={hits[0]['overlap_share']*100:.1f}%)")
    else:
        print(f"  {tname:10s}: NOT NAMED (no >= 50% overlap match)")

with open("web/data/lake_names.json", "w") as f:
    json.dump(matched_lakes, f, ensure_ascii=False)
