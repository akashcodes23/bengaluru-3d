"""Pack v1 c_*, g_*, t_* chunk files into single-file-per-chunk v2 c_<ix>_<iy>.json
and remove unreferenced v1 g_*, t_*, c_*, r_* files from web/data/."""

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB_DATA = ROOT / "web" / "data"
MANIFEST_PATH = WEB_DATA / "manifest.json"


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    chunks = manifest.get("chunks", [])
    packed = 0
    referenced = {"manifest.json"}

    for ch in chunks:
        ix, iy = ch["ix"], ch["iy"]
        out_name = f"c_{ix}_{iy}.json"
        b_file = ch.get("buildingFile") or out_name
        g_file = ch.get("groundFile") or f"g_{ix}_{iy}.json"
        t_file = ch.get("terrainFile") or f"t_{ix}_{iy}.json"

        b_path = WEB_DATA / b_file
        g_path = WEB_DATA / g_file
        t_path = WEB_DATA / t_file

        b_data = []
        if b_path.exists():
            raw_b = json.loads(b_path.read_text(encoding="utf-8"))
            b_data = raw_b["b"] if isinstance(raw_b, dict) else raw_b

        g_data = {}
        if g_path.exists():
            g_data = json.loads(g_path.read_text(encoding="utf-8"))

        t_data = None
        if t_path.exists():
            t_data = json.loads(t_path.read_text(encoding="utf-8"))

        container = {"b": b_data, "g": g_data, "t": t_data}
        (WEB_DATA / out_name).write_text(
            json.dumps(container, separators=(",", ":")),
            encoding="utf-8",
        )
        ch["file"] = out_name
        ch.pop("buildingFile", None)
        ch.pop("groundFile", None)
        ch.pop("terrainFile", None)
        referenced.add(out_name)
        packed += 1

    for rc in manifest.get("railChunks", []):
        rf = rc.get("file") or f"r_{rc['ix']}_{rc['iy']}.json"
        referenced.add(rf)

    manifest["format"] = "v2"
    MANIFEST_PATH.write_text(
        json.dumps(manifest, separators=(",", ":")),
        encoding="utf-8",
    )

    removed = 0
    for p in WEB_DATA.iterdir():
        if not p.is_file():
            continue
        name = p.name
        if (name.startswith(("c_", "g_", "t_", "r_")) and name.endswith(".json")
                and name not in referenced):
            p.unlink()
            removed += 1

    print(f"Packed {packed} v2 chunks; removed {removed} unreferenced v1 chunk files.")


if __name__ == "__main__":
    main()
