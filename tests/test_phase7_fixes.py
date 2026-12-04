"""
Phase 7 Fixes Live Verification Script (Items 2, 3, 4, 5, 7F)
"""
import asyncio
import json
import os
import subprocess
import time
from PIL import Image, ImageDraw
from playwright.async_api import async_playwright

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DOCS_SCREENSHOTS = "/Users/akashgpatil/bengaluru-3d/docs/screenshots"
CHROME_ARGS = [
    "--disable-frame-rate-limit",
    "--disable-gpu-vsync",
    "--enable-webgl",
    "--ignore-gpu-blocklist",
    "--use-gl=angle",
    "--use-angle=metal",
]

def save_compressed_jpeg(src_png, dest_jpg, max_size_kb=300):
    im = Image.open(src_png).convert("RGB")
    q = 85
    im.save(dest_jpg, "JPEG", quality=q, optimize=True)
    while os.path.getsize(dest_jpg) > max_size_kb * 1024 and q > 30:
        q -= 5
        im.save(dest_jpg, "JPEG", quality=q, optimize=True)
    mtime = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(dest_jpg)))
    return os.path.getsize(dest_jpg) / 1024, mtime

async def wait_chunks_settled(page, timeout_s=15):
    start = time.time()
    while time.time() - start < timeout_s:
        settled = await page.evaluate("""() => {
            const el = document.querySelector('#chunk-count');
            if (!el) return false;
            const parts = (el.textContent || '').split('/');
            if (parts.length !== 2) return false;
            const a = parseInt(parts[0].trim(), 10);
            const b = parseInt(parts[1].trim(), 10);
            return b > 0 && a >= b;
        }""")
        if settled:
            await asyncio.sleep(0.3)
            return True
        await asyncio.sleep(0.15)
    return False

async def measure_raf(page, frames=200):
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
                    const info = window.renderer.info.render;
                    resolve({{ avg, p95, calls: info.calls, tris: info.triangles }});
                    return;
                }}
                requestAnimationFrame(step);
            }}
            requestAnimationFrame(step);
        }});
    }}""")

async def main():
    # Start temp server on 8001 for 9323ad7 worktree (symlink data/ so chunks resolve)
    wt_data = "/tmp/wt_9323ad7/web/data"
    if not os.path.exists(wt_data):
        os.symlink("/Users/akashgpatil/bengaluru-3d/web/data", wt_data)
    srv = subprocess.Popen(["python3", "-m", "http.server", "8001", "-d", "/tmp/wt_9323ad7/web"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    await asyncio.sleep(1.0)
    errors = []
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=CHROME_BIN, headless=False, args=CHROME_ARGS)
            ctx = await browser.new_context(viewport={"width": 1440, "height": 900})

            # ITEM 2: Baseline comparison 9323ad7 vs HEAD
            print("=== ITEM 2: BASELINE COMPARISON (9323ad7 vs HEAD, 1440x900, labels off) ===", flush=True)
            for name, url in [("9323ad7", "http://localhost:8001"), ("HEAD", "http://localhost:8000/#labels=0")]:
                page = await ctx.new_page()
                await page.goto(url, wait_until="domcontentloaded")
                await wait_chunks_settled(page)
                await asyncio.sleep(1.0)
                st = await page.evaluate("""() => ({
                    radius: document.querySelector('#radius')?.value,
                    chunks: document.querySelector('#chunk-count')?.textContent,
                    time: document.querySelector('#time-label')?.textContent,
                    calls: window.renderer.info.render.calls,
                    tris: window.renderer.info.render.triangles,
                    cam: window.camera.position.toArray().map(v => Number(v.toFixed(1))),
                    tgt: window.controls.target.toArray().map(v => Number(v.toFixed(1)))
                })""")
                print(f"  {name:8s}: {st}", flush=True)
                await page.close()

            page = await ctx.new_page()
            page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
            page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
            await page.goto("http://localhost:8000", wait_until="domcontentloaded")
            await wait_chunks_settled(page)
            await page.evaluate("window.setTimeByClock(12, 0)")
            await asyncio.sleep(0.5)

            # ITEM 3: Labels declutter stats across 6 views
            print("\n=== ITEM 3: LABELS FRUSTUM / DECLUTTER / PRE-OVERLAP STATS ===", flush=True)
            views = [
                ("koramangala_6km", 3800, 6900, -2500, 3800, 900, -2500),
                ("koramangala_2km", 3800, 2900, -1500, 3800, 900, -2500),
                ("koramangala_600m", 3800, 1500, -2100, 3800, 900, -2500),
                ("centre_6km", 0, 6900, 1000, 0, 900, 0),
                ("centre_2km", 0, 2900, 1000, 0, 900, 0),
                ("centre_600m", 0, 1500, 500, 0, 900, 0),
            ]
            for vname, cx, cy, cz, tx, ty, tz in views:
                await page.evaluate(f"window.camera.position.set({cx},{cy},{cz}); window.controls.target.set({tx},{ty},{tz}); window.controls.update(); window.placeLabelsManager.lastUpdateMs=0;")
                await wait_chunks_settled(page, timeout_s=8)
                await asyncio.sleep(0.3)
                st = await page.evaluate("""() => ({
                    stats: window.placeLabelsManager.lastStats,
                    names: window.placeLabelsManager.activeLabels.map(l => ({ text: l.text, id: l.id, tier: l.tier }))
                })""")
                print(f"  {vname:18s}: {st['stats']} | drawn={st['names'][:6]}", flush=True)

            # ITEM 5: Kannada toggle & glyph check
            print("\n=== ITEM 5: KANNADA LABELS & MISSING GLYPH CHECK ===", flush=True)
            await page.evaluate("window.camera.position.set(3800, 2900, -1500); window.controls.target.set(3800, 900, -2500); window.controls.update();")
            await page.click("#labels-kn-toggle")
            await page.evaluate("window.placeLabelsManager.lastUpdateMs=0;")
            await asyncio.sleep(0.4)
            kn_info = await page.evaluate("""() => ({
                tooltip: document.querySelector('#labels-kn-toggle')?.parentElement?.title,
                tofuDetected: window.placeLabelsManager.hasMissingGlyphs('\uFFFF'),
                sampleActive: window.placeLabelsManager.activeLabels.slice(0, 5).map(l => ({ en: l.name, kn: l.name_kn, shown: l.text, missing: window.placeLabelsManager.hasMissingGlyphs(l.name_kn || '') }))
            })""")
            print("  Kannada info:", kn_info, flush=True)
            tmp_kn = "/tmp/p7_fixes_kn.png"
            await page.screenshot(path=tmp_kn)
            dest_kn = os.path.join(DOCS_SCREENSHOTS, "phase7_fixes_kannada.jpg")
            kb, mt = save_compressed_jpeg(tmp_kn, dest_kn)
            print(f"  Saved Kannada screenshot: {dest_kn} ({kb:.1f} KB, mtime={mt})", flush=True)
            await page.click("#labels-kn-toggle")

            # ITEM 4: Top-down landmark screenshots with marker & outline
            print("\n=== ITEM 4: TOP-DOWN LANDMARK SCREENSHOTS ===", flush=True)
            with open("/tmp/p7_landmarks_osm.json") as f:
                osm_lms = json.load(f)
            lm_configs = [
                ("lalbagh", 15802464, 1800),
                ("bull_temple", 7281512285, 450),
                ("hal_museum", 144989738, 600),
            ]
            for tag, eid, alt in lm_configs:
                rec = next(r for r in osm_lms if r["id"] == eid)
                clat, clon = rec["centroid"]
                # local coords
                import math
                lx = (clon - 77.5946) * (111319.49079327358 * math.cos(math.radians(12.9716)))
                ln = (clat - 12.9716) * 110574.0
                await page.evaluate(f"window.camera.position.set({lx}, {900+alt}, {-ln+10}); window.controls.target.set({lx}, 900, {-ln}); window.controls.update();")
                await wait_chunks_settled(page, timeout_s=8)
                await asyncio.sleep(0.4)
                # Project ring + centroid to screen coords and draw outline/marker on PNG
                pts_2d = await page.evaluate(f"""() => {{
                    const cam = window.camera;
                    const proj = (x, y) => {{
                        const v = new window.THREE.Vector3(x, 905, -y).project(cam);
                        return [(v.x * 0.5 + 0.5) * 1440, (-v.y * 0.5 + 0.5) * 900];
                    }};
                    const ring = {json.dumps(rec['ring'])};
                    return {{ center: proj({lx}, {ln}), outline: ring.map(p => proj(p[0], p[1])) }};
                }}""")
                tmp_lm = f"/tmp/p7_fixes_{tag}.png"
                await page.screenshot(path=tmp_lm)
                im = Image.open(tmp_lm).convert("RGB")
                draw = ImageDraw.Draw(im)
                if len(pts_2d["outline"]) >= 2:
                    draw.line([tuple(pt) for pt in pts_2d["outline"]], fill=(251, 191, 36), width=3)
                cx_s, cy_s = pts_2d["center"]
                draw.ellipse([cx_s-8, cy_s-8, cx_s+8, cy_s+8], fill=(239, 68, 68), outline=(255, 255, 255), width=2)
                im.save(tmp_lm)
                dest_lm = os.path.join(DOCS_SCREENSHOTS, f"phase7_fixes_lm_{tag}.jpg")
                kb, mt = save_compressed_jpeg(tmp_lm, dest_lm)
                print(f"  Saved {tag}: {dest_lm} ({kb:.1f} KB, mtime={mt})", flush=True)

            # ITEM 7F: City boundary outline
            print("\n=== ITEM 7F: CITY BOUNDARY OUTLINE ===", flush=True)
            await page.evaluate("window.camera.position.set(0, 12000, 6000); window.controls.target.set(0, 900, 0); window.controls.update();")
            await wait_chunks_settled(page)
            await asyncio.sleep(0.5)
            def_state = await page.evaluate("({ checked: document.querySelector('#boundary-toggle')?.checked, visible: window.cityBoundaryLine?.visible })")
            raf_off = await measure_raf(page, 120)
            await page.click("#boundary-toggle")
            await asyncio.sleep(0.3)
            on_state = await page.evaluate("({ checked: document.querySelector('#boundary-toggle')?.checked, visible: window.cityBoundaryLine?.visible })")
            raf_on = await measure_raf(page, 120)
            print(f"  Default: {def_state} | ON: {on_state}", flush=True)
            print(f"  rAF OFF: avg={raf_off['avg']:.2f}ms, calls={raf_off['calls']} | ON: avg={raf_on['avg']:.2f}ms, calls={raf_on['calls']} (delta={raf_on['calls']-raf_off['calls']:+d})", flush=True)

            # 1x vs 3x seating at 5 vertices
            s1 = await page.evaluate("[0,100,200,300,400].map(i => ({ idx: i, gz: window.cityBoundaryRawPts[i][2], y: Number(window.cityBoundaryLine.geometry.attributes.position.array[i*3+1].toFixed(2)) }))")
            await page.evaluate("(() => { const s = document.querySelector('#vertical-exaggeration'); s.value='3'; s.dispatchEvent(new Event('input', {bubbles:true})); })()")
            await asyncio.sleep(0.2)
            s3 = await page.evaluate("[0,100,200,300,400].map(i => ({ idx: i, gz: window.cityBoundaryRawPts[i][2], y: Number(window.cityBoundaryLine.geometry.attributes.position.array[i*3+1].toFixed(2)) }))")
            await page.evaluate("(() => { const s = document.querySelector('#vertical-exaggeration'); s.value='1'; s.dispatchEvent(new Event('input', {bubbles:true})); })()")
            print(f"  Boundary 1x seating (5 pts): {s1}", flush=True)
            print(f"  Boundary 3x seating (5 pts): {s3}", flush=True)
            tmp_b = "/tmp/p7_fixes_boundary.png"
            await page.screenshot(path=tmp_b)
            dest_b = os.path.join(DOCS_SCREENSHOTS, "phase7_fixes_boundary.jpg")
            kb, mt = save_compressed_jpeg(tmp_b, dest_b)
            print(f"  Saved boundary screenshot: {dest_b} ({kb:.1f} KB, mtime={mt})", flush=True)

            await ctx.close()
            await browser.close()
    finally:
        srv.terminate()

    print(f"\nTOTAL CONSOLE/PAGE ERRORS: {len(errors)}", flush=True)
    for e in errors:
        print("  ERROR:", e, flush=True)

if __name__ == "__main__":
    asyncio.run(main())
