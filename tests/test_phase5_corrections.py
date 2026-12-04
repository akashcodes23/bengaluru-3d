"""
Phase 5 Corrections Live Measurement Script (A1, A2, A3, A5, A6)
Runs headed Chrome with --disable-frame-rate-limit --disable-gpu-vsync
"""
import asyncio
import json
import os
import statistics
import time
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
BASE_URL = "http://localhost:8000"
DOCS_SCREENSHOTS = "/Users/akashgpatil/bengaluru-3d/docs/screenshots"
os.makedirs(DOCS_SCREENSHOTS, exist_ok=True)

CHROME_ARGS = [
    "--disable-frame-rate-limit",
    "--disable-gpu-vsync",
    "--enable-webgl",
    "--ignore-gpu-blocklist",
    "--use-gl=angle",
    "--use-angle=metal",
]

def save_compressed_jpeg(src_png, dest_jpg, max_size_kb=300):
    im = Image.open(src_png)
    rgb = im.convert("RGB")
    quality = 85
    rgb.save(dest_jpg, "JPEG", quality=quality, optimize=True)
    while os.path.getsize(dest_jpg) > max_size_kb * 1024 and quality > 30:
        quality -= 5
        rgb.save(dest_jpg, "JPEG", quality=quality, optimize=True)
    mtime = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(dest_jpg)))
    size_kb = os.path.getsize(dest_jpg) / 1024
    return size_kb, mtime

async def wait_chunks_settled(page, timeout_s=15):
    start = time.time()
    while time.time() - start < timeout_s:
        settled = await page.evaluate("""() => {
            const loadedEl = document.querySelector('#chunks-loaded');
            if (!loadedEl) return false;
            const text = loadedEl.textContent || '';
            const parts = text.split('/');
            if (parts.length !== 2) return false;
            const a = parseInt(parts[0].trim(), 10);
            const b = parseInt(parts[1].trim(), 10);
            return b > 0 && a >= b;
        }""")
        if settled:
            await asyncio.sleep(0.1)
            return True
        await asyncio.sleep(0.1)
    return False

async def measure_raf_300(page):
    return await page.evaluate("""() => {
        return new Promise(resolve => {
            const deltas = [];
            let last = performance.now();
            function step(now) {
                deltas.push(now - last);
                last = now;
                if (deltas.length >= 301) {
                    deltas.shift();
                    const sorted = [...deltas].sort((a, b) => a - b);
                    const avg = deltas.reduce((s, v) => s + v, 0) / deltas.length;
                    const p95 = sorted[Math.floor(sorted.length * 0.95)];
                    const info = window.renderer.info.render;
                    resolve({ avg, p95, calls: info.calls, triangles: info.triangles });
                    return;
                }
                requestAnimationFrame(step);
            }
            requestAnimationFrame(step);
        });
    }""")

async def setup_scene(page, cam_pos=None, target=None, time_str="12:00", weather="clear", water=True, beacons=True, traffic=True, shadows=False):
    if time_str:
        h, m = map(int, time_str.split(":"))
        await page.evaluate(f"window.setTimeByClock({h}, {m})")
    if cam_pos and target:
        await page.evaluate(f"""() => {{
            window.camera.position.set({cam_pos[0]}, {cam_pos[1]}, {cam_pos[2]});
            window.controls.target.set({target[0]}, {target[1]}, {target[2]});
            window.controls.update();
        }}""")
    await page.evaluate(f"""() => {{
        const ws = document.querySelector('#weather-select');
        if (ws && ws.value !== '{weather}') {{
            ws.value = '{weather}';
            ws.dispatchEvent(new Event('change', {{ bubbles: true }}));
        }}
        const wt = document.querySelector('#water-shader-toggle');
        if (wt && wt.checked !== {str(water).lower()}) {{
            wt.click();
        }}
        const bt = document.querySelector('#beacons-toggle');
        if (bt && bt.checked !== {str(beacons).lower()}) {{
            bt.click();
        }}
        const tt = document.querySelector('#traffic-toggle');
        if (tt && tt.checked !== {str(traffic).lower()}) {{
            tt.click();
        }}
        const st = document.querySelector('#shadows-toggle');
        if (st && st.checked !== {str(shadows).lower()}) {{
            st.click();
        }}
    }}""")
    await asyncio.sleep(0.35)

async def run_a1(browser):
    print("\n================ A1: FRAME COST (5 FRESH RUNS PER STATE, 300 FRAMES EACH) ================")
    # Lake view at g_2_1.json: ground ~895m. Camera 180m above lake, looking at centroid (2702.3, -1437.8)
    lake_cam = [2702.3, 895.0 + 180.0, -1437.8 + 220.0]
    lake_tgt = [2702.3, 895.0, -1437.8]

    # UB City night view: UB City is roughly x=-700, z=-300, ground ~918m
    ub_cam = [-450.0, 918.0 + 180.0, -50.0]
    ub_tgt = [-720.0, 918.0 + 40.0, -320.0]

    # All-on vs all-off at 21:00 at 300m with a lake and tall buildings in view
    combo_cam = [2400.0, 895.0 + 300.0, -1100.0]
    combo_tgt = [2702.3, 895.0, -1437.8]

    # 150m & 300m rain cameras (city center / UB City)
    rain_150_cam = [-400.0, 918.0 + 150.0, 0.0]
    rain_150_tgt = [-700.0, 918.0 + 20.0, -300.0]
    rain_300_cam = [-400.0, 918.0 + 300.0, 0.0]
    rain_300_tgt = [-700.0, 918.0 + 20.0, -300.0]

    scenarios = [
        ("Rain 150m 12:00 OFF", rain_150_cam, rain_150_tgt, "12:00", "clear", True, True, True, False),
        ("Rain 150m 12:00 ON",  rain_150_cam, rain_150_tgt, "12:00", "rain",  True, True, True, False),
        ("Rain 150m 21:00 OFF", rain_150_cam, rain_150_tgt, "21:00", "clear", True, True, True, False),
        ("Rain 150m 21:00 ON",  rain_150_cam, rain_150_tgt, "21:00", "rain",  True, True, True, False),
        ("Rain 300m 12:00 OFF", rain_300_cam, rain_300_tgt, "12:00", "clear", True, True, True, False),
        ("Rain 300m 12:00 ON",  rain_300_cam, rain_300_tgt, "12:00", "rain",  True, True, True, False),
        ("Rain 300m 21:00 OFF", rain_300_cam, rain_300_tgt, "21:00", "clear", True, True, True, False),
        ("Rain 300m 21:00 ON",  rain_300_cam, rain_300_tgt, "21:00", "rain",  True, True, True, False),
        ("Default 12:00 Clear", None, None, "12:00", "clear", True, True, True, False),
        ("Default 12:00 Mist",  None, None, "12:00", "mist",  True, True, True, False),
        ("Default 12:00 Fog",   None, None, "12:00", "fog",   True, True, True, False),
        ("Lake 12:00 Water OFF", lake_cam, lake_tgt, "12:00", "clear", False, True, True, False),
        ("Lake 12:00 Water ON",  lake_cam, lake_tgt, "12:00", "clear", True,  True, True, False),
        ("UB City 21:00 Beacons OFF", ub_cam, ub_tgt, "21:00", "clear", True, False, True, False),
        ("UB City 21:00 Beacons ON",  ub_cam, ub_tgt, "21:00", "clear", True, True,  True, False),
        ("Combo 300m 21:00 ALL OFF", combo_cam, combo_tgt, "21:00", "clear", False, False, False, False),
        ("Combo 300m 21:00 ALL ON",  combo_cam, combo_tgt, "21:00", "rain",  True,  True,  True,  False),
    ]

    results = {}
    context = await browser.new_context(viewport={"width": 1440, "height": 900})
    for label, cam, tgt, tstr, w, wat, bea, traf, shad in scenarios:
        avgs, p95s, calls_l, tris_l = [], [], [], []
        run_idx = 0
        attempts = 0
        while run_idx < 5 and attempts < 10:
            attempts += 1
            page = await context.new_page()
            try:
                async def _one_run():
                    await page.goto(BASE_URL, wait_until="domcontentloaded", timeout=10000)
                    await wait_chunks_settled(page, timeout_s=10)
                    await setup_scene(page, cam, tgt, tstr, w, wat, bea, traf, shad)
                    await wait_chunks_settled(page, timeout_s=8)
                    return await measure_raf_300(page)
                res = await asyncio.wait_for(_one_run(), timeout=25.0)
                avgs.append(res["avg"])
                p95s.append(res["p95"])
                calls_l.append(res["calls"])
                tris_l.append(res["triangles"])
                run_idx += 1
            except Exception as e:
                print(f"  [retry {label} attempt {attempts}: {type(e).__name__}]", flush=True)
            finally:
                await page.close()
        med_avg = statistics.median(avgs)
        med_p95 = statistics.median(p95s)
        spread_avg = max(avgs) - min(avgs)
        spread_p95 = max(p95s) - min(p95s)
        med_calls = int(statistics.median(calls_l))
        med_tris = int(statistics.median(tris_l))
        results[label] = {
            "med_avg": med_avg, "med_p95": med_p95,
            "min_avg": min(avgs), "max_avg": max(avgs),
            "spread_avg": spread_avg, "spread_p95": spread_p95,
            "calls": med_calls, "tris": med_tris
        }
        print(f"{label:28s} | med_avg={med_avg:6.2f}ms (spread {spread_avg:5.2f}ms [{min(avgs):.2f}-{max(avgs):.2f}]) | med_p95={med_p95:6.2f}ms | calls={med_calls:3d} | tris={med_tris:9,d}", flush=True)
    await context.close()
    return results

async def run_a2(browser):
    print("\n================ A2: RAIN PROOF (TRULY ISOLATED) ================")
    context = await browser.new_context(viewport={"width": 1440, "height": 900})
    page = await context.new_page()
    await page.goto(BASE_URL, wait_until="domcontentloaded")
    await wait_chunks_settled(page)
    await setup_scene(page, [-400, 918 + 150, 0], [-700, 918 + 20, -300], "12:00", "rain", False, False, False, False)

    # Isolate rainGroup: black background, hide all other children, fog off, weather tint off, hide HTML HUD
    await page.evaluate("""() => {
        window.scene.background = new window.THREE.Color(0x000000);
        window.scene.fog = null;
        window.scene.children.forEach(c => {
            c.visible = (c === window.rainGroup);
        });
        window.weatherUniforms.uWeatherType.value = 0.0;
        window.weatherUniforms.uFogDensity.value = 0.0;
        // Hide all HTML HUD elements so only the WebGL canvas is visible
        const canvas = window.renderer.domElement;
        document.querySelectorAll('body > *').forEach(el => {
            if (el !== canvas && !el.contains(canvas)) {
                el.style.display = 'none';
            } else if (el.contains(canvas) && el !== canvas) {
                Array.from(el.children).forEach(child => {
                    if (child !== canvas && !child.contains(canvas)) child.style.display = 'none';
                });
            }
        });
    }""")

    for alt in [30, 150, 300]:
        await page.evaluate(f"""() => {{
            window.camera.position.set(-400, 918 + {alt}, 0);
            window.controls.target.set(-700, 918 + {alt} * 0.2, -300);
            window.controls.update();
            window.renderer.render(window.scene, window.camera);
        }}""")
        await asyncio.sleep(0.25)
        tmp_png = f"/tmp/rain_iso_{alt}m.png"
        await page.screenshot(path=tmp_png)
        im = Image.open(tmp_png).convert("RGB")
        arr = np.array(im)
        non_black = int(np.sum(np.any(arr > 15, axis=2)))
        # Count frustum streaks
        streaks = await page.evaluate("""() => {
            if (!window.rainMesh) return 0;
            const cam = window.camera;
            cam.updateMatrixWorld();
            const projScreenMatrix = new window.THREE.Matrix4();
            projScreenMatrix.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
            const frustum = new window.THREE.Frustum();
            frustum.setFromProjectionMatrix(projScreenMatrix);
            const offsets = window.rainMesh.geometry.attributes.aOffset.array;
            const count = window.rainMesh.geometry.instanceCount;
            const boxSize = 2400;
            const boxHeight = 1200;
            let inFrustum = 0;
            const p = new window.THREE.Vector3();
            for (let i = 0; i < count; i++) {
                const ox = offsets[i * 3];
                const oy = offsets[i * 3 + 1];
                const oz = offsets[i * 3 + 2];
                // wrap around camera
                const wx = cam.position.x + (((ox - cam.position.x) % boxSize + boxSize) % boxSize) - boxSize * 0.5;
                const wy = cam.position.y + (((oy - cam.position.y) % boxHeight + boxHeight) % boxHeight) - boxHeight * 0.5;
                const wz = cam.position.z + (((oz - cam.position.z) % boxSize + boxSize) % boxSize) - boxSize * 0.5;
                p.set(wx, wy, wz);
                if (frustum.containsPoint(p)) inFrustum++;
            }
            return inFrustum;
        }""")
        dest_jpg = os.path.join(DOCS_SCREENSHOTS, f"phase5_corr_rain_isolated_{alt}m.jpg")
        kb, mtime = save_compressed_jpeg(tmp_png, dest_jpg)
        print(f"Altitude {alt:3d}m | streaks_in_frustum={streaks:4d} | non_black_pixels={non_black:7,d} | saved={dest_jpg} ({kb:.1f} KB, mtime={mtime})")
    await context.close()

async def run_a3(browser):
    print("\n================ A3: WET ROAD (ROADS ONLY, NIGHT) ================")
    context = await browser.new_context(viewport={"width": 1440, "height": 900})
    page = await context.new_page()
    await page.goto(BASE_URL, wait_until="domcontentloaded")
    await wait_chunks_settled(page)
    # Camera looking at roads near city center at night
    await setup_scene(page, [-500, 918 + 80, -100], [-650, 918, -250], "21:00", "clear", False, False, False, False)
    await wait_chunks_settled(page)

    # Hide buildings and traffic, keep roads (groundGroup & terrainGroup)
    await page.evaluate("""() => {
        window.buildingGroup.visible = false;
        window.trafficGroup.visible = false;
    }""")
    await asyncio.sleep(0.3)
    clear_png = "/tmp/wet_road_clear.png"
    await page.screenshot(path=clear_png)

    # Toggle rain ON via UI
    await page.evaluate("""() => {
        const ws = document.querySelector('#weather-select');
        ws.value = 'rain';
        ws.dispatchEvent(new Event('change', { bubbles: true }));
        window.buildingGroup.visible = false;
        window.trafficGroup.visible = false;
    }""")
    await asyncio.sleep(0.5)
    rain_png = "/tmp/wet_road_rain.png"
    await page.screenshot(path=rain_png)

    # Compute luminance stats (exclude HUD overlay by cropping central road area 300:1100 x 200:750)
    im_c = np.array(Image.open(clear_png).convert("RGB"))[200:750, 300:1100]
    im_r = np.array(Image.open(rain_png).convert("RGB"))[200:750, 300:1100]
    lum_c = 0.2126 * im_c[:,:,0] + 0.7152 * im_c[:,:,1] + 0.0722 * im_c[:,:,2]
    lum_r = 0.2126 * im_r[:,:,0] + 0.7152 * im_r[:,:,1] + 0.0722 * im_r[:,:,2]
    p95_c = np.percentile(lum_c, 95)
    above_p95_c = float(np.mean(lum_c > p95_c) * 100.0)
    above_p95_r = float(np.mean(lum_r > p95_c) * 100.0)

    c_jpg = os.path.join(DOCS_SCREENSHOTS, "phase5_corr_wet_road_clear.jpg")
    r_jpg = os.path.join(DOCS_SCREENSHOTS, "phase5_corr_wet_road_rain.jpg")
    kb1, mt1 = save_compressed_jpeg(clear_png, c_jpg)
    kb2, mt2 = save_compressed_jpeg(rain_png, r_jpg)
    print(f"Clear Night Roads | mean_lum={np.mean(lum_c):.2f} | max_lum={np.max(lum_c):.2f} | p95_thresh={p95_c:.2f} | >p95_share={above_p95_c:.2f}% | {c_jpg} ({kb1:.1f}KB, {mt1})")
    print(f"Rain  Night Roads | mean_lum={np.mean(lum_r):.2f} | max_lum={np.max(lum_r):.2f} | p95_thresh={p95_c:.2f} | >p95_share={above_p95_r:.2f}% | {r_jpg} ({kb2:.1f}KB, {mt2})")
    await context.close()

async def run_a5(browser):
    print("\n================ A5: WATER CLOSE-UP (TWO LAKES) ================")
    lakes = [
        ("Lake 1 (g_2_1)", [2702.3, 895.0 + 180.0, -1437.8 + 200.0], [2702.3, 895.0, -1437.8], "phase5_corr_water_1_comp.jpg"),
        ("Lake 2 (g_-3_4)", [-2220.9, 918.0 + 180.0, -4231.9 + 200.0], [-2220.9, 918.0, -4231.9], "phase5_corr_water_2_comp.jpg"),
    ]
    for name, cam, tgt, fname in lakes:
        context = await browser.new_context(viewport={"width": 1440, "height": 900})
        page = await context.new_page()
        await page.goto(BASE_URL, wait_until="domcontentloaded")
        await wait_chunks_settled(page)
        await setup_scene(page, cam, tgt, "12:00", "clear", True, True, True, False)
        await wait_chunks_settled(page)
        await asyncio.sleep(0.5)

        on_t0 = f"/tmp/{fname}_t0.png"
        on_t2 = f"/tmp/{fname}_t2.png"
        off_png = f"/tmp/{fname}_off.png"
        await page.screenshot(path=on_t0)
        await asyncio.sleep(2.0)
        await page.screenshot(path=on_t2)

        # Toggle water shader OFF via UI
        await page.evaluate("document.querySelector('#water-shader-toggle').click()")
        await asyncio.sleep(0.4)
        await page.screenshot(path=off_png)

        # Define lake mask: pixels in crop [200:750, 300:1100] where Blue channel exceeds Red by >= 20 and B >= 80
        # (water is painted #0284c7 / sky-blue, whereas ground/roads are dark slate/charcoal/green)
        arr0 = np.array(Image.open(on_t0).convert("RGB"))[200:750, 300:1100].astype(np.int16)
        arr2 = np.array(Image.open(on_t2).convert("RGB"))[200:750, 300:1100].astype(np.int16)
        arr_off = np.array(Image.open(off_png).convert("RGB"))[200:750, 300:1100].astype(np.int16)

        mask = (arr_off[:,:,2] - arr_off[:,:,0] >= 20) & (arr_off[:,:,2] >= 80)
        mask_pct = float(np.mean(mask) * 100.0)
        diff_inside = float(np.mean(np.abs(arr2[mask] - arr0[mask]))) if np.any(mask) else 0.0

        # Side-by-side crop (left half ON, right half OFF)
        h, w, _ = arr0.shape
        comp = np.concatenate([arr0[:, :w//2].astype(np.uint8), arr_off[:, w//2:].astype(np.uint8)], axis=1)
        comp_png = f"/tmp/{fname}_sidebyside.png"
        Image.fromarray(comp).save(comp_png)
        dest_jpg = os.path.join(DOCS_SCREENSHOTS, fname)
        kb, mtime = save_compressed_jpeg(comp_png, dest_jpg)
        print(f"{name:16s} | mask_rule='B-R>=20 & B>=80' | mask_coverage={mask_pct:5.2f}% | 2s_diff_inside_mask={diff_inside:6.3f} | saved={dest_jpg} ({kb:.1f}KB, {mtime})")
        await context.close()

async def run_a6(browser):
    print("\n================ A6: DEFAULTS & DEFAULT SCREENSHOTS ================")
    for vp_name, vp in [("1440x900", {"width": 1440, "height": 900}), ("390x844", {"width": 390, "height": 844})]:
        context = await browser.new_context(viewport=vp)
        page = await context.new_page()
        await page.goto(BASE_URL, wait_until="domcontentloaded")
        await wait_chunks_settled(page)
        state = await page.evaluate("""() => ({
            weather: document.querySelector('#weather-select')?.value,
            water: document.querySelector('#water-shader-toggle')?.checked,
            beacons: document.querySelector('#beacons-toggle')?.checked,
            traffic: document.querySelector('#traffic-toggle')?.checked,
            shadows: document.querySelector('#shadows-toggle')?.checked,
            tours: window.TOURS_ENABLED
        })""")
        print(f"Defaults at {vp_name}: {state}")
        if vp_name == "1440x900":
            for tstr, fname in [("12:00", "phase5_corr_default_1200.jpg"), ("21:00", "phase5_corr_default_2100.jpg")]:
                h, m = map(int, tstr.split(":"))
                await page.evaluate(f"window.setTimeByClock({h}, {m})")
                await asyncio.sleep(0.4)
                tmp = f"/tmp/{fname}.png"
                await page.screenshot(path=tmp)
                dest = os.path.join(DOCS_SCREENSHOTS, fname)
                kb, mt = save_compressed_jpeg(tmp, dest)
                print(f"Default view {tstr} saved: {dest} ({kb:.1f} KB, mtime={mt})")
        await context.close()

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            executable_path=CHROME_BIN,
            headless=False,
            args=CHROME_ARGS,
        )
        await run_a1(browser)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
