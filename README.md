<p align="center">
  <img src="web/logo-lockup.svg" alt="Bengaluru 3D — Built from open map data" width="380">
</p>

<p align="center">
  <strong>An open-data 3D urban explorer &amp; digital twin of Bengaluru Urban and Bengaluru Rural.</strong><br>
  ~2.1 million buildings · 30 m terrain · Namma Metro &amp; Cab View · DEM watershed · Real-time sun &amp; shadows — running in browser WebGL with zero backend or API keys.
</p>

<p align="center">
  <a href="https://bengaluru-3d.pages.dev"><strong>Explore Live App ↗</strong></a> &nbsp;·&nbsp;
  <a href="docs/TECHNICAL.md"><strong>Technical Architecture</strong></a> &nbsp;·&nbsp;
  <a href="DEPLOY.md"><strong>Deploy Guide</strong></a> &nbsp;·&nbsp;
  <a href="LICENSE-DATA.md"><strong>Data Licenses</strong></a>
</p>

---

<p align="center">
  <img src="docs/screenshots/showcase_day_central_kn.jpg" alt="Bengaluru 3D — Daytime view of Bengaluru Central with Kannada labels, Cubbon Park, Vidhana Soudha, and Chinnaswamy Stadium at 60 FPS" width="100%">
</p>

## Why Bengaluru 3D?

Navigation maps give you turn-by-turn directions on opaque tiles. **Bengaluru 3D** is an **open-data 3D city model** where the geometry, height provenance, terrain hydrology, and solar physics are inspectable:

- **Click any building (~2.1M footprints)** to inspect its height, footprint area, coordinates, and *exact height source* (OSM tag, `floors × 3.2 m`, GHSL 2018 raster, or area-based fallback), including unverified/rejected flags.
- **Scrub any date and time of day** (`Day / Golden / Night`) to see analytical NOAA sun angles, directional building shadows, procedural night windows, and illustrative weather states (Clear, Mist, Fog, Monsoon Rain).
- **Explore civic & terrain layers in 3D:** D8 surface drainage modelled from Copernicus 30 m elevation, Namma Metro (with first-person **Purple Line Cab View**), district & taluk boundaries, and **Kannada** place/lake labels.
- **Zero backend, zero proprietary APIs:** Pre-chunked static JSON (`5,495` 1 km v2 chunks) streamed on demand via Web Worker and hosted on Cloudflare Pages (`60 FPS` on Apple M4 Metal, `53–59 FPS` on iPhone).

---

## Coverage & Key Numbers

| Metric | Value | Notes |
|---|---:|---|
| **Geographic Scope** | **5,307.59 km²** | Bengaluru Urban (`2,189.91 km²`) + Bengaluru Rural (`2,302.91 km²`) — all 9 taluks + 2 km buffer |
| **Buildings** | **~2.1 million** (`2,164,622`) | Overture Maps `2026-10-21.0` masked to district + 2 km chunks (`5,495` v2 `c_*.json` files) |
| **Terrain** | **30 m** (`677.5–1,476.1 m`) | Copernicus GLO-30 DEM across all `5,495` chunks |
| **Namma Metro** | **102.79 route-km** | `88` unique operational stations (`80` elevated, `7` underground, `1` at-grade) + u/c & planned *(from original bbox)* |
| **Watershed (DEM)** | **2,797.18 km** | `23,640` D8 flow-accumulation segments (`max_basin = 1,838.56 km²`) |
| **Place & Lake Labels** | **2,832** places / **330** lakes | `2,367` places with OSM `name:kn` (supports Kannada-only mode) |
| **Web Deployment** | **6,385 files** (`311 MiB`) | Largest file `5.8 MiB` (`metro.json`), within Cloudflare Pages limits (`20,000` files / `25 MiB`) |

<p align="center">
  <img src="docs/screenshots/showcase_golden_lalbagh.jpg" alt="Bengaluru 3D — Golden hour over Lalbagh Botanical Garden and Lalbagh Tank water shader" width="100%">
</p>

<p align="center">
  <img src="docs/screenshots/showcase_night_rajajinagar.jpg" alt="Bengaluru 3D — Night view over Rajajinagar and Brigade Gateway with procedural window lighting, road traffic, and Kannada labels" width="100%">
</p>

---

## Interactive Features

- **Search & Fly-To:** Instant search across landmarks, Namma Metro stations, and all `2,832` neighbourhoods, towns, and villages (from Vidhana Soudha and Whitefield to Devanahalli, Nelamangala, Doddaballapura, Hoskote, and Anekal).
- **Namma Metro 3D + Purple Line Cab View:** Elevated viaducts (`8 m` assumed deck clearance), underground tunnels (`-12 m` assumed depth), under-construction/planned lines, and a rideable first-person **Cab View** (`1× / 2× / 4×`).
- **Walk Mode:** Click any street and choose **Walk here** to explore at `1.7 m` street-level eye height.
- **Hero Landmarks:** Procedural 3D models on real footprints for Vidhana Soudha, UB City, Kempegowda Airport T2, M. Chinnaswamy Stadium, Bangalore Palace, ISKCON Rajajinagar, and Tipu Sultan's Summer Palace.
- **Illustrative Layers (Clearly Labelled):** Animated road traffic (`1,000+` directional light points), rooftop aviation beacons (`>= 100 m` tagged/floor-count buildings), animated lake water shader (`>= 10,000 m²`), DEM watershed lines, and toggleable OSM district/taluk boundaries.

---

## Run Locally

```bash
git clone https://github.com/akashcodes23/bengaluru-3d.git
cd bengaluru-3d
python3 -m http.server 8000 --directory web
# Open http://localhost:8000
```

> Note: Pre-built chunk files under `web/data/` are gitignored because of repository size. To regenerate data locally from source datasets, see [docs/TECHNICAL.md](docs/TECHNICAL.md). To deploy your own static copy to Cloudflare Pages, see [DEPLOY.md](DEPLOY.md).

---

## Open Data Sources & Attribution

- **Buildings, Water & Roads:** [Overture Maps Foundation](https://overturemaps.org/) (`2026-10-21.0`, ODbL / CDLA Permissive 2.0)
- **Transit, Stations, Boundaries & Place Names:** [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL)
- **Building Height Raster:** European Commission JRC [GHSL GHS-BUILT-H R2023A](https://human-settlement.emergency.copernicus.eu/ghs_buH2023.php) (`100 m` source resampled to ~`90 m`, CC BY 4.0)
- **Elevation:** [Copernicus GLO-30 DEM](https://spacedata.copernicus.eu/collections/copernicus-digital-elevation-model) (`30 m`)
- **3D Rendering:** [Three.js](https://threejs.org/)

Full license notices and methodology disclaimers are in [LICENSE-DATA.md](LICENSE-DATA.md), [docs/TECHNICAL.md](docs/TECHNICAL.md), and the in-app **About & Data Sources** modal.
