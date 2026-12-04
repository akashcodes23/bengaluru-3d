"""
Derive D8 Watershed / Drainage Network from Copernicus DEM terrain chunks (web/data/t_*.json).
Outputs web/data/watershed.json for single-draw-call LineSegments rendering.
"""
import glob
import heapq
import json
import math
import os
import numpy as np

# Grid bounds: ix in [-47, 42], iy in [-37, 60]
IX_MIN, IX_MAX = -47, 42
IY_MIN, IY_MAX = -37, 60
SUB = 10  # 10 cells per 1 km chunk => 100 m cell size
CELL_M = 1000.0 / SUB
NX = (IX_MAX - IX_MIN + 1) * SUB  # 900
NY = (IY_MAX - IY_MIN + 1) * SUB  # 980

dem = np.full((NY, NX), np.nan, dtype=np.float32)

t_files = glob.glob("web/data/t_*.json")
print(f"Loading {len(t_files)} terrain chunks into {NX}x{NY} ({CELL_M:.0f}m) DEM...", flush=True)
for tf in t_files:
    ck = os.path.basename(tf)[2:-5]
    ix, iy = map(int, ck.split("_"))
    if not (IX_MIN <= ix <= IX_MAX and IY_MIN <= iy <= IY_MAX):
        continue
    with open(tf) as f:
        td = json.load(f)
    w = td["width"]
    arr = np.array(td["heights"], dtype=np.float32).reshape((w, w))
    # Sample SUB x SUB grid inside chunk
    idx = np.linspace(0, w - 1, SUB, dtype=int)
    sub_arr = arr[np.ix_(idx, idx)]
    gx0 = (ix - IX_MIN) * SUB
    gy0 = (iy - IY_MIN) * SUB
    dem[gy0:gy0 + SUB, gx0:gx0 + SUB] = sub_arr

valid = ~np.isnan(dem)
fill_val = float(np.nanmin(dem)) - 10.0
dem_filled = np.where(valid, dem, fill_val).copy()

# Priority-flood sink filling (Barnes et al. 2014) on valid cells
print("Filling DEM sinks (Priority-Flood)...", flush=True)
visited = np.zeros((NY, NX), dtype=bool)
flood_parent = np.full((NY, NX), -1, dtype=np.int32)
pq = []
for r in range(NY):
    for c in range(NX):
        if not valid[r, c]:
            visited[r, c] = True
        elif r == 0 or r == NY - 1 or c == 0 or c == NX - 1 or not (
            valid[r-1, c] and valid[r+1, c] and valid[r, c-1] and valid[r, c+1]
        ):
            visited[r, c] = True
            heapq.heappush(pq, (float(dem_filled[r, c]), r, c))

DIRS = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
        (-1, -1, 1.4142), (-1, 1, 1.4142), (1, -1, 1.4142), (1, 1, 1.4142)]

while pq:
    elev, r, c = heapq.heappop(pq)
    for dr, dc, _ in DIRS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < NY and 0 <= nc < NX and not visited[nr, nc]:
            visited[nr, nc] = True
            if dem_filled[nr, nc] <= elev:
                dem_filled[nr, nc] = elev
                flood_parent[nr, nc] = r * NX + c
            heapq.heappush(pq, (float(dem_filled[nr, nc]), nr, nc))

# D8 Flow Direction & Topological Accumulation
print("Computing D8 flow directions and accumulation...", flush=True)
flow_to = np.full((NY, NX), -1, dtype=np.int32)
in_deg = np.zeros((NY, NX), dtype=np.int32)

for r in range(1, NY - 1):
    for c in range(1, NX - 1):
        if not valid[r, c]:
            continue
        if flood_parent[r, c] >= 0:
            best_target = int(flood_parent[r, c])
        else:
            e0 = dem_filled[r, c]
            best_slope = 0.0
            best_target = -1
            for dr, dc, dist in DIRS:
                nr, nc = r + dr, c + dc
                if not valid[nr, nc]:
                    continue
                slope = (e0 - dem_filled[nr, nc]) / dist
                if slope > best_slope:
                    best_slope = slope
                    best_target = nr * NX + nc
        if best_target >= 0:
            flow_to[r, c] = best_target
            in_deg[best_target // NX, best_target % NX] += 1

acc = np.ones((NY, NX), dtype=np.int32)
acc[~valid] = 0
queue = [(r, c) for r in range(NY) for c in range(NX) if valid[r, c] and in_deg[r, c] == 0]
head = 0
while head < len(queue):
    r, c = queue[head]
    head += 1
    t = flow_to[r, c]
    if t >= 0:
        tr, tc = t // NX, t % NX
        acc[tr, tc] += acc[r, c]
        in_deg[tr, tc] -= 1
        if in_deg[tr, tc] == 0:
            queue.append((tr, tc))

# Extract drainage segments with upstream area >= 2.0 km2 (200 cells at 100m x 100m)
MIN_ACC = 200
segments = []
total_len_m = 0.0
max_acc = int(np.max(acc))

for r in range(1, NY - 1):
    for c in range(1, NX - 1):
        if acc[r, c] < MIN_ACC:
            continue
        t = flow_to[r, c]
        if t < 0:
            continue
        tr, tc = t // NX, t % NX
        x0 = (IX_MIN * 1000.0) + (c + 0.5) * CELL_M
        y0 = (IY_MIN * 1000.0) + (r + 0.5) * CELL_M
        x1 = (IX_MIN * 1000.0) + (tc + 0.5) * CELL_M
        y1 = (IY_MIN * 1000.0) + (tr + 0.5) * CELL_M
        z0 = float(dem[r, c])
        z1 = float(dem[tr, tc])
        total_len_m += math.hypot(x1 - x0, y1 - y0)
        segments.append([round(x0, 1), round(y0, 1), round(z0, 2), round(x1, 1), round(y1, 1), round(z1, 2), int(acc[r, c])])

out = {
    "source": "Copernicus GLO-30 DEM (D8 flow accumulation, 100 m grid)",
    "cell_m": CELL_M,
    "min_upstream_km2": MIN_ACC * (CELL_M * CELL_M) / 1e6,
    "max_upstream_km2": round(max_acc * (CELL_M * CELL_M) / 1e6, 2),
    "segment_count": len(segments),
    "total_length_km": round(total_len_m / 1000.0, 2),
    "segments": segments
}
with open("web/data/watershed.json", "w") as f:
    json.dump(out, f)

print(f"Saved web/data/watershed.json | segments={len(segments)} | total_km={out['total_length_km']} | max_basin={out['max_upstream_km2']} km2 | size_kb={os.path.getsize('web/data/watershed.json')/1024:.1f}", flush=True)
