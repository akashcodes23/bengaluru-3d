"""
Phase 7 Live Verification Script (7A edge/corner screenshots, 7B labels, 7C lake inspect, 7D landmarks)
Runs headed Chrome with --disable-frame-rate-limit --disable-gpu-vsync
"""
import asyncio
import json
import os
import time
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
            const el = document.querySelector('#chunk-count');
            if (!el) return false;
            const parts = (el.textContent || '').split('/');
            if (parts.length !== 2) return false;
            const a = parseInt(parts[0].trim(), 10);
            const b = parseInt(parts[1].trim(), 10);
            return b > 0 && a >= b;
        }""")
        if settled:
            await asyncio.sleep(0.2)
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
    errors = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME_BIN, headless=False, args=CHROME_ARGS)

        # 1. Mobile default check (390x844)
        mob_ctx = await browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True)
        mob_page = await mob_ctx.new_page()
        await mob_page.goto(BASE_URL, wait_until="domcontentloaded")
        await wait_chunks_settled(mob_page)
        mob_labels = await mob_page.evaluate("({ checked: document.querySelector('#labels-toggle')?.checked, enabled: window.placeLabelsManager?.enabled })")
        print("7B Mobile (390x844) labels default:", mob_labels, flush=True)
        await mob_ctx.close()

        # 2. Desktop (1440x900)
        ctx = await browser.new_context(viewport={"width": 1440, "height": 900})
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)

        await page.goto(BASE_URL, wait_until="domcontentloaded")
        await wait_chunks_settled(page)
        await page.evaluate("window.setTimeByClock(12, 0)")
        await asyncio.sleep(0.5)

        desk_labels = await page.evaluate("({ checked: document.querySelector('#labels-toggle')?.checked, enabled: window.placeLabelsManager?.enabled, places: window.placeLabelsManager?.places?.length, lakes: window.placeLabelsManager?.lakes?.length })")
        print("7B Desktop (1440x900) labels default:", desk_labels, flush=True)

        # 7A: 4 bbox corners + 4 edge midpoints at 2 km altitude
        print("\n=== 7A: BBOX CORNERS & EDGE MIDPOINTS (2 KM ALT) ===", flush=True)
        # BBox local bounds: x in [-21110, 24451], north in [-23397, 34101] -> z in [-34101, 23397]
        edges = [
            ("nw", -20000, -33000),
            ("ne",  23000, -33000),
            ("sw", -20000,  22000),
            ("se",  23000,  22000),
            ("n",    1500, -33000),
            ("s",    1500,  22000),
            ("w",  -20000,  -5000),
            ("e",   23000,  -5000),
        ]
        for tag, tx, tz in edges:
            await page.evaluate(f"""() => {{
                window.camera.position.set({tx}, 2900, {tz + 1500});
                window.controls.target.set({tx}, 900, {tz});
                window.controls.update();
            }}""")
            await wait_chunks_settled(page, timeout_s=8)
            tmp = f"/tmp/p7_7a_{tag}.png"
            await page.screenshot(path=tmp)
            dest = os.path.join(DOCS_SCREENSHOTS, f"phase7_7a_edge_{tag}.jpg")
            kb, mt = save_compressed_jpeg(tmp, dest)
            print(f"  Edge {tag.upper():2s}: {dest} ({kb:.1f} KB, mtime={mt})", flush=True)

        # 7B: Labels at 6 km, 2 km, 600 m over Koramangala/Indiranagar & City Centre
        print("\n=== 7B: PLACE-NAME LABELS & PERFORMANCE ===", flush=True)
        views = [
            ("koramangala_6km", 3800, 6900, -2500, 3800, 900, -2500),
            ("koramangala_2km", 3800, 2900, -1500, 3800, 900, -2500),
            ("koramangala_600m", 3800, 1500, -2100, 3800, 900, -2500),
            ("centre_6km", 0, 6900, 1000, 0, 900, 0),
            ("centre_2km", 0, 2900, 1000, 0, 900, 0),
            ("centre_600m", 0, 1500, 500, 0, 900, 0),
        ]
        for vname, cx, cy, cz, tx, ty, tz in views:
            await page.evaluate(f"""() => {{
                window.camera.position.set({cx}, {cy}, {cz});
                window.controls.target.set({tx}, {ty}, {tz});
                window.controls.update();
            }}""")
            await wait_chunks_settled(page, timeout_s=10)
            await asyncio.sleep(0.3)
            info = await page.evaluate("""() => {
                const m = window.placeLabelsManager;
                return {
                    count: m.activeLabels.length,
                    overlapShare: m.getOverlapShare(),
                    sample: m.activeLabels.slice(0, 6).map(l => ({ name: l.text, tier: l.tier, id: l.id }))
                };
            }""")
            tmp = f"/tmp/p7_7b_{vname}.png"
            await page.screenshot(path=tmp)
            dest = os.path.join(DOCS_SCREENSHOTS, f"phase7_7b_{vname}.jpg")
            kb, mt = save_compressed_jpeg(tmp, dest)
            print(f"  {vname:18s} | active={info['count']:3d} | overlap={info['overlapShare']*100:.1f}% | sample={[s['name'] for s in info['sample']]} | {dest} ({kb:.1f}KB, {mt})", flush=True)

        # Measure rAF + draw calls with labels ON vs OFF at Koramangala 2km
        await page.evaluate("window.camera.position.set(3800, 2900, -1500); window.controls.target.set(3800, 900, -2500); window.controls.update();")
        await wait_chunks_settled(page, timeout_s=10)
        await asyncio.sleep(1.0)
        raf_on = await measure_raf(page, 200)
        await page.click("#labels-toggle")
        await asyncio.sleep(0.3)
        raf_off = await measure_raf(page, 200)
        await page.click("#labels-toggle")
        await asyncio.sleep(0.3)
        print(f"  rAF Labels ON : avg={raf_on['avg']:.2f}ms, p95={raf_on['p95']:.2f}ms, calls={raf_on['calls']}", flush=True)
        print(f"  rAF Labels OFF: avg={raf_off['avg']:.2f}ms, p95={raf_off['p95']:.2f}ms, calls={raf_off['calls']} (delta={raf_on['calls'] - raf_off['calls']:+d})", flush=True)

        # Seating at 1x and 3x
        seat_1x = await page.evaluate("(() => { const m = window.placeLabelsManager; return m.activeLabels.length ? { name: m.activeLabels[0].name, gz: m.activeLabels[0].ground_z, y: m.aWorldPos[1] } : null; })()")
        await page.evaluate("(() => { const s = document.querySelector('#vertical-exaggeration'); s.value = '3'; s.dispatchEvent(new Event('input', {bubbles:true})); })()")
        await asyncio.sleep(0.3)
        seat_3x = await page.evaluate("(() => { const m = window.placeLabelsManager; return m.activeLabels.length ? { name: m.activeLabels[0].name, gz: m.activeLabels[0].ground_z, y: m.aWorldPos[1] } : null; })()")
        await page.evaluate("(() => { const s = document.querySelector('#vertical-exaggeration'); s.value = '1'; s.dispatchEvent(new Event('input', {bubbles:true})); })()")
        print(f"  Seating 1x vs 3x: 1x={seat_1x}, 3x={seat_3x}", flush=True)

        # 7C: Lake click info card (Ulsoor Lake in g_2_1 at 2702.3, -1437.8)
        print("\n=== 7C: LAKE CLICK INFO CARD ===", flush=True)
        await page.evaluate("window.camera.position.set(2702.3, 1200, -1100); window.controls.target.set(2702.3, 895, -1437.8); window.controls.update();")
        await wait_chunks_settled(page)
        await asyncio.sleep(0.5)
        await page.mouse.click(720, 450)
        await asyncio.sleep(0.3)
        lake_card = await page.evaluate("""() => ({
            visible: document.querySelector('#inspect-panel')?.style.display,
            badge: document.querySelector('#inspect-badge')?.textContent,
            name: document.querySelector('#inspect-name')?.textContent,
            source: document.querySelector('#inspect-source')?.textContent,
            area: document.querySelector('#inspect-area')?.textContent,
            link: document.querySelector('#inspect-link-anchor')?.href
        })""")
        print("  Lake Info Card:", lake_card, flush=True)

        # 7D: New landmarks fly-to check
        print("\n=== 7D: LANDMARKS FLY-TO ===", flush=True)
        for lm_name in ["Lalbagh Botanical Garden", "Bull Temple", "HAL Heritage Centre & Aerospace Museum"]:
            clicked = await page.evaluate(f"""() => {{
                const btns = Array.from(document.querySelectorAll('button'));
                const b = btns.find(el => el.textContent.trim() === {json.dumps(lm_name)} || el.textContent.includes({json.dumps(lm_name)}));
                if (b) {{ b.click(); return true; }}
                return false;
            }}""")
            await asyncio.sleep(1.7)
            tgt = await page.evaluate("window.controls.target.toArray()")
            print(f"  {lm_name:40s} | clicked={clicked} | target={tgt}", flush=True)

        await ctx.close()
        await browser.close()

    print(f"\nTOTAL CONSOLE/PAGE ERRORS: {len(errors)}", flush=True)
    for e in errors:
        print("  ERROR:", e, flush=True)

if __name__ == "__main__":
    asyncio.run(main())
