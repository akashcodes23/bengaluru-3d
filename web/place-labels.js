import * as THREE from "three";

const FIXED_PLACE_OFFSET_M = 45.0;
const FIXED_LAKE_OFFSET_M = 22.0;
const MAX_SLOTS = 128;
const ATLAS_COLS = 4;
const ATLAS_ROWS = 32;
const SLOT_W = 512;
const SLOT_H = 48;

export class PlaceLabelsManager {
  constructor(scene) {
    this.scene = scene;
    this.enabled = true;
    this.kannadaEnabled = false;
    this.places = [];
    this.lakes = [];
    this.lakeLookup = new Map(); // "ix_iy#polyIndex" -> lake record
    this.activeLabels = [];
    this.lastAtlasKey = "";
    this.lastUpdateMs = 0;
    this.lastStats = { candidatesInFrustum: 0, labelsDrawn: 0, removedByDeclutter: 0, overlapBeforeDeclutter: 0 };
    this._glyphCache = new Map();
    this._glyphCanvas = document.createElement("canvas");
    this._glyphCanvas.width = 24;
    this._glyphCanvas.height = 24;
    this._glyphCtx = this._glyphCanvas.getContext("2d");
    this._tofuSig = this._measureGlyphSig("\uFFFF");

    // Build 2048 x 1536 canvas atlas (4 cols x 32 rows of 512x48)
    this.canvas = document.createElement("canvas");
    this.canvas.width = ATLAS_COLS * SLOT_W;
    this.canvas.height = ATLAS_ROWS * SLOT_H;
    this.ctx = this.canvas.getContext("2d");

    this.texture = new THREE.CanvasTexture(this.canvas);
    this.texture.minFilter = THREE.LinearFilter;
    this.texture.magFilter = THREE.LinearFilter;
    this.texture.generateMipmaps = false;

    const baseGeo = new THREE.PlaneGeometry(1, 1);
    const instGeo = new THREE.InstancedBufferGeometry();
    instGeo.index = baseGeo.index;
    instGeo.attributes.position = baseGeo.attributes.position;
    instGeo.attributes.uv = baseGeo.attributes.uv;

    this.aWorldPos = new Float32Array(MAX_SLOTS * 3);
    this.aSlotUv = new Float32Array(MAX_SLOTS * 4); // u0, v0, uSize, vSize
    this.aSize = new Float32Array(MAX_SLOTS * 2);   // world/screen scale

    instGeo.setAttribute("aWorldPos", new THREE.InstancedBufferAttribute(this.aWorldPos, 3));
    instGeo.setAttribute("aSlotUv", new THREE.InstancedBufferAttribute(this.aSlotUv, 4));
    instGeo.setAttribute("aSize", new THREE.InstancedBufferAttribute(this.aSize, 2));
    instGeo.instanceCount = 0;
    this.geometry = instGeo;

    this.uniforms = {
      uMap: { value: this.texture },
      uCamPos: { value: new THREE.Vector3() },
      uCamRight: { value: new THREE.Vector3(1, 0, 0) },
      uCamUp: { value: new THREE.Vector3(0, 1, 0) }
    };

    this.material = new THREE.ShaderMaterial({
      uniforms: this.uniforms,
      transparent: true,
      depthTest: true,
      depthWrite: false,
      vertexShader: `
        attribute vec3 aWorldPos;
        attribute vec4 aSlotUv;
        attribute vec2 aSize;
        uniform vec3 uCamPos;
        uniform vec3 uCamRight;
        uniform vec3 uCamUp;
        varying vec2 vUv;
        varying float vDist;
        void main() {
          float dist = length(uCamPos - aWorldPos);
          vDist = dist;
          // Scale billboard proportionally with distance so screen size stays readable
          float distScale = clamp(dist * 0.0012, 0.35, 16.0);
          vec3 worldCenter = aWorldPos;
          vec3 vertexWorld = worldCenter
            + uCamRight * (position.x * aSize.x * distScale)
            + uCamUp * (position.y * aSize.y * distScale);
          vUv = vec2(aSlotUv.x + uv.x * aSlotUv.z, aSlotUv.y + uv.y * aSlotUv.w);
          gl_Position = projectionMatrix * viewMatrix * vec4(vertexWorld, 1.0);
        }
      `,
      fragmentShader: `
        uniform sampler2D uMap;
        varying vec2 vUv;
        varying float vDist;
        void main() {
          vec4 tex = texture2D(uMap, vUv);
          if (tex.a < 0.04) discard;
          float fade = 1.0 - smoothstep(10000.0, 20000.0, vDist);
          gl_FragColor = vec4(tex.rgb, tex.a * fade);
        }
      `
    });

    this.mesh = new THREE.Mesh(this.geometry, this.material);
    this.mesh.name = "placeLabelsMesh";
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 20;
    this.scene.add(this.mesh);
  }

  async init(dataVersion = "1") {
    try {
      const [pRes, lRes] = await Promise.all([
        fetch(`data/place_labels.json?v=${dataVersion}`),
        fetch(`data/lake_names.json?v=${dataVersion}`)
      ]);
      if (pRes.ok) {
        this.places = await pRes.json();
      }
      if (lRes.ok) {
        const rawLakes = await lRes.json();
        const byOsm = new Map();
        for (const rec of rawLakes) {
          this.lakeLookup.set(`${rec.chunk}#${rec.polyIndex}`, rec);
          const prev = byOsm.get(rec.osm_id);
          if (!prev || rec.area_m2 > prev.area_m2) {
            byOsm.set(rec.osm_id, rec);
          }
        }
        this.lakes = Array.from(byOsm.values()).map(l => ({
          id: l.osm_id,
          name: l.name,
          name_kn: l.name_kn,
          tier: "lake",
          priority: 2.5,
          x: l.x,
          y: l.y,
          ground_z: l.ground_z,
          isLake: true
        }));
      }
    } catch (e) {
      console.error("[PlaceLabels] Init error:", e);
    }
  }

  _measureGlyphSig(ch) {
    const c = this._glyphCtx;
    c.clearRect(0, 0, 24, 24);
    c.font = "600 18px system-ui, -apple-system, sans-serif";
    c.fillStyle = "#ffffff";
    c.fillText(ch, 2, 18);
    const w = c.measureText(ch).width;
    const d = c.getImageData(0, 0, 24, 24).data;
    let sum = 0;
    for (let i = 3; i < d.length; i += 4) sum += d[i];
    return `${w.toFixed(2)}_${sum}`;
  }

  hasMissingGlyphs(text) {
    if (!text) return false;
    for (const ch of text) {
      if (ch.trim() === "") continue;
      let missing = this._glyphCache.get(ch);
      if (missing === undefined) {
        const sig = this._measureGlyphSig(ch);
        missing = (sig === this._tofuSig) || (this._glyphCtx.measureText(ch).width === 0);
        this._glyphCache.set(ch, missing);
      }
      if (missing) return true;
    }
    return false;
  }

  getLakeInfo(chunkKey, polyIndex) {
    return this.lakeLookup.get(`${chunkKey}#${polyIndex}`) || null;
  }

  update(camera, controlsTarget, exaggeration, rendererWidth, rendererHeight, maxRadiusM = 0) {
    this.mesh.visible = this.enabled && (this.places.length > 0 || this.lakes.length > 0);
    if (!this.mesh.visible) return;

    this.uniforms.uCamPos.value.copy(camera.position);
    this.uniforms.uCamRight.value.set(1, 0, 0).applyQuaternion(camera.quaternion);
    this.uniforms.uCamUp.value.set(0, 1, 0).applyQuaternion(camera.quaternion);

    const now = performance.now();
    if (now - this.lastUpdateMs < 120 && this.activeLabels.length > 0) {
      // Still update Y positions if exaggeration changed
      for (let i = 0; i < this.activeLabels.length; i++) {
        const lbl = this.activeLabels[i];
        const offset = lbl.isLake ? FIXED_LAKE_OFFSET_M : FIXED_PLACE_OFFSET_M;
        this.aWorldPos[i * 3 + 1] = lbl.ground_z * exaggeration + offset;
      }
      this.geometry.attributes.aWorldPos.needsUpdate = true;
      return;
    }
    this.lastUpdateMs = now;

    // Camera altitude above ground target
    const groundY = controlsTarget ? controlsTarget.y : 900 * exaggeration;
    const altAGL = Math.max(0, camera.position.y - groundY);

    // Altitude band filtering:
    // - localities (OSM suburb) above ~2.2 km
    // - neighbourhoods 200 m - 3.5 km (visible at both 2 km and 600 m alongside microhoods)
    // - microhoods (OSM locality) below 950 m
    // - lakes 200 m - 8 km
    const candidates = [];
    const proj = new THREE.Vector3();
    const w = rendererWidth || window.innerWidth;
    const h = rendererHeight || window.innerHeight;

    const addIfVisible = (item) => {
      if (item.tier === "town" && altAGL < 1500) return;
      if (item.tier === "locality" && altAGL < 2200) return;
      if (item.tier === "village" && (altAGL < 200 || altAGL > 5000)) return;
      if (item.tier === "neighbourhood" && (altAGL < 200 || altAGL > 3500)) return;
      if (item.tier === "microhood" && altAGL > 950) return;
      if (item.tier === "lake" && (altAGL < 200 || altAGL > 8000)) return;

      const offset = item.isLake ? FIXED_LAKE_OFFSET_M : FIXED_PLACE_OFFSET_M;
      const wy = item.ground_z * exaggeration + offset;
      if (maxRadiusM > 0 && controlsTarget) {
        const dx = item.x - controlsTarget.x;
        const dz = -item.y - controlsTarget.z;
        if (dx * dx + dz * dz > (maxRadiusM + 500) * (maxRadiusM + 500)) return;
      }
      proj.set(item.x, wy, -item.y);
      const dist = proj.distanceTo(camera.position);
      if (dist > 19000 || dist < 40) return;
      proj.project(camera);
      if (proj.z < -1 || proj.z > 1) return;
      const sx = (proj.x * 0.5 + 0.5) * w;
      const sy = (-proj.y * 0.5 + 0.5) * h;
      if (sx < 40 || sx > w - 40 || sy < 40 || sy > h - 40) return;

      let text = (this.kannadaEnabled && item.name_kn) ? item.name_kn : item.name;
      if (this.kannadaEnabled && item.name_kn && this.hasMissingGlyphs(item.name_kn)) {
        text = item.name;
      }
      candidates.push({ item, text, wy, sx, sy, dist });
    };

    for (const p of this.places) addIfVisible(p);
    for (const l of this.lakes) addIfVisible(l);

    // Item 3: At < 800 m altitude, if labels are sparse (< 3), show nearest landmarks.json names (with source field)
    if (altAGL < 800 && candidates.length < 3 && Array.isArray(window.loadedLandmarksList)) {
      for (const lm of window.loadedLandmarksList) {
        const lx = (lm.lon - 77.5946) * (111319.49079327358 * Math.cos(12.9716 * Math.PI / 180));
        const ly = (lm.lat - 12.9716) * 110574;
        const gz = window.sampleElevationAtWorld ? window.sampleElevationAtWorld(lx, ly) : 900;
        const wy = gz * exaggeration + FIXED_PLACE_OFFSET_M;
        proj.set(lx, wy, -ly);
        const dist = proj.distanceTo(camera.position);
        if (dist > 3000 || dist < 30) continue;
        proj.project(camera);
        if (proj.z < -1 || proj.z > 1) continue;
        const sx = (proj.x * 0.5 + 0.5) * w;
        const sy = (-proj.y * 0.5 + 0.5) * h;
        if (sx < 40 || sx > w - 40 || sy < 40 || sy > h - 40) continue;
        candidates.push({
          item: { id: `landmarks.json:${lm.name}`, name: lm.name, tier: "landmark", priority: 1.5, x: lx, y: ly, ground_z: gz, isLake: false },
          text: lm.name, wy, sx, sy, dist
        });
      }
    }

    candidates.sort((a, b) => {
      if (b.item.priority !== a.item.priority) return b.item.priority - a.item.priority;
      return a.dist - b.dist;
    });

    // Compute screen-space overlap share BEFORE declutter
    const candBoxes = candidates.map(c => {
      const bw = Math.min(260, Math.max(70, c.text.length * 8.5 + 20));
      const bh = 28;
      return [c.sx - bw * 0.5, c.sy - bh * 0.5, c.sx + bw * 0.5, c.sy + bh * 0.5];
    });
    let preOverlaps = 0;
    for (let i = 0; i < candBoxes.length; i++) {
      const a = candBoxes[i];
      for (let j = i + 1; j < candBoxes.length; j++) {
        const b = candBoxes[j];
        if (!(a[2] < b[0] || a[0] > b[2] || a[3] < b[1] || a[1] > b[3])) {
          preOverlaps++;
          break;
        }
      }
    }
    const overlapBeforeDeclutter = candBoxes.length >= 2 ? preOverlaps / candBoxes.length : 0;

    // Screen-space overlap decluttering
    const accepted = [];
    const boxes = [];
    for (let idx = 0; idx < candidates.length; idx++) {
      const c = candidates[idx];
      if (accepted.length >= MAX_SLOTS) break;
      const [x0, y0, x1, y1] = candBoxes[idx];
      let overlaps = false;
      for (const b of boxes) {
        if (!(x1 < b[0] || x0 > b[2] || y1 < b[1] || y0 > b[3])) {
          overlaps = true;
          break;
        }
      }
      if (!overlaps) {
        accepted.push({ ...c, box: [x0, y0, x1, y1] });
        boxes.push([x0, y0, x1, y1]);
      }
    }

    this.lastStats = {
      candidatesInFrustum: candidates.length,
      labelsDrawn: accepted.length,
      removedByDeclutter: candidates.length - accepted.length,
      overlapBeforeDeclutter
    };

    this.activeLabels = accepted.map(a => ({ ...a.item, text: a.text, box: a.box }));
    const atlasKey = accepted.map(a => `${a.item.id}:${a.text}`).join("|");
    const needRedraw = atlasKey !== this.lastAtlasKey;

    if (needRedraw) {
      this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    }

    for (let i = 0; i < accepted.length; i++) {
      const a = accepted[i];
      this.aWorldPos[i * 3] = a.item.x;
      this.aWorldPos[i * 3 + 1] = a.wy;
      this.aWorldPos[i * 3 + 2] = -a.item.y;

      const col = i % ATLAS_COLS;
      const row = Math.floor(i / ATLAS_COLS);
      const u0 = col / ATLAS_COLS;
      const v0 = 1.0 - (row + 1) / ATLAS_ROWS;
      const uSize = 1.0 / ATLAS_COLS;
      const vSize = 1.0 / ATLAS_ROWS;
      this.aSlotUv[i * 4] = u0;
      this.aSlotUv[i * 4 + 1] = v0;
      this.aSlotUv[i * 4 + 2] = uSize;
      this.aSlotUv[i * 4 + 3] = vSize;

      this.aSize[i * 2] = 280.0;
      this.aSize[i * 2 + 1] = 26.0;

      if (needRedraw) {
        const px = col * SLOT_W;
        const py = row * SLOT_H;
        this.ctx.save();
        this.ctx.font = a.item.isLake ? "italic 600 22px system-ui, -apple-system, sans-serif" : "600 22px system-ui, -apple-system, sans-serif";
        this.ctx.textAlign = "center";
        this.ctx.textBaseline = "middle";
        const tw = Math.min(SLOT_W - 24, this.ctx.measureText(a.text).width + 26);
        this.ctx.fillStyle = a.item.isLake ? "rgba(12, 34, 58, 0.78)" : "rgba(15, 23, 42, 0.78)";
        this.ctx.beginPath();
        this.ctx.roundRect(px + (SLOT_W - tw) * 0.5, py + 6, tw, SLOT_H - 12, 8);
        this.ctx.fill();
        this.ctx.strokeStyle = a.item.isLake ? "rgba(56, 189, 248, 0.55)" : "rgba(148, 163, 184, 0.45)";
        this.ctx.lineWidth = 1.5;
        this.ctx.stroke();
        this.ctx.fillStyle = a.item.isLake ? "#bae6fd" : "#f8fafc";
        this.ctx.fillText(a.text, px + SLOT_W * 0.5, py + SLOT_H * 0.5 + 1, SLOT_W - 32);
        this.ctx.restore();
      }
    }

    if (needRedraw) {
      this.texture.needsUpdate = true;
      this.lastAtlasKey = atlasKey;
    }

    this.geometry.instanceCount = accepted.length;
    this.geometry.attributes.aWorldPos.needsUpdate = true;
    this.geometry.attributes.aSlotUv.needsUpdate = true;
    this.geometry.attributes.aSize.needsUpdate = true;
  }

  getOverlapShare() {
    const n = this.activeLabels.length;
    if (n < 2) return 0;
    let overlaps = 0;
    for (let i = 0; i < n; i++) {
      const a = this.activeLabels[i].box;
      for (let j = i + 1; j < n; j++) {
        const b = this.activeLabels[j].box;
        if (!(a[2] < b[0] || a[0] > b[2] || a[3] < b[1] || a[1] > b[3])) {
          overlaps++;
          break;
        }
      }
    }
    return overlaps / n;
  }
}
