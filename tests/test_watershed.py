"""
Watershed / Drainage Analytics Layer Live Verification
"""
import asyncio
import os
import time
from PIL import Image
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
    errors = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME_BIN, headless=False, args=CHROME_ARGS)
        ctx = await b.new_context(viewport={"width": 1440, "height": 900})
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)

        await page.goto("http://localhost:8000", wait_until="domcontentloaded")
        await wait_chunks_settled(page)
        await asyncio.sleep(1.0)

        def_state = await page.evaluate("({ checked: document.querySelector('#watershed-toggle')?.checked, loaded: !!window.watershedLines })")
        raf_off = await measure_raf(page, 200)

        await page.click("#watershed-toggle")
        for _ in range(30):
            if await page.evaluate("!!window.watershedLines"):
                break
            await asyncio.sleep(0.1)
        await asyncio.sleep(0.3)
        on_state = await page.evaluate("({ checked: document.querySelector('#watershed-toggle')?.checked, visible: window.watershedLines?.visible, segs: window.watershedRawSegs?.length })")
        raf_on = await measure_raf(page, 200)

        print("Watershed Default:", def_state)
        print("Watershed ON     :", on_state)
        print(f"rAF OFF: avg={raf_off['avg']:.2f}ms, p95={raf_off['p95']:.2f}ms, calls={raf_off['calls']}")
        print(f"rAF ON : avg={raf_on['avg']:.2f}ms, p95={raf_on['p95']:.2f}ms, calls={raf_on['calls']} (delta={raf_on['calls']-raf_off['calls']:+d})")

        # 1x vs 3x seating at 5 segment endpoints
        s1 = await page.evaluate("[0, 1000, 3000, 6000, 10000].map(i => ({ idx: i, gz: window.watershedRawSegs[i][2], y: Number(window.watershedLines.geometry.attributes.position.array[i*6+1].toFixed(2)) }))")
        await page.evaluate("(() => { const s = document.querySelector('#vertical-exaggeration'); s.value='3'; s.dispatchEvent(new Event('input', {bubbles:true})); })()")
        await asyncio.sleep(0.2)
        s3 = await page.evaluate("[0, 1000, 3000, 6000, 10000].map(i => ({ idx: i, gz: window.watershedRawSegs[i][2], y: Number(window.watershedLines.geometry.attributes.position.array[i*6+1].toFixed(2)) }))")
        await page.evaluate("(() => { const s = document.querySelector('#vertical-exaggeration'); s.value='1'; s.dispatchEvent(new Event('input', {bubbles:true})); })()")
        print("Watershed 1x seating:", s1)
        print("Watershed 3x seating:", s3)

        # Aerial screenshot at 12:00
        await page.evaluate("window.setTimeByClock(12, 0); window.camera.position.set(2000, 7500, 4500); window.controls.target.set(0, 900, 0); window.controls.update();")
        await wait_chunks_settled(page)
        await asyncio.sleep(0.4)
        tmp = "/tmp/watershed_1200.png"
        await page.screenshot(path=tmp)
        dest = os.path.join(DOCS_SCREENSHOTS, "phase8_watershed_1200.jpg")
        kb, mt = save_compressed_jpeg(tmp, dest)
        print(f"Saved screenshot: {dest} ({kb:.1f} KB, mtime={mt})")

        # Hash round-trip #watershed=1
        await page.goto("http://localhost:8000/#watershed=1", wait_until="domcontentloaded")
        await wait_chunks_settled(page)
        await asyncio.sleep(0.8)
        hash_state = await page.evaluate("({ checked: document.querySelector('#watershed-toggle')?.checked, visible: window.watershedLines?.visible })")
        print("Hash #watershed=1:", hash_state)

        await ctx.close()
        await b.close()
    print(f"TOTAL CONSOLE/PAGE ERRORS: {len(errors)}")
    for e in errors:
        print("  ERROR:", e)

if __name__ == "__main__":
    asyncio.run(main())
