import json
import math
import os
import urllib.parse
import urllib.request
from shapely.geometry import Polygon, MultiPolygon, box
from shapely.ops import unary_union, linemerge

with open("data/config.json") as f:
    cfg = json.load(f)

ORIGIN_LON = cfg["origin"]["lon"]
ORIGIN_LAT = cfg["origin"]["lat"]
M_LON = 111319.49079327358 * math.cos(math.radians(ORIGIN_LAT))
M_LAT = 110574.0

def to_local(lon, lat):
    return (lon - ORIGIN_LON) * M_LON, (lat - ORIGIN_LAT) * M_LAT

def to_lonlat(x, y):
    return ORIGIN_LON + x / M_LON, ORIGIN_LAT + y / M_LAT

CACHE_PATH = "data/cache/osm_admin.json"
OVERPASS = "https://overpass-api.de/api/interpreter"
QUERY = """[out:json][timeout:120];
(
  relation["boundary"="administrative"]["admin_level"="5"]["name"~"Bengaluru|Bangalore",i](12.4,77.0,13.6,78.2);
  relation["boundary"="administrative"]["admin_level"="6"](12.4,77.0,13.6,78.2);
);
out geom;"""

if not os.path.exists(CACHE_PATH) or os.path.getsize(CACHE_PATH) < 1000:
    print("Querying Overpass for admin_level 5 and 6...", flush=True)
    data = urllib.parse.urlencode({"data": QUERY}).encode("utf-8")
    req = urllib.request.Request(OVERPASS, data=data, headers={"User-Agent": "bengaluru-3d/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        raw = resp.read().decode("utf-8")
    with open(CACHE_PATH, "w") as f:
        f.write(raw)
    print(f"Cached {CACHE_PATH} ({len(raw)/1024:.1f} KB)", flush=True)
else:
    print(f"Using cached {CACHE_PATH}", flush=True)

with open(CACHE_PATH) as f:
    osm = json.load(f)

def rel_to_poly(el):
    outer_lines = []
    inner_lines = []
    for m in el.get("members", []):
        if "geometry" not in m:
            continue
        coords = [to_local(p["lon"], p["lat"]) for p in m["geometry"]]
        if len(coords) < 2:
            continue
        if m.get("role") == "inner":
            inner_lines.append(coords)
        else:
            outer_lines.append(coords)
    if not outer_lines:
        return None
    merged_out = linemerge(outer_lines)
    geoms_out = list(merged_out.geoms) if hasattr(merged_out, "geoms") else [merged_out]
    polys = [Polygon(g.coords).buffer(0) for g in geoms_out if g.is_ring and len(g.coords) >= 4]
    if not polys:
        return None
    u = unary_union(polys)
    if inner_lines:
        merged_in = linemerge(inner_lines)
        geoms_in = list(merged_in.geoms) if hasattr(merged_in, "geoms") else [merged_in]
        holes = [Polygon(g.coords).buffer(0) for g in geoms_in if g.is_ring and len(g.coords) >= 4]
        if holes:
            u = u.difference(unary_union(holes))
    return u

districts = []
taluks_all = []
for el in osm.get("elements", []):
    if el.get("type") != "relation":
        continue
    tags = el.get("tags", {})
    alvl = str(tags.get("admin_level", ""))
    poly = rel_to_poly(el)
    if not poly or poly.is_empty:
        continue
    rec = {
        "id": el["id"],
        "osm_id": f"osm:relation/{el['id']}",
        "name": tags.get("name", ""),
        "name_en": tags.get("name:en", ""),
        "admin_level": int(alvl) if alvl.isdigit() else alvl,
        "wikidata": tags.get("wikidata", ""),
        "area_km2": round(poly.area / 1e6, 2),
        "poly": poly,
    }
    if alvl == "5":
        districts.append(rec)
    elif alvl == "6":
        taluks_all.append(rec)

print("\n=== TASK 1.1: ADMIN_LEVEL 5 DISTRICTS ===")
target_districts = []
for d in districts:
    is_target = d["id"] in (2020588, 2020589)
    print(f"  id={d['id']} | name={d['name']!r} | name:en={d['name_en']!r} | admin_level={d['admin_level']} | wikidata={d['wikidata']!r} | area={d['area_km2']:.2f} km2 | selected={is_target}")
    if is_target:
        target_districts.append(d)

if len(target_districts) < 2:
    raise RuntimeError(f"Expected 2 districts (Bengaluru Urban & Rural), found {len(target_districts)}")

dist_union = unary_union([d["poly"] for d in target_districts])

print("\n=== TASK 1.2: ADMIN_LEVEL 6 TALUKS INSIDE TARGET DISTRICTS ===")
inside_taluks = []
for t in taluks_all:
    inter_area = t["poly"].intersection(dist_union).area
    share = inter_area / t["poly"].area if t["poly"].area > 0 else 0
    if share >= 0.50:
        inside_taluks.append(t)
        print(f"  id={t['id']} | name={t['name']!r} | name:en={t['name_en']!r} | area={t['area_km2']:.2f} km2 | inside_share={share*100:.1f}%")

expected = [
    "Bengaluru North", "Bengaluru East", "Bengaluru South", "Yelahanka", "Anekal",
    "Doddaballapura", "Devanahalli", "Hoskote", "Nelamangala"
]
matched_expected = set()
extra_taluks = []
for t in inside_taluks:
    comb = (t["name"] + " " + t["name_en"]).lower().replace("bangalore", "bengaluru")
    found = False
    for exp in expected:
        el = exp.lower()
        # Handle Doddaballapura / Doddaballapur / Nelamangala / Hosakote spelling variants
        el_stem = el[:7]
        if el in comb or el_stem in comb:
            matched_expected.add(exp)
            found = True
    if not found:
        extra_taluks.append(t["name"])

missing_expected = [e for e in expected if e not in matched_expected]
print(f"Missing expected taluks: {missing_expected}")
print(f"Extra taluks: {extra_taluks}")

# Save simplified polygons (~50m tolerance) to web/data/admin_boundaries.json
out_features = []
for item in target_districts + inside_taluks:
    simp = item["poly"].simplify(50.0, preserve_topology=True)
    geoms = list(simp.geoms) if hasattr(simp, "geoms") else [simp]
    rings = []
    for g in geoms:
        if isinstance(g, Polygon) and len(g.exterior.coords) >= 4:
            rings.append([[round(x, 1), round(y, 1)] for x, y in g.exterior.coords])
    c = item["poly"].centroid
    out_features.append({
        "osm_id": item["osm_id"],
        "name": item["name_en"] or item["name"],
        "admin_level": item["admin_level"],
        "area_km2": item["area_km2"],
        "centroid": [round(c.x, 1), round(c.y, 1)],
        "rings": rings,
    })

with open("web/data/admin_boundaries.json", "w") as f:
    json.dump({"features": out_features}, f)
print(f"\nSaved web/data/admin_boundaries.json ({os.path.getsize('web/data/admin_boundaries.json')/1024:.1f} KB, {len(out_features)} features)")

# ==========================================
# TASK 2: COVERAGE PLAN
# ==========================================
buffered = dist_union.buffer(2000.0)
minx, miny, maxx, maxy = buffered.bounds
w_deg, s_deg = to_lonlat(minx, miny)
e_deg, n_deg = to_lonlat(maxx, maxy)

old_b = cfg["bbox"]
old_poly = box(*to_local(old_b["west"], old_b["south"]), *to_local(old_b["east"], old_b["north"]))

print("\n=== TASK 2.1: BUFFERED UNION BBOX & AREA ===")
print(f"New bbox (W,S,E,N): ({w_deg:.6f}, {s_deg:.6f}, {e_deg:.6f}, {n_deg:.6f})")
print(f"Buffered union area: {buffered.area/1e6:.2f} km2 (old bbox area: {old_poly.area/1e6:.2f} km2, ratio: {buffered.area/old_poly.area:.2f}x)")

# Count 1 km chunks intersecting buffered union
ix_min = int(math.floor(minx / 1000.0))
ix_max = int(math.floor(maxx / 1000.0))
iy_min = int(math.floor(miny / 1000.0))
iy_max = int(math.floor(maxy / 1000.0))

old_ix_min = int(math.floor(old_poly.bounds[0] / 1000.0))
old_ix_max = int(math.floor(old_poly.bounds[2] / 1000.0))
old_iy_min = int(math.floor(old_poly.bounds[1] / 1000.0))
old_iy_max = int(math.floor(old_poly.bounds[3] / 1000.0))

intersecting_chunks = []
outside_old_count = 0
for ix in range(ix_min, ix_max + 1):
    for iy in range(iy_min, iy_max + 1):
        cbox = box(ix * 1000.0, iy * 1000.0, (ix + 1) * 1000.0, (iy + 1) * 1000.0)
        if cbox.intersects(buffered):
            intersecting_chunks.append(f"{ix}_{iy}")
            if not (old_ix_min <= ix <= old_ix_max and old_iy_min <= iy <= old_iy_max):
                outside_old_count += 1

total_chunks = len(intersecting_chunks)
proj_files_v1 = total_chunks * 3 + 20
proj_files_v2 = total_chunks + 20
proj_size_mb = 241.0 * (total_chunks / 2769.0)

print("\n=== TASK 2.2 & 2.3: CHUNK COUNT & CLOUDFLARE PAGES PROJECTION ===")
print(f"Intersecting 1 km chunks: {total_chunks} (outside old bbox: {outside_old_count})")
print(f"Projected files (3 files/chunk + 20): {proj_files_v1:,} vs Cloudflare limit 20,000")
print(f"Projected files (v2 1 file/chunk + 20): {proj_files_v2:,} vs Cloudflare limit 20,000")
print(f"Projected web size: {proj_size_mb:.1f} MB (max single file remains ~6 MB vs 25 MiB limit)")

print("\n=== TASK 2.4: PER TALUK COVERAGE ===")
for t in inside_taluks:
    old_pct = t["poly"].intersection(old_poly).area / t["poly"].area * 100.0
    new_pct = t["poly"].intersection(buffered).area / t["poly"].area * 100.0
    print(f"  {t['name_en'] or t['name']:24s} | old_bbox={old_pct:5.1f}% | new_cov={new_pct:5.1f}%")

with open("/tmp/phase8_coverage_plan.json", "w") as f:
    json.dump({
        "new_bbox": {"west": round(w_deg, 6), "south": round(s_deg, 6), "east": round(e_deg, 6), "north": round(n_deg, 6)},
        "total_chunks": total_chunks,
        "proj_files_v1": proj_files_v1,
        "proj_files_v2": proj_files_v2,
        "mask": intersecting_chunks,
    }, f)
