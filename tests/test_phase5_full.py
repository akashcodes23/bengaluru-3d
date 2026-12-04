"""
Comprehensive Phase 5 Live Verification Suite
Executes live measurements and captures images for:
5A: Weather states (Clear, Mist, Fog, Monsoon rain) at 12:00 and 21:00 at Default View and Manyata (altitude 600m)
    - Captures screenshots
    - Measures avg and p95 rAF deltas (vsync off)
    - Records draw call deltas and rain instance count
    - Verifies 0 console errors
5B: Lake water shader
    - Water Body 1: g_2_1, class lake, area 333,094.5 m² (Halasuru/Ulsoor coords ~12.9846, 77.6195)
    - Water Body 2: g_-3_4, class reservoir, area 120,775.5 m² (Sankey Tank coords ~13.0099, 77.5741)
    - Close-up and oblique captures at 12:00, 17:30, 21:00
    - Measures frame cost and verifies 1x and 3x elevation seating
5C: Rooftop aviation beacons
    - Night screenshot with blinking beacons
    - Total beacon count and source breakdown
    - Live scene seating check at 1x and 3x
5D: Draw-call matrix for each feature toggled alone
"""

import asyncio
import json
import os
import time
from playwright.async_api import async_playwright

EXECUTABLE = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
ARTIFACT_DIR = "/Users/akashgpatil/.gemini/antigravity/brain/86fc38d5-d7fe-45d5-8c7f-3089d5a9f7c1"
BASE_URL = "http://localhost:8000"

async def measure_raf(page, duration_ms=2500):
    """Measures requestAnimationFrame deltas for a specified duration."""
    return await page.evaluate(f"""() => {{
        return new Promise(resolve => {{
            const deltas = [];
            let last = performance.now();
            const start = last;
            function step(now) {{
                deltas.push(now - last);
                last = now;
                if (now - start < {duration_ms}) {{
                    requestAnimationFrame(step);
                }} else {{
                    deltas.shift(); // remove first delta
                    deltas.sort((a, b) => a - b);
                    const avg = deltas.reduce((a, b) => a + b, 0) / deltas.length;
                    const p95 = deltas[Math.floor(deltas.length * 0.95)] || avg;
                    const max = deltas[deltas.length - 1] || avg;
                    const gt33 = deltas.filter(d => d > 33.3).length;
                    resolve({{ avg, p95, max, gt33, count: deltas.length }});
                }}
            }}
            requestAnimationFrame(step);
        }});
    }}""")

async def get_scene_stats(page):
    return await page.evaluate("""() => {
        return {
            drawCalls: renderer.info.render.calls,
            triangles: renderer.info.render.triangles,
            fps: document.getElementById("fps") ? document.getElementById("fps").textContent : "",
            chunks: document.getElementById("chunk-count") ? document.getElementById("chunk-count").textContent : "",
            buildings: document.getElementById("building-count") ? document.getElementById("building-count").textContent : "",
            rainCount: window.rainMesh ? window.rainMesh.geometry.instanceCount : 0,
            beaconsCount: window.beaconsPoints ? window.beaconsPoints.geometry.attributes.position.count : 0,
        };
    }""")

async def run_verification():
    print("=== STARTING PHASE 5 COMPREHENSIVE LIVE VERIFICATION ===")
    results = {}

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            executable_path=EXECUTABLE,
            headless=True,
            args=[
                "--enable-webgl",
                "--ignore-gpu-blocklist",
                "--use-gl=angle",
                "--use-angle=metal",
                "--disable-gpu-vsync"
            ]
        )
        context = await browser.new_context(viewport={"width": 1280, "height": 800})
        page = await context.new_page()

        page_errors = []
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        # ---------------------------------------------------------
        # SECTION 5A: Weather States
        # ---------------------------------------------------------
        print("\n--- 5A: Weather States at Default View and Manyata ---")
        results["weather"] = {}

        # 1. Default view (Vidhana Soudha area)
        for weather in ["clear", "mist", "fog", "rain"]:
            for time_str, time_hour in [("1200", 12.0), ("2100", 21.0)]:
                # Navigate
                url = f"{BASE_URL}/#radius=2&weather={weather}"
                await page.goto(url)
                await page.wait_for_timeout(2500)
                await page.evaluate(f"window.setTimeByClock({int(time_hour)}, 0);")
                await page.wait_for_timeout(1000)

                # Measure rAF
                raf = await measure_raf(page, 2000)
                stats = await get_scene_stats(page)

                img_name = f"phase5_weather_{weather}_{time_str}_default.png"
                img_path = os.path.join(ARTIFACT_DIR, img_name)
                await page.screenshot(path=img_path)
                mtime = os.path.getmtime(img_path)
                size_kb = os.path.getsize(img_path) / 1024

                key = f"{weather}_{time_str}_default"
                results["weather"][key] = {
                    "image": img_name,
                    "mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mtime)),
                    "size_kb": round(size_kb, 1),
                    "avg_ms": round(raf["avg"], 2),
                    "p95_ms": round(raf["p95"], 2),
                    "calls": stats["drawCalls"],
                    "triangles": stats["triangles"],
                    "rainCount": stats["rainCount"]
                }
                print(f"[{key}] avg: {raf['avg']:.2f}ms, p95: {raf['p95']:.2f}ms, calls: {stats['drawCalls']}, rain: {stats['rainCount']}, img: {img_name} ({size_kb:.1f} KB)")

        # 2. Manyata 600m view (?focus=13.0475,77.6207&altitude=600)
        for weather in ["clear", "mist", "fog", "rain"]:
            for time_str, time_hour in [("1200", 12.0), ("2100", 21.0)]:
                url = f"{BASE_URL}/?focus=13.0475,77.6207&altitude=600#radius=2&weather={weather}"
                await page.goto(url)
                await page.wait_for_timeout(3000)
                await page.evaluate(f"window.setTimeByClock({int(time_hour)}, 0);")
                await page.wait_for_timeout(1000)

                raf = await measure_raf(page, 2000)
                stats = await get_scene_stats(page)

                img_name = f"phase5_weather_{weather}_{time_str}_manyata600.png"
                img_path = os.path.join(ARTIFACT_DIR, img_name)
                await page.screenshot(path=img_path)
                mtime = os.path.getmtime(img_path)
                size_kb = os.path.getsize(img_path) / 1024

                key = f"{weather}_{time_str}_manyata600"
                results["weather"][key] = {
                    "image": img_name,
                    "mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mtime)),
                    "size_kb": round(size_kb, 1),
                    "avg_ms": round(raf["avg"], 2),
                    "p95_ms": round(raf["p95"], 2),
                    "calls": stats["drawCalls"],
                    "triangles": stats["triangles"],
                    "rainCount": stats["rainCount"]
                }
                print(f"[{key}] avg: {raf['avg']:.2f}ms, p95: {raf['p95']:.2f}ms, calls: {stats['drawCalls']}, rain: {stats['rainCount']}, img: {img_name} ({size_kb:.1f} KB)")

        # ---------------------------------------------------------
        # SECTION 5B: Lake Water Shader
        # ---------------------------------------------------------
        print("\n--- 5B: Lake Water Shader Verification ---")
        results["water"] = {}

        # Water Body 1: g_2_1 lake (area 333,094.5 m²) at lat 12.9846, lon 77.6195
        # Water Body 2: g_-3_4 reservoir (area 120,775.5 m²) at lat 13.0099, lon 77.5741
        lakes_info = [
            {"id": "g_2_1_poly_lake", "class": "lake", "area_m2": 333094.5, "lat": 12.9846, "lon": 77.6195, "name": "water_body_1"},
            {"id": "g_-3_4_poly_reservoir", "class": "reservoir", "area_m2": 120775.5, "lat": 13.0099, "lon": 77.5741, "name": "water_body_2"},
        ]

        for lake in lakes_info:
            for time_str, time_hour in [("1200", 12.0), ("1730", 17.5), ("2100", 21.0)]:
                # Close-up oblique view
                url = f"{BASE_URL}/?focus={lake['lat']},{lake['lon']}&altitude=450#radius=2"
                await page.goto(url)
                await page.wait_for_timeout(3000)
                await page.evaluate(f"""() => {{
                    window.setTimeByClock({int(time_hour)}, {int((time_hour % 1) * 60)});
                }}""")
                await page.wait_for_timeout(1000)

                raf = await measure_raf(page, 1500)
                stats = await get_scene_stats(page)

                img_name = f"phase5_water_{lake['name']}_{time_str}_closeup.png"
                img_path = os.path.join(ARTIFACT_DIR, img_name)
                await page.screenshot(path=img_path)
                mtime = os.path.getmtime(img_path)

                results["water"][f"{lake['name']}_{time_str}"] = {
                    "id": lake["id"],
                    "class": lake["class"],
                    "area_m2": lake["area_m2"],
                    "image": img_name,
                    "mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mtime)),
                    "avg_ms": round(raf["avg"], 2),
                    "calls": stats["drawCalls"]
                }
                print(f"[{lake['name']}_{time_str}] avg: {raf['avg']:.2f}ms, calls: {stats['drawCalls']}, img: {img_name}")

        # Seating test at 1x vs 3x exaggeration over water body 1 (no z-fighting)
        print("\nChecking water seating at 1x and 3x...")
        for ex in [1.0, 3.0]:
            await page.evaluate(f"window.updateVerticalExaggeration({ex});")
            await page.wait_for_timeout(2000)
            img_name = f"phase5_water_seating_{int(ex)}x.png"
            img_path = os.path.join(ARTIFACT_DIR, img_name)
            await page.screenshot(path=img_path)
            mtime = os.path.getmtime(img_path)
            print(f"[Water seating {ex}x] saved {img_name}")

        # ---------------------------------------------------------
        # SECTION 5C: Rooftop Aviation Beacons
        # ---------------------------------------------------------
        print("\n--- 5C: Rooftop Aviation Beacons Verification ---")
        url = f"{BASE_URL}/#radius=2"
        await page.goto(url)
        await page.wait_for_timeout(3000)
        # Set to night (21:00)
        await page.evaluate("window.setTimeByClock(21, 0);")
        await page.wait_for_timeout(1000)

        # Check beacon counts and source breakdown
        beacon_stats = await page.evaluate("""() => {
            const beacons = window.beaconsData || [];
            const counts = {};
            for (const b of beacons) {
                counts[b.source] = (counts[b.source] || 0) + 1;
            }
            return {
                total: beacons.length,
                counts: counts,
                active: window.beaconsPoints ? window.beaconsPoints.material.uniforms.uActive.value : -1
            };
        }""")
        print("Beacon Stats in live scene:", beacon_stats)

        # Night screenshot showing red blinking beacons
        beacon_img_name = "phase5_aviation_beacons_night.png"
        beacon_img_path = os.path.join(ARTIFACT_DIR, beacon_img_name)
        await page.screenshot(path=beacon_img_path)
        print(f"Captured beacons night screenshot: {beacon_img_name}")

        # Test live seating at 1x vs 3x for sample buildings
        # Building 1: UB City Tower (id 0_0#70, height 123.0m, x 116.15, north 27.24)
        # Building 2: WTC Bangalore (id -5_4#973, height 128.0m, x -4164.29, north 4501.66)
        seating_data = await page.evaluate("""async () => {
            const results = {};
            for (const ex of [1.0, 3.0]) {
                await window.updateVerticalExaggeration(ex);
                // Wait for beacons seating to update
                await new Promise(r => setTimeout(r, 600));

                const pts = window.beaconsPoints.geometry.attributes.position;
                const beacons = window.beaconsData;

                // Find UB Tower index
                const ubIdx = beacons.findIndex(b => b.id === "0_0#70");
                const ubY = pts.getY(ubIdx);
                const ubGround = await window.getTerrainElevationAtLocal(beacons[ubIdx].x, beacons[ubIdx].north);

                // Find WTC index
                const wtcIdx = beacons.findIndex(b => b.id === "-5_4#973");
                const wtcY = pts.getY(wtcIdx);
                const wtcGround = await window.getTerrainElevationAtLocal(beacons[wtcIdx].x, beacons[wtcIdx].north);

                results[ex] = {
                    ub: {
                        ground: ubGround,
                        height: beacons[ubIdx].height,
                        beaconY: ubY,
                        expectedY: ubGround * ex + beacons[ubIdx].height,
                        diff: Math.abs(ubY - (ubGround * ex + beacons[ubIdx].height))
                    },
                    wtc: {
                        ground: wtcGround,
                        height: beacons[wtcIdx].height,
                        beaconY: wtcY,
                        expectedY: wtcGround * ex + beacons[wtcIdx].height,
                        diff: Math.abs(wtcY - (wtcGround * ex + beacons[wtcIdx].height))
                    }
                };
            }
            return results;
        }""")
        print("Live Beacon Seating Measurements (1x and 3x):")
        print(json.dumps(seating_data, indent=2))
        results["beacons_seating"] = seating_data

        # ---------------------------------------------------------
        # SECTION 5D: Draw-call matrix for each feature toggled alone
        # ---------------------------------------------------------
        print("\n--- 5D: Draw-Call Matrix at Default View ---")
        url = f"{BASE_URL}/#radius=2"
        await page.goto(url)
        await page.wait_for_timeout(3000)
        await page.evaluate("window.setTimeByClock(21, 0);")
        await page.wait_for_timeout(1000)

        # Baseline: All features OFF
        await page.evaluate("""() => {
            window.setWeather("clear");
            document.querySelector("#water-shader-toggle").checked = false;
            window.weatherUniforms.uWaterShaderEnabled.value = 0.0;
            document.querySelector("#beacons-toggle").checked = false;
            window.beaconsGroup.visible = false;
        }""")
        await page.wait_for_timeout(800)
        base_stats = await get_scene_stats(page)
        base_raf = await measure_raf(page, 1500)

        # Feature 1: Mist alone
        await page.evaluate("""() => {
            window.setWeather("mist");
            window.weatherUniforms.uWaterShaderEnabled.value = 0.0;
            window.beaconsGroup.visible = false;
        }""")
        await page.wait_for_timeout(600)
        mist_stats = await get_scene_stats(page)
        mist_raf = await measure_raf(page, 1500)

        # Feature 2: Fog alone
        await page.evaluate("""() => {
            window.setWeather("fog");
            window.weatherUniforms.uWaterShaderEnabled.value = 0.0;
            window.beaconsGroup.visible = false;
        }""")
        await page.wait_for_timeout(600)
        fog_stats = await get_scene_stats(page)
        fog_raf = await measure_raf(page, 1500)

        # Feature 3: Rain alone
        await page.evaluate("""() => {
            window.setWeather("rain");
            window.weatherUniforms.uWaterShaderEnabled.value = 0.0;
            window.beaconsGroup.visible = false;
        }""")
        await page.wait_for_timeout(600)
        rain_stats = await get_scene_stats(page)
        rain_raf = await measure_raf(page, 1500)

        # Feature 4: Water shader alone
        await page.evaluate("""() => {
            window.setWeather("clear");
            window.weatherUniforms.uWaterShaderEnabled.value = 1.0;
            window.beaconsGroup.visible = false;
        }""")
        await page.wait_for_timeout(600)
        water_stats = await get_scene_stats(page)
        water_raf = await measure_raf(page, 1500)

        # Feature 5: Aviation beacons alone
        await page.evaluate("""() => {
            window.setWeather("clear");
            window.weatherUniforms.uWaterShaderEnabled.value = 0.0;
            window.beaconsGroup.visible = true;
            window.beaconsPoints.material.uniforms.uActive.value = 1.0;
        }""")
        await page.wait_for_timeout(600)
        beacons_stats = await get_scene_stats(page)
        beacons_raf = await measure_raf(page, 1500)

        # All features ON
        await page.evaluate("""() => {
            window.setWeather("rain");
            window.weatherUniforms.uWaterShaderEnabled.value = 1.0;
            window.beaconsGroup.visible = true;
            window.beaconsPoints.material.uniforms.uActive.value = 1.0;
        }""")
        await page.wait_for_timeout(600)
        all_stats = await get_scene_stats(page)
        all_raf = await measure_raf(page, 1500)

        results["matrix"] = {
            "baseline": {"calls": base_stats["drawCalls"], "triangles": base_stats["triangles"], "avg_ms": round(base_raf["avg"], 2), "p95_ms": round(base_raf["p95"], 2)},
            "mist_alone": {"calls": mist_stats["drawCalls"], "triangles": mist_stats["triangles"], "avg_ms": round(mist_raf["avg"], 2), "p95_ms": round(mist_raf["p95"], 2)},
            "fog_alone": {"calls": fog_stats["drawCalls"], "triangles": fog_stats["triangles"], "avg_ms": round(fog_raf["avg"], 2), "p95_ms": round(fog_raf["p95"], 2)},
            "rain_alone": {"calls": rain_stats["drawCalls"], "triangles": rain_stats["triangles"], "avg_ms": round(rain_raf["avg"], 2), "p95_ms": round(rain_raf["p95"], 2)},
            "water_alone": {"calls": water_stats["drawCalls"], "triangles": water_stats["triangles"], "avg_ms": round(water_raf["avg"], 2), "p95_ms": round(water_raf["p95"], 2)},
            "beacons_alone": {"calls": beacons_stats["drawCalls"], "triangles": beacons_stats["triangles"], "avg_ms": round(beacons_raf["avg"], 2), "p95_ms": round(beacons_raf["p95"], 2)},
            "all_on": {"calls": all_stats["drawCalls"], "triangles": all_stats["triangles"], "avg_ms": round(all_raf["avg"], 2), "p95_ms": round(all_raf["p95"], 2)},
        }

        print("\nDraw-Call Matrix:")
        print(json.dumps(results["matrix"], indent=2))

        print(f"\nTotal page errors encountered: {len(page_errors)}")
        results["errors"] = page_errors

        # Save summary JSON
        with open("phase5_verification_results.json", "w") as f:
            json.dump(results, f, indent=2)

        await browser.close()

if __name__ == "__main__":
    asyncio.run(run_verification())
