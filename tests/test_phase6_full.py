"""
Phase 6 Comprehensive Live Verification Script (6A, 6B, 6C, 6D)
Runs headed Chrome with --disable-frame-rate-limit --disable-gpu-vsync
"""
import asyncio
import json
import math
import os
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
            const parts = (loadedEl.textContent || '').split('/');
            if (parts.length !== 2) return false;
            const a = parseInt(parts[0].trim(), 10);
            const b = parseInt(parts[1].trim(), 10);
            return b > 0 && a >= b;
        }""")
        if settled:
            await asyncio.sleep(0.25)
            return True
        await asyncio.sleep(0.15)
    return False

async def measure_raf(page, frames=120):
    return await page.evaluate(f"""() => {{
        return new Promise(resolve => {{
            const deltas = [];
            let last = performance.now();
            function step(now) {{
                deltas.push(now - last);
                last = now;
                if (deltas.length >= {frames + 1}) {{
                    deltas.shift();
                    const sorted = [...deltas].sort((a, b) => a - b);
                    const avg = deltas.reduce((s, v) => s + v, 0) / deltas.length;
                    const p95 = sorted[Math.floor(sorted.length * 0.95)];
                    resolve({{ avg, p95 }});
                    return;
                }}
                requestAnimationFrame(step);
            }}
            requestAnimationFrame(step);
        }});
    }}""")

async def run_6a(browser, errors):
    print("\n================ 6A: FOUR HERO LANDMARKS ================", flush=True)
    context = await browser.new_context(viewport={"width": 1440, "height": 900})
    page = await context.new_page()
    page.on("pageerror", lambda err: errors.append(f"6A pageerror: {err}"))
    page.on("console", lambda msg: errors.append(f"6A console.{msg.type}: {msg.text}") if msg.type == "error" else None)

    await page.goto(BASE_URL, wait_until="domcontentloaded")
    await wait_chunks_settled(page)
    await asyncio.sleep(1.0)

    stats = await page.evaluate("window.heroLandmarksManager?.getStats()")
    print("Hero Landmarks Stats:", json.dumps(stats, indent=2), flush=True)

    heroes = [
        ("chinnaswamy_stadium", [531.49, 803.07], 915.28, 180.0),
        ("bangalore_palace", [-280.22, 2986.29], 937.43, 120.0),
        ("iskcon_rajajinagar", [-4714.55, 4253.75], 906.17, 150.0),
        ("tipu_summer_palace", [-2281.72, -1350.29], 905.34, 100.0),
    ]

    for hid, (cx, cn), elev, offset in heroes:
        # Move camera close (< 300m for LOD hero detail)
        await page.evaluate(f"""() => {{
            window.camera.position.set({cx + offset}, {elev + offset * 0.65}, {-cn + offset});
            window.controls.target.set({cx}, {elev + 6}, {-cn});
            window.controls.update();
        }}""")
        await wait_chunks_settled(page)
        await asyncio.sleep(0.4)

        # Check seating at 1x and 3x
        seat_1x = await page.evaluate(f"""() => {{
            const item = window.heroLandmarksManager.landmarks.get('{hid}');
            return {{ posY: item.group.position.y, scaleY: item.group.scale.y, heroVis: item.heroGroup.visible, normVis: item.normalMesh.visible }};
        }}""")
        await page.evaluate("(() => { const s = document.querySelector('#vertical-exaggeration'); if (s) { s.value = '3'; s.dispatchEvent(new Event('input', {bubbles:true})); } })()")
        await asyncio.sleep(0.2)
        seat_3x = await page.evaluate(f"""() => {{
            const item = window.heroLandmarksManager.landmarks.get('{hid}');
            return {{ posY: item.group.position.y, scaleY: item.group.scale.y }};
        }}""")
        await page.evaluate("(() => { const s = document.querySelector('#vertical-exaggeration'); if (s) { s.value = '1'; s.dispatchEvent(new Event('input', {bubbles:true})); } })()")
        await asyncio.sleep(0.2)

        # LOD toggle pair (identical camera, only heroDetailEnabled changed)
        await page.evaluate("window.heroDetailEnabled = true")
        await asyncio.sleep(0.2)
        lod_on = await page.evaluate("({ calls: window.renderer.info.render.calls, tris: window.renderer.info.render.triangles })")
        await page.evaluate("window.heroDetailEnabled = false")
        await asyncio.sleep(0.2)
        lod_off = await page.evaluate("({ calls: window.renderer.info.render.calls, tris: window.renderer.info.render.triangles })")
        await page.evaluate("window.heroDetailEnabled = true")
        await asyncio.sleep(0.2)

        # Click center of screen to inspect landmark
        await page.mouse.click(720, 450)
        await asyncio.sleep(0.3)
        card = await page.evaluate("""() => ({
            visible: document.querySelector('#inspect-panel')?.style.display,
            name: document.querySelector('#inspect-name')?.textContent,
            badge: document.querySelector('#inspect-badge')?.textContent,
            height: document.querySelector('#inspect-height')?.textContent,
            source: document.querySelector('#inspect-source')?.textContent,
            heroNotice: document.querySelector('#inspect-hero-notice')?.textContent,
            link: document.querySelector('#inspect-link-anchor')?.href
        })""")
        print(f"Hero {hid}: 1x={seat_1x}, 3x={seat_3x}, LOD_ON={lod_on}, LOD_OFF={lod_off}", flush=True)
        print(f"  Inspect Card: {card}", flush=True)

        # Close-ups at 12:00, 17:30, 21:00
        for tstr, tag in [("12:00", "1200"), ("17:30", "1730"), ("21:00", "2100")]:
            h, m = map(int, tstr.split(":"))
            await page.evaluate(f"window.setTimeByClock({h}, {m})")
            await asyncio.sleep(0.3)
            tmp = f"/tmp/p6_6a_{hid}_{tag}.png"
            await page.screenshot(path=tmp)
            dest = os.path.join(DOCS_SCREENSHOTS, f"phase6_6a_{hid}_{tag}.jpg")
            kb, mt = save_compressed_jpeg(tmp, dest)
            print(f"  Screenshot {tstr}: {dest} ({kb:.1f} KB, mtime={mt})", flush=True)

    await context.close()

async def run_6b(browser, errors):
    print("\n================ 6B: RIDE THE TRAIN (CAB VIEW) ================", flush=True)
    context = await browser.new_context(viewport={"width": 1440, "height": 900})
    page = await context.new_page()
    page.on("pageerror", lambda err: errors.append(f"6B pageerror: {err}"))
    page.on("console", lambda msg: errors.append(f"6B console.{msg.type}: {msg.text}") if msg.type == "error" else None)

    await page.goto(BASE_URL, wait_until="domcontentloaded")
    await wait_chunks_settled(page)
    await page.evaluate("window.setTimeByClock(12, 0)")
    await asyncio.sleep(0.5)

    # Save pre-ride camera/settings
    pre = await page.evaluate("({ fov: window.camera.fov, near: window.camera.near, pos: window.camera.position.toArray() })")

    # Click Ride Purple Line button via UI
    await page.click("#metro-ride-btn")
    await asyncio.sleep(0.3)
    # Set 4x time-lapse via UI button
    await page.click(".ride-speed-btn[data-speed='4']")
    await asyncio.sleep(0.2)

    cab_check_1x = await page.evaluate("""() => {
        const tr = window.activeRideTrain;
        const st = window.camera.position.y;
        return { fov: window.camera.fov, near: window.camera.near, camY: st, eyeConst: window.CAB_EYE_HEIGHT_M, timelapseVis: document.querySelector('#metro-ride-timelapse')?.style.display };
    }""")
    print("Cab View Start (1x exagg):", cab_check_1x, flush=True)

    # Continuous run from Baiyappanahalli through portal, tunnel, exit portal
    elev_shots = {25: False, 50: False, 75: False}
    tunnel_shot = False
    exit_portal_shot = False
    t0 = time.time()
    while time.time() - t0 < 240:
        state = await page.evaluate("""() => {
            const tr = window.activeRideTrain;
            if (!tr) return null;
            const ov = document.querySelector('#metro-tunnel-overlay');
            const nxt = document.querySelector('#metro-ride-next-station')?.textContent;
            const loaded = document.querySelector('#chunk-count')?.textContent;
            return {
                dist: Math.round(tr.distance),
                total: Math.round(tr.track.length_m),
                inTunnel: ov && ov.style.opacity === '1',
                nextStation: nxt,
                loaded,
                camY: Number(window.camera.position.y.toFixed(2))
            };
        }""")
        if not state:
            break
        raf = await measure_raf(page, 60)
        print(f"  [t={time.time()-t0:5.1f}s] dist={state['dist']:5d}/{state['total']}m | inTunnel={state['inTunnel']} | {state['nextStation']} | chunks={state['loaded']} | rAF avg={raf['avg']:.2f}ms p95={raf['p95']:.2f}ms", flush=True)

        # Elevated stretch Baiyappanahalli (0m) to Portal (~6000m)
        if not state["inTunnel"] and not tunnel_shot:
            pct = (state["dist"] / 5800.0) * 100.0
            for milestone in [25, 50, 75]:
                if pct >= milestone and not elev_shots[milestone]:
                    tmp = f"/tmp/p6_6b_elev_{milestone}.png"
                    await page.screenshot(path=tmp)
                    dest = os.path.join(DOCS_SCREENSHOTS, f"phase6_6b_elev_{milestone}.jpg")
                    kb, mt = save_compressed_jpeg(tmp, dest)
                    print(f"  Saved elevated {milestone}%: {dest} ({kb:.1f} KB, mtime={mt})", flush=True)
                    elev_shots[milestone] = True

        if state["inTunnel"] and not tunnel_shot:
            tmp = "/tmp/p6_6b_tunnel.png"
            await page.screenshot(path=tmp)
            dest = os.path.join(DOCS_SCREENSHOTS, "phase6_6b_tunnel.jpg")
            kb, mt = save_compressed_jpeg(tmp, dest)
            print(f"  Saved tunnel overlay: {dest} ({kb:.1f} KB, mtime={mt})", flush=True)
            tunnel_shot = True

        if tunnel_shot and not state["inTunnel"] and not exit_portal_shot:
            await asyncio.sleep(1.5)
            tmp = "/tmp/p6_6b_exit.png"
            await page.screenshot(path=tmp)
            dest = os.path.join(DOCS_SCREENSHOTS, "phase6_6b_exit_portal.jpg")
            kb, mt = save_compressed_jpeg(tmp, dest)
            print(f"  Saved exit portal onward: {dest} ({kb:.1f} KB, mtime={mt})", flush=True)
            exit_portal_shot = True
            break
        await asyncio.sleep(1.0)

    # 3x exaggeration check in cab view
    await page.evaluate("(() => { const s = document.querySelector('#vertical-exaggeration'); if (s) { s.value = '3'; s.dispatchEvent(new Event('input', {bubbles:true})); } })()")
    await asyncio.sleep(0.3)
    cab_3x = await page.evaluate("window.camera.position.y")
    print(f"Cab View 3x exaggeration camY={cab_3x:.2f}m", flush=True)
    await page.evaluate("(() => { const s = document.querySelector('#vertical-exaggeration'); if (s) { s.value = '1'; s.dispatchEvent(new Event('input', {bubbles:true})); } })()")

    # Exit via Esc and verify restore
    await page.keyboard.press("Escape")
    await asyncio.sleep(0.3)
    post = await page.evaluate("({ active: !!window.activeRideTrain, fov: window.camera.fov, near: window.camera.near, pos: window.camera.position.toArray() })")
    print("Cab View Exit Restore:", {"pre": pre, "post": post}, flush=True)
    await context.close()

async def run_6c(browser, errors):
    print("\n================ 6C: STREET-LEVEL WALK MODE ================", flush=True)
    # 1. Check mobile hides walk button
    mob_ctx = await browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True)
    mob_page = await mob_ctx.new_page()
    await mob_page.goto(BASE_URL, wait_until="domcontentloaded")
    await wait_chunks_settled(mob_page)
    mob_walk_vis = await mob_page.evaluate("document.querySelector('#walk-here-btn')?.style.display")
    print("Mobile walk button display:", mob_walk_vis, flush=True)
    await mob_ctx.close()

    # 2. Desktop walk mode
    context = await browser.new_context(viewport={"width": 1440, "height": 900})
    page = await context.new_page()
    page.on("pageerror", lambda err: errors.append(f"6C pageerror: {err}"))
    page.on("console", lambda msg: errors.append(f"6C console.{msg.type}: {msg.text}") if msg.type == "error" else None)

    await page.goto(BASE_URL, wait_until="domcontentloaded")
    await wait_chunks_settled(page)
    await page.evaluate("window.setTimeByClock(12, 0)")
    await asyncio.sleep(0.4)

    # Proof avatar cannot be placed inside a footprint (Vidhana Soudha centroid [-416, 890])
    inside_attempt = await page.evaluate("window.startWalkMode(-416.0, 890.0)")
    print("Attempt startWalkMode inside building footprint (-416, 890):", inside_attempt, flush=True)

    # Walk 1: road near MG Road / Cubbon Park (-150, 500) -> walk ~200m
    pre_walk = await page.evaluate("({ pos: window.camera.position.toArray(), radius: document.querySelector('#radius')?.value, shadows: document.querySelector('#shadows-toggle')?.checked })")
    ok = await page.evaluate("window.startWalkMode(-150.0, 500.0)")
    await wait_chunks_settled(page)
    print("Walk 1 started:", ok, "HUD text:", await page.evaluate("document.querySelector('#walk-hud')?.textContent.trim()"), flush=True)

    # Screenshot 12:00
    tmp = "/tmp/p6_6c_1200.png"
    await page.screenshot(path=tmp)
    dest = os.path.join(DOCS_SCREENSHOTS, "phase6_6c_walk_1200.jpg")
    kb, mt = save_compressed_jpeg(tmp, dest)
    print(f"Walk 12:00 screenshot: {dest} ({kb:.1f} KB, mtime={mt})", flush=True)

    # Walk 1: ~200m along road (-150, 500) -> 67s at 3.0 m/s
    await page.keyboard.down("ShiftLeft")
    await page.keyboard.down("KeyW")
    await asyncio.sleep(67.0)
    await page.keyboard.up("KeyW")
    await page.keyboard.up("ShiftLeft")
    raf1 = await measure_raf(page, 120)
    stats1 = await page.evaluate("({ stats: window.walkStats, pos: window.camera.position.toArray(), radius: document.querySelector('#radius')?.value, shadows: document.querySelector('#shadows-toggle')?.checked, loaded: document.querySelector('#chunks-loaded')?.textContent })")
    dist1 = math.hypot(stats1["pos"][0] - (-150.0), (-stats1["pos"][2]) - 500.0)
    print(f"Walk 1 (~200m) dist={dist1:.1f}m | {stats1} | rAF={raf1}", flush=True)

    # Walk 2: ~200m starting near (-380, 740) walking north into Vidhana Soudha / surrounding footprints to test collision sliding
    await page.evaluate("window.exitWalkMode(); window.startWalkMode(-380.0, 740.0);")
    await wait_chunks_settled(page)
    await page.keyboard.down("ShiftLeft")
    await page.keyboard.down("KeyW")
    await asyncio.sleep(67.0)
    await page.keyboard.up("KeyW")
    await page.keyboard.up("ShiftLeft")
    raf2 = await measure_raf(page, 120)
    stats2 = await page.evaluate("({ stats: window.walkStats, pos: window.camera.position.toArray(), radius: document.querySelector('#radius')?.value, shadows: document.querySelector('#shadows-toggle')?.checked, loaded: document.querySelector('#chunks-loaded')?.textContent })")
    dist2 = math.hypot(stats2["pos"][0] - (-380.0), (-stats2["pos"][2]) - 740.0)
    print(f"Walk 2 (~200m + collision) dist={dist2:.1f}m | {stats2} | rAF={raf2}", flush=True)

    # Screenshot 21:00
    await page.evaluate("window.setTimeByClock(21, 0)")
    await asyncio.sleep(0.3)
    tmp = "/tmp/p6_6c_2100.png"
    await page.screenshot(path=tmp)
    dest = os.path.join(DOCS_SCREENSHOTS, "phase6_6c_walk_2100.jpg")
    kb, mt = save_compressed_jpeg(tmp, dest)
    print(f"Walk 21:00 screenshot: {dest} ({kb:.1f} KB, mtime={mt})", flush=True)

    await page.keyboard.press("Escape")
    await asyncio.sleep(0.3)
    post_walk = await page.evaluate("({ active: !!window.walkModeActive, pos: window.camera.position.toArray(), radius: document.querySelector('#radius')?.value, shadows: document.querySelector('#shadows-toggle')?.checked })")
    print("Walk Exit Restore:", {"pre": pre_walk, "post": post_walk}, flush=True)
    await context.close()

async def run_6d(browser, errors):
    print("\n================ 6D: BLR APPROACH TOUR ================", flush=True)
    context = await browser.new_context(viewport={"width": 1440, "height": 900})
    page = await context.new_page()
    page.on("pageerror", lambda err: errors.append(f"6D pageerror: {err}"))
    page.on("console", lambda msg: errors.append(f"6D console.{msg.type}: {msg.text}") if msg.type == "error" else None)

    await page.goto(f"{BASE_URL}/#tours=1", wait_until="domcontentloaded")
    await wait_chunks_settled(page)
    await asyncio.sleep(0.5)

    await page.click("#tour-btn-blr-approach")
    # Wait for tourManager to finish preparing splines
    for _ in range(30):
        ready = await page.evaluate("window.tourManager && !window.tourManager.isPreparing && !!window.tourManager.cameraCurve")
        if ready:
            break
        await asyncio.sleep(0.5)

    # Sample clearance along BLR approach spline
    clearance_info = await page.evaluate("""async () => {
        const tm = window.tourManager;
        if (!tm || !tm.cameraCurve) return null;
        const curve = tm.cameraCurve;
        const samples = [];
        for (let i = 0; i <= 100; i++) {
            const u = i / 100;
            const p = curve.getPointAt(u);
            const g = await tm.getElevation(p.x, -p.z);
            samples.push({ u, distFromEndM: Math.round((1 - u) * tm.totalDistance), camY: p.y, groundY: g, agl: Number((p.y - g).toFixed(2)) });
        }
        samples.sort((a, b) => a.agl - b.agl);
        return { totalDistM: Math.round(tm.totalDistance), minAGL: samples[0].agl, lowest3: samples.slice(0, 3) };
    }""")
    print("BLR Approach Clearance:", json.dumps(clearance_info, indent=2), flush=True)

    # Continuous run capturing 25, 50, 75, 100% milestone frames
    captured = set()
    t0 = time.time()
    while time.time() - t0 < 240:
        st = await page.evaluate("""() => {
            const tm = window.tourManager;
            if (!tm) return null;
            return {
                state: tm.state,
                isPreparing: tm.isPreparing,
                progress: tm.progress,
                title: document.querySelector('#tour-title')?.textContent,
                caption: document.querySelector('#tour-caption-text')?.textContent,
                loaded: document.querySelector('#chunk-count')?.textContent
            };
        }""")
        if not st or (st["state"] == "idle" and not st["isPreparing"] and len(captured) > 0):
            break
        pct = st["progress"] * 100.0
        for m in [25, 50, 75, 100]:
            if pct >= m - 1.0 and m not in captured:
                tmp = f"/tmp/p6_6d_blr_{m}.png"
                await page.screenshot(path=tmp)
                dest = os.path.join(DOCS_SCREENSHOTS, f"phase6_6d_blr_{m}.jpg")
                kb, mt = save_compressed_jpeg(tmp, dest)
                print(f"  BLR {m}%: caption='{st['caption']}' | {dest} ({kb:.1f} KB, mtime={mt})", flush=True)
                captured.add(m)
        if st["progress"] >= 0.995 and 100 in captured:
            break
        await asyncio.sleep(1.5)

    await context.close()

async def main():
    errors = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            executable_path=CHROME_BIN,
            headless=False,
            args=CHROME_ARGS,
        )
        await run_6b(browser, errors)
        await run_6d(browser, errors)
        await browser.close()
    print(f"\nTOTAL CONSOLE/PAGE ERRORS: {len(errors)}", flush=True)
    for e in errors:
        print("  ERROR:", e, flush=True)

if __name__ == "__main__":
    asyncio.run(main())
