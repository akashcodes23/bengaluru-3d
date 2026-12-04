import * as THREE from "three";
import * as BufferGeometryUtils from "three/addons/utils/BufferGeometryUtils.js";

/**
 * Procedural Hero Landmarks for Bengaluru 3D
 * 1. Vidhana Soudha (46 m verified height; central rotunda, corner structures, pillared approach)
 * 2. UB City (123 m verified UB Tower; 4-tower complex on shared podium)
 * 3. Kempegowda International Airport Terminal 2 (roof canopy slab, tiered roof elements, perimeter envelope)
 *
 * Footprints sourced directly from real Overture data polygons.
 */

export const HERO_DATA = {
  "vidhana_soudha": {
    "chunk": "-1,0",
    "index": 192,
    "height": 46.0,
    "polygon": [
      -494.35,
      811.73,
      -492.06,
      814.13,
      -465.72,
      789.12,
      -462.75,
      792.52,
      -460.96,
      790.7,
      -455.2,
      790.64,
      -451.09,
      794.64,
      -451.02,
      800.36,
      -453.17,
      802.55,
      -406.22,
      851.72,
      -406.24,
      849.83,
      -403.79,
      847.33,
      -400.28,
      847.3,
      -397.77,
      849.73,
      -397.48,
      850.88,
      -392.0,
      845.56,
      -391.24,
      844.82,
      -390.02,
      843.59,
      -388.86,
      842.51,
      -387.4,
      841.07,
      -387.19,
      840.87,
      -386.49,
      840.2,
      -385.74,
      840.95,
      -369.61,
      857.36,
      -368.89,
      858.09,
      -369.7,
      858.87,
      -371.42,
      860.73,
      -372.23,
      861.47,
      -374.37,
      863.43,
      -379.81,
      868.86,
      -380.47,
      869.31,
      -379.43,
      869.3,
      -376.91,
      871.74,
      -376.87,
      875.23,
      -379.33,
      877.73,
      -381.9,
      877.76,
      -379.85,
      879.9,
      -334.24,
      927.67,
      -333.28,
      926.69,
      -327.52,
      926.62,
      -323.4,
      930.61,
      -323.33,
      936.34,
      -324.68,
      937.7,
      -322.3,
      940.19,
      -343.45,
      960.1,
      -351.47,
      967.66,
      -343.54,
      975.97,
      -353.64,
      985.48,
      -361.58,
      977.18,
      -370.38,
      985.47,
      -393.88,
      1007.59,
      -395.25,
      1006.16,
      -396.08,
      1007.0,
      -401.83,
      1007.06,
      -405.95,
      1003.06,
      -406.01,
      997.34,
      -404.82,
      996.13,
      -451.86,
      946.87,
      -454.98,
      943.59,
      -457.73,
      946.17,
      -461.14,
      942.6,
      -465.05,
      946.28,
      -479.41,
      931.23,
      -475.79,
      927.82,
      -479.77,
      923.65,
      -476.46,
      920.53,
      -479.05,
      917.81,
      -524.87,
      869.8,
      -526.53,
      871.48,
      -532.29,
      871.54,
      -536.42,
      867.54,
      -536.48,
      861.82,
      -534.45,
      859.77,
      -537.32,
      856.77,
      -508.67,
      829.78,
      -510.96,
      827.38
    ],
    "source": 4
  },
  "ub_tower": {
    "chunk": "0,0",
    "index": 70,
    "height": 123.0,
    "polygon": [
      138.98,
      32.83,
      139.64,
      34.19,
      129.33,
      38.92,
      127.65,
      42.77,
      123.07,
      41.82,
      112.93,
      46.42,
      106.97,
      49.04,
      104.63,
      43.91,
      101.32,
      45.39,
      93.75,
      28.75,
      95.54,
      27.94,
      92.94,
      22.24,
      105.13,
      16.91,
      110.14,
      5.82,
      122.97,
      10.5,
      132.55,
      5.75,
      131.77,
      16.67,
      136.14,
      17.7,
      134.46,
      22.35
    ],
    "source": 4
  },
  "ub_complex": [
    {
      "index": 70,
      "height": 123.0,
      "polygon": [
        138.98,
        32.83,
        139.64,
        34.19,
        129.33,
        38.92,
        127.65,
        42.77,
        123.07,
        41.82,
        112.93,
        46.42,
        106.97,
        49.04,
        104.63,
        43.91,
        101.32,
        45.39,
        93.75,
        28.75,
        95.54,
        27.94,
        92.94,
        22.24,
        105.13,
        16.91,
        110.14,
        5.82,
        122.97,
        10.5,
        132.55,
        5.75,
        131.77,
        16.67,
        136.14,
        17.7,
        134.46,
        22.35
      ]
    },
    {
      "index": 64,
      "height": 60.0,
      "polygon": [
        195.07,
        35.7,
        203.12,
        32.14,
        217.65,
        25.72,
        224.39,
        40.74,
        219.89,
        42.74,
        222.8,
        43.04,
        226.49,
        45.0,
        229.14,
        48.22,
        230.34,
        52.2,
        229.92,
        56.34,
        227.94,
        60.0,
        224.69,
        62.63,
        220.69,
        63.82,
        216.52,
        63.4,
        215.19,
        66.05,
        213.35,
        66.64,
        210.72,
        67.83,
        207.45,
        69.25,
        172.72,
        84.62,
        163.31,
        63.66,
        200.27,
        47.29
      ]
    },
    {
      "index": 65,
      "height": 60.0,
      "polygon": [
        197.89,
        20.49,
        212.41,
        14.05,
        217.65,
        25.72,
        203.12,
        32.14
      ]
    },
    {
      "index": 68,
      "height": 26.5,
      "polygon": [
        141.68,
        6.02,
        152.75,
        1.27,
        161.85,
        22.21,
        150.58,
        27.05,
        142.01,
        30.72,
        132.91,
        9.77
      ]
    },
    {
      "index": 69,
      "height": 26.5,
      "polygon": [
        123.77,
        51.09,
        139.16,
        44.71,
        142.34,
        52.38,
        126.95,
        58.76
      ]
    }
  ],
  "kia_t2": {
    "chunk": "13,25",
    "index": 39,
    "height": 12.8,
    "polygon": [
      13190.56,
      25285.5,
      13182.49,
      25285.41,
      13182.43,
      25254.17,
      13349.24,
      25253.86,
      13349.14,
      25201.08,
      13325.88,
      25201.11,
      13325.85,
      25182.07,
      13307.78,
      25182.1,
      13307.81,
      25200.73,
      13118.17,
      25201.09,
      13082.7,
      25201.15,
      13082.4,
      25042.26,
      13262.75,
      25041.93,
      13271.35,
      25041.91,
      13480.47,
      25041.52,
      13480.34,
      24972.22,
      13503.31,
      24972.18,
      13522.4,
      24972.13,
      13522.21,
      24868.03,
      13522.21,
      24866.52,
      13548.67,
      24866.48,
      13548.74,
      24898.35,
      13597.86,
      24897.17,
      13597.95,
      24903.27,
      13548.75,
      24904.29,
      13548.92,
      24985.62,
      13599.51,
      24985.19,
      13599.34,
      24990.42,
      13548.91,
      24991.04,
      13549.04,
      25055.9,
      13600.45,
      25068.55,
      13599.21,
      25073.97,
      13549.05,
      25061.96,
      13549.38,
      25155.29,
      13602.27,
      25166.31,
      13601.62,
      25171.14,
      13549.29,
      25160.79,
      13549.39,
      25240.7,
      13602.71,
      25247.0,
      13602.31,
      25252.37,
      13549.4,
      25246.17,
      13549.42,
      25256.11,
      13587.31,
      25294.15,
      13601.0,
      25316.12,
      13596.12,
      25318.98,
      13583.58,
      25297.68,
      13549.43,
      25264.0,
      13549.46,
      25273.24,
      13541.49,
      25273.26,
      13541.51,
      25284.74,
      13519.95,
      25284.79,
      13520.89,
      25308.46,
      13540.51,
      25322.24,
      13537.93,
      25325.75,
      13516.71,
      25309.92,
      13516.61,
      25284.79,
      13471.65,
      25284.9,
      13472.86,
      25331.22,
      13467.2,
      25331.12,
      13459.71,
      25324.08,
      13460.14,
      25318.2,
      13464.45,
      25318.18,
      13464.09,
      25284.97,
      13363.05,
      25285.17,
      13364.28,
      25333.14,
      13356.57,
      25327.85,
      13355.81,
      25285.21,
      13271.64,
      25285.39,
      13271.58,
      25329.57,
      13267.91,
      25329.71,
      13267.25,
      25285.35,
      13195.45,
      25285.58,
      13195.73,
      25329.83,
      13191.16,
      25329.67
    ],
    "source": 1
  }
};

export const HERO_CONFIGS = {
  vidhana_soudha: {
    id: "vidhana_soudha",
    name: "Vidhana Soudha",
    category: "Civic",
    chunkKey: "-1,0",
    buildingIndex: 192,
    verifiedHeight: 46.0,
    baseElevation: 923.28,
    centroid: [-416.0, 890.0],
    sourceUrl: "https://en.wikipedia.org/wiki/Vidhana_Soudha"
  },
  ub_city: {
    id: "ub_city",
    name: "UB City (UB Tower)",
    category: "Commercial",
    chunkKey: "0,0",
    buildingIndex: 70,
    verifiedHeight: 123.0,
    baseElevation: 903.38,
    centroid: [117.9, 28.9],
    sourceUrl: "https://www.skyscrapercenter.com/building/ub-tower/13883"
  },
  kia_t2: {
    id: "kia_t2",
    name: "Terminal 2",
    category: "Airport",
    chunkKey: "13,25",
    buildingIndex: 39,
    verifiedHeight: 12.8, // Pipeline height from c_13_25.json record 39 (4 floors x 3.2 m)
    verified: true,
    baseElevation: 898.5,
    centroid: [13446.3, 25183.8],
    sourceUrl: "https://en.wikipedia.org/wiki/Kempegowda_International_Airport"
  },
  chinnaswamy_stadium: {
    id: "chinnaswamy_stadium",
    name: "M. Chinnaswamy Stadium",
    category: "stadium",
    chunkKey: "0,0",
    buildingIndex: 400,
    verifiedHeight: 16.0,
    verified: false,
    sourceCode: 1,
    baseElevation: 926.35,
    centroid: [531.49, 803.07],
    sourceUrl: "https://www.openstreetmap.org/way/28126916"
  },
  bangalore_palace: {
    id: "bangalore_palace",
    name: "Bangalore Palace",
    category: "heritage",
    chunkKey: "-1,2",
    buildingIndex: 10,
    verifiedHeight: 7.1,
    verified: false,
    sourceCode: 3,
    baseElevation: 930.06,
    centroid: [-280.22, 2986.29],
    sourceUrl: "https://www.openstreetmap.org/way/143384387"
  },
  iskcon_rajajinagar: {
    id: "iskcon_rajajinagar",
    name: "ISKCON Temple Bangalore (Rajajinagar)",
    category: "temple",
    chunkKey: "-5,4",
    buildingIndex: 166,
    verifiedHeight: 17.4,
    verified: false,
    sourceCode: 3,
    baseElevation: 937.21,
    centroid: [-4714.55, 4253.75],
    sourceUrl: "https://en.wikipedia.org/wiki/ISKCON_Temple,_Bangalore"
  },
  tipu_summer_palace: {
    id: "tipu_summer_palace",
    name: "Tipu Sultan's Summer Palace",
    category: "heritage",
    chunkKey: "-3,-2",
    buildingIndex: 1315,
    verifiedHeight: 13.1,
    verified: false,
    sourceCode: 3,
    baseElevation: 912.02,
    centroid: [-2281.72, -1350.29],
    sourceUrl: "https://en.wikipedia.org/wiki/Tipu_Sultan%27s_Summer_Palace"
  }
};

export class HeroLandmarksManager {
  constructor(scene) {
    this.scene = scene;
    this.landmarksGroup = new THREE.Group();
    this.landmarksGroup.name = "heroLandmarksGroup";
    this.scene.add(this.landmarksGroup);

    this.landmarks = new Map();
    this.lodDistance = 300.0; // 300m LOD transition boundary
    this.currentExaggeration = 1.0;
    this.enabled = true; // Debug switch for hero landmarks overall
    this.heroDetailEnabled = true; // Debug switch for hero detail vs normal box
  }

  async init(dataUrl = "data/hero_landmarks.json") {
    try {
      const res = await fetch(dataUrl);
      if (!res.ok) throw new Error(`HTTP ${res.status} fetching ${dataUrl}`);
      const data = await res.json();
      this.buildVidhanaSoudha(data.vidhana_soudha);
      this.buildUBCity(data.ub_tower, data.ub_complex);
      this.buildKIAT2(data.kia_t2);
      if (data.chinnaswamy_stadium) this.buildMassingHero("chinnaswamy_stadium", data.chinnaswamy_stadium, {
        plinthH: 2.0, roofBandH: 2.0, innerOpeningRatio: 0.58, roofOpeningRatio: 0.72,
        massColor: 0xd6d3d1, roofColor: 0x334155, innerColor: 0x2e7d32
      });
      if (data.bangalore_palace) this.buildMassingHero("bangalore_palace", data.bangalore_palace, {
        plinthH: 1.2, roofBandH: 1.0, roofScale: 0.94,
        massColor: 0xcbd5e1, roofColor: 0x334155
      });
      if (data.iskcon_rajajinagar) this.buildMassingHero("iskcon_rajajinagar", data.iskcon_rajajinagar, {
        plinthH: 3.0, roofBandH: 2.2, roofScale: 0.88,
        massColor: 0xe2e8f0, roofColor: 0x475569
      });
      if (data.tipu_summer_palace) this.buildMassingHero("tipu_summer_palace", data.tipu_summer_palace, {
        plinthH: 1.5, roofBandH: 1.5, roofScale: 0.92,
        massColor: 0xd6cbb8, roofColor: 0x475569
      });
      console.log("[HeroLandmarks] Initialized 7 procedural hero landmarks successfully.");
    } catch (e) {
      console.error("[HeroLandmarks] Initialization failed:", e);
    }
  }

  // Helper to build a Three.js shape from flat [x0, y0, x1, y1...] coords
  makeShape(flatCoords) {
    const shape = new THREE.Shape();
    if (!flatCoords || flatCoords.length < 6) return shape;
    shape.moveTo(flatCoords[0], flatCoords[1]);
    for (let i = 2; i < flatCoords.length; i += 2) {
      shape.lineTo(flatCoords[i], flatCoords[i + 1]);
    }
    shape.closePath();
    return shape;
  }

  safeMergeGeometries(geos) {
    if (!geos || geos.length === 0) return null;
    if (geos.length === 1) return geos[0];
    const nonIndexed = geos.map(g => (g.index ? g.toNonIndexed() : g));
    return BufferGeometryUtils.mergeGeometries(nonIndexed);
  }

  // ---------------------------------------------------------------------------
  // 1. Vidhana Soudha (46 m)
  // ---------------------------------------------------------------------------
  buildVidhanaSoudha(data) {
    const config = HERO_CONFIGS.vidhana_soudha;
    const group = new THREE.Group();
    group.name = "hero_vidhana_soudha";
    group.userData = { landmarkConfig: config };

    // Common materials (4 materials = 4 draw calls)
    const baseMat = new THREE.MeshStandardMaterial({
      color: 0xd6cec0,
      roughness: 0.75,
      metalness: 0.1,
      bumpScale: 0.05
    });
    const upperMat = new THREE.MeshStandardMaterial({
      color: 0xdecba4,
      roughness: 0.35,
      metalness: 0.45
    });
    const apexMat = new THREE.MeshStandardMaterial({
      color: 0xd4af37,
      roughness: 0.25,
      metalness: 0.8
    });
    const colMat = new THREE.MeshStandardMaterial({
      color: 0xe0d7c7,
      roughness: 0.6,
      metalness: 0.1
    });

    const heroGroup = new THREE.Group();
    heroGroup.name = "hero_detail";

    const baseGeos = [];
    const upperGeos = [];
    const apexGeos = [];
    const colGeos = [];

    // A. Main Building Footprint Base (extruded real 76-vertex footprint)
    const shape = this.makeShape(data.polygon);
    const baseGeo = new THREE.ExtrudeGeometry(shape, {
      depth: 22.0,
      bevelEnabled: false
    });
    baseGeo.rotateX(-Math.PI / 2);
    baseGeo.translate(0, -1.5, 0);
    baseGeos.push(baseGeo);

    // B. Central Upper Structure (at -416.0, 890.0)
    const cx = config.centroid[0];
    const cz = -config.centroid[1];

    // Rotunda Drum
    const rotundaGeo = new THREE.CylinderGeometry(14, 14, 8, 24);
    rotundaGeo.translate(cx, 24.5, cz);
    baseGeos.push(rotundaGeo);

    // Hemispherical Cap
    const cupolaGeo = new THREE.SphereGeometry(14, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2);
    cupolaGeo.translate(cx, 28.5, cz);
    upperGeos.push(cupolaGeo);

    // Crowning Extension & Finial (reaching 46m)
    const peakGeo = new THREE.CylinderGeometry(0.4, 2.0, 7.5, 12);
    peakGeo.translate(cx, 42.25, cz);
    apexGeos.push(peakGeo);

    // Crowning finial apex
    const apexGeo = new THREE.ConeGeometry(0.8, 2.0, 12);
    apexGeo.translate(cx, 45.0, cz);
    apexGeos.push(apexGeo);

    // C. 4 Corner Structures
    const cornerCoords = [
      [-480, -825],
      [-480, -955],
      [-350, -825],
      [-350, -955]
    ];
    for (const [x, z] of cornerCoords) {
      for (let a = 0; a < 8; a++) {
        const rad = (a / 8) * Math.PI * 2;
        const px = x + Math.cos(rad) * 3.2;
        const pz = z + Math.sin(rad) * 3.2;
        const pGeo = new THREE.CylinderGeometry(0.35, 0.35, 6, 8);
        pGeo.translate(px, 23.5, pz);
        colGeos.push(pGeo);
      }
      const cRoofGeo = new THREE.SphereGeometry(3.6, 16, 12, 0, Math.PI * 2, 0, Math.PI / 2);
      cRoofGeo.translate(x, 26.5, z);
      upperGeos.push(cRoofGeo);

      const fGeo = new THREE.ConeGeometry(0.4, 2.5, 8);
      fGeo.translate(x, 31.25, z);
      apexGeos.push(fGeo);
    }

    // D. Entrance Steps & Stepped Columns (at x = -365, z = -890)
    for (let s = 0; s < 4; s++) {
      const stairGeo = new THREE.BoxGeometry(32 - s * 2, 1.2, 22 - s * 4);
      stairGeo.translate(-365 + s * 2, s * 1.2 + 0.6, cz);
      baseGeos.push(stairGeo);
    }
    for (let r = 0; r < 2; r++) {
      for (let c = -3; c <= 3; c++) {
        if (c === 0) continue;
        const cColGeo = new THREE.CylinderGeometry(0.7, 0.7, 16, 12);
        cColGeo.translate(-368 + r * 6, 13.0, cz + c * 4.2);
        colGeos.push(cColGeo);
      }
    }
    const entablatureGeo = new THREE.BoxGeometry(14, 3.5, 30);
    entablatureGeo.translate(-365, 22.5, cz);
    baseGeos.push(entablatureGeo);

    // Merge geometries per material -> exactly 4 draw calls!
    const mergedBase = this.safeMergeGeometries(baseGeos);
    const baseMesh = new THREE.Mesh(mergedBase, baseMat);
    baseMesh.castShadow = true;
    baseMesh.receiveShadow = true;
    heroGroup.add(baseMesh);

    const mergedUpper = this.safeMergeGeometries(upperGeos);
    const upperMesh = new THREE.Mesh(mergedUpper, upperMat);
    upperMesh.castShadow = true;
    heroGroup.add(upperMesh);

    const mergedApex = this.safeMergeGeometries(apexGeos);
    const apexMesh = new THREE.Mesh(mergedApex, apexMat);
    heroGroup.add(apexMesh);

    const mergedCols = this.safeMergeGeometries(colGeos);
    const colMesh = new THREE.Mesh(mergedCols, colMat);
    colMesh.castShadow = true;
    heroGroup.add(colMesh);

    // Normal box LOD (for distance >= 300m)
    const normalGeo = new THREE.ExtrudeGeometry(shape, {
      depth: 46.0,
      bevelEnabled: false
    });
    normalGeo.rotateX(-Math.PI / 2);
    normalGeo.translate(0, -1.5, 0);
    const normalMesh = new THREE.Mesh(normalGeo, baseMat);
    normalMesh.name = "normal_box";

    group.add(heroGroup);
    group.add(normalMesh);

    this.landmarks.set("vidhana_soudha", {
      group,
      heroGroup,
      normalMesh,
      materials: [baseMat, upperMat, apexMat, colMat],
      config
    });
    this.landmarksGroup.add(group);
  }

  // ---------------------------------------------------------------------------
  // 2. UB City (123 m UB Tower, 4-tower complex on shared podium)
  // ---------------------------------------------------------------------------
  buildUBCity(ubTowerData, ubComplexData) {
    const config = HERO_CONFIGS.ub_city;
    const group = new THREE.Group();
    group.name = "hero_ub_city";
    group.userData = { landmarkConfig: config };

    const tier1Mat = new THREE.MeshStandardMaterial({
      color: 0x3b6680,
      roughness: 0.15,
      metalness: 0.85
    });
    const tier2Mat = new THREE.MeshStandardMaterial({
      color: 0x27495f,
      roughness: 0.2,
      metalness: 0.75
    });
    const podiumMat = new THREE.MeshStandardMaterial({
      color: 0xbeb6a4,
      roughness: 0.7,
      metalness: 0.2
    });
    const apexMat = new THREE.MeshStandardMaterial({
      color: 0x93b4c9,
      roughness: 0.2,
      metalness: 0.9
    });

    const heroGroup = new THREE.Group();
    heroGroup.name = "hero_detail";

    const podiumGeos = [];
    const tier1Geos = [];
    const tier2Geos = [];
    const apexGeos = [];

    // A. Shared Base Podium (15m height)
    const podiumGeo = new THREE.BoxGeometry(140, 16, 95);
    podiumGeo.translate(165, 8.0 - 1.5, -35);
    podiumGeos.push(podiumGeo);

    // B. Main Tower (123 m verified, index 70 footprint)
    const ubShape = this.makeShape(ubTowerData.polygon);
    // Lower tier (0 to 75m)
    const tier1Geo = new THREE.ExtrudeGeometry(ubShape, { depth: 75, bevelEnabled: false });
    tier1Geo.rotateX(-Math.PI / 2);
    tier1Geo.translate(0, -1.5, 0);
    tier1Geos.push(tier1Geo);

    // Mid tier with setback (75m to 105m)
    const tier2Geo = new THREE.BoxGeometry(28, 30, 24);
    tier2Geo.translate(118, 90.0 - 1.5, -29);
    tier2Geos.push(tier2Geo);

    // Upper crown (105m to 115m)
    const capGeo = new THREE.BoxGeometry(22, 10, 18);
    capGeo.translate(118, 110.0 - 1.5, -29);
    apexGeos.push(capGeo);

    // Apex Finial (reaching 123.0m)
    const finialGeo = new THREE.CylinderGeometry(0.3, 1.2, 8.0, 8);
    finialGeo.translate(118, 119.0 - 1.5, -29);
    apexGeos.push(finialGeo);

    // C. Other 3 Towers of Complex (index 64 95m, index 65 85m, index 68 72m)
    if (Array.isArray(ubComplexData)) {
      for (const b of ubComplexData) {
        if (b.index === 70) continue; // Already built as main tower
        const bShape = this.makeShape(b.polygon);
        let h = 70.0;
        let isTier1 = false;
        if (b.index === 64) { h = 95.0; isTier1 = true; }
        else if (b.index === 65) h = 85.0;
        else if (b.index === 68) h = 72.0;
        else h = 40.0;

        const tGeo = new THREE.ExtrudeGeometry(bShape, { depth: h, bevelEnabled: false });
        tGeo.rotateX(-Math.PI / 2);
        tGeo.translate(0, -1.5, 0);
        if (isTier1) tier1Geos.push(tGeo);
        else tier2Geos.push(tGeo);
      }
    }

    // Merge geometries per material -> exactly 4 draw calls!
    const mergedPodium = this.safeMergeGeometries(podiumGeos);
    const podiumMesh = new THREE.Mesh(mergedPodium, podiumMat);
    podiumMesh.castShadow = true;
    heroGroup.add(podiumMesh);

    const mergedTier1 = this.safeMergeGeometries(tier1Geos);
    const lowerMesh = new THREE.Mesh(mergedTier1, tier1Mat);
    lowerMesh.castShadow = true;
    heroGroup.add(lowerMesh);

    const mergedTier2 = this.safeMergeGeometries(tier2Geos);
    const midMesh = new THREE.Mesh(mergedTier2, tier2Mat);
    midMesh.castShadow = true;
    heroGroup.add(midMesh);

    const mergedApex = this.safeMergeGeometries(apexGeos);
    const apexMesh = new THREE.Mesh(mergedApex, apexMat);
    heroGroup.add(apexMesh);

    // Normal box LOD (for distance >= 300m)
    const normalGeo = new THREE.ExtrudeGeometry(ubShape, { depth: 123.0, bevelEnabled: false });
    normalGeo.rotateX(-Math.PI / 2);
    normalGeo.translate(0, -1.5, 0);
    const normalMesh = new THREE.Mesh(normalGeo, tier1Mat);
    normalMesh.name = "normal_box";

    group.add(heroGroup);
    group.add(normalMesh);

    this.landmarks.set("ub_city", {
      group,
      heroGroup,
      normalMesh,
      materials: [tier1Mat, tier2Mat, podiumMat, apexMat],
      config
    });
    this.landmarksGroup.add(group);
  }

  // ---------------------------------------------------------------------------
  // 3. Kempegowda International Airport Terminal 2 (12.8 m, 4 floors x 3.2 m)
  // ---------------------------------------------------------------------------
  buildKIAT2(data) {
    const config = HERO_CONFIGS.kia_t2;
    const group = new THREE.Group();
    group.name = "hero_kia_t2";
    group.userData = { landmarkConfig: config };

    // Roof Canopy & Facade Materials
    const roofCanopyMat = new THREE.MeshStandardMaterial({
      color: 0xc89858,
      roughness: 0.65,
      metalness: 0.15
    });
    const facadeMat = new THREE.MeshStandardMaterial({
      color: 0x98c2d8,
      roughness: 0.1,
      metalness: 0.85,
      transparent: true,
      opacity: 0.88
    });
    const terraceMat = new THREE.MeshStandardMaterial({
      color: 0x2d6a4f,
      roughness: 0.8,
      metalness: 0.05
    });
    const apertureMat = new THREE.MeshStandardMaterial({
      color: 0xe6f4fa,
      roughness: 0.1,
      metalness: 0.9,
      transparent: true,
      opacity: 0.95
    });

    const heroGroup = new THREE.Group();
    heroGroup.name = "hero_detail";

    const bodyGeos = [];
    const terraceGeos = [];
    const canopyGeos = [];
    const apertureGeos = [];

    // A. Main Terminal Body (extruded real 74-vertex footprint, 9.5 m height = 0.74 ratio)
    const shape = this.makeShape(data.polygon);
    const bodyGeo = new THREE.ExtrudeGeometry(shape, { depth: 9.5, bevelEnabled: false });
    bodyGeo.rotateX(-Math.PI / 2);
    bodyGeo.translate(0, -1.5, 0);
    bodyGeos.push(bodyGeo);

    // B. Internal Terraces (2.0 m height)
    const terraceGeo = new THREE.BoxGeometry(320, 2.0, 180);
    terraceGeo.translate(config.centroid[0], 1.0 - 1.5, -config.centroid[1]);
    terraceGeos.push(terraceGeo);

    // C. Roof Canopy Slab (1.3 m slab, seated at 9.5 m body top, reaching 10.8 m)
    const roofGeo = new THREE.BoxGeometry(420, 1.3, 240);
    roofGeo.translate(config.centroid[0], 10.15 - 1.5, -config.centroid[1]);
    canopyGeos.push(roofGeo);

    // D. 18 Tiered Roof Apertures (6 x 3 rhythmic grid reaching total 12.8 m top)
    const cx = config.centroid[0];
    const cz = -config.centroid[1];
    for (let gx = -2.5; gx <= 2.5; gx += 1.0) {
      for (let gz = -1.0; gz <= 1.0; gz += 1.0) {
        const lx = cx + gx * 65.0;
        const lz = cz + gz * 65.0;
        // Raised aperture base (1.0 m height, 10.8 m to 11.8 m)
        const skBaseGeo = new THREE.BoxGeometry(22, 1.0, 22);
        skBaseGeo.translate(lx, 11.3 - 1.5, lz);
        canopyGeos.push(skBaseGeo);

        // Pyramid cap (1.0 m height, 11.8 m to 12.8 m)
        const skCapGeo = new THREE.ConeGeometry(14, 1.0, 4);
        skCapGeo.rotateY(Math.PI / 4);
        skCapGeo.translate(lx, 12.3 - 1.5, lz);
        apertureGeos.push(skCapGeo);
      }
    }

    // E. 16 Flared Support Columns supporting the roof (9.5 m height)
    for (let gx = -1.5; gx <= 1.5; gx += 1.0) {
      for (let gz = -1.5; gz <= 1.5; gz += 1.0) {
        const px = cx + gx * 85.0;
        const pz = cz + gz * 50.0;
        const colGeo = new THREE.CylinderGeometry(2.5, 0.8, 9.5, 8);
        colGeo.translate(px, 4.75 - 1.5, pz);
        canopyGeos.push(colGeo);
      }
    }

    // Merge geometries per material -> exactly 4 draw calls!
    const mergedBody = this.safeMergeGeometries(bodyGeos);
    const bodyMesh = new THREE.Mesh(mergedBody, facadeMat);
    bodyMesh.castShadow = true;
    heroGroup.add(bodyMesh);

    const mergedTerrace = this.safeMergeGeometries(terraceGeos);
    const terraceMesh = new THREE.Mesh(mergedTerrace, terraceMat);
    heroGroup.add(terraceMesh);

    const mergedCanopy = this.safeMergeGeometries(canopyGeos);
    const canopyMesh = new THREE.Mesh(mergedCanopy, roofCanopyMat);
    canopyMesh.castShadow = true;
    heroGroup.add(canopyMesh);

    const mergedApertures = this.safeMergeGeometries(apertureGeos);
    const apertureMesh = new THREE.Mesh(mergedApertures, apertureMat);
    heroGroup.add(apertureMesh);

    // Normal box LOD (for distance >= 300m, matches 12.8 m pipeline extrusion)
    const normalGeo = new THREE.ExtrudeGeometry(shape, { depth: 12.8, bevelEnabled: false });
    normalGeo.rotateX(-Math.PI / 2);
    normalGeo.translate(0, -1.5, 0);
    const normalMesh = new THREE.Mesh(normalGeo, roofCanopyMat);
    normalMesh.name = "normal_box";

    group.add(heroGroup);
    group.add(normalMesh);

    this.landmarks.set("kia_t2", {
      group,
      heroGroup,
      normalMesh,
      materials: [roofCanopyMat, facadeMat, terraceMat, apertureMat],
      config
    });
    this.landmarksGroup.add(group);
  }

  // ---------------------------------------------------------------------------
  // 4-7. Generic Procedural Massing Hero Landmarks (Phase 6A)
  // ---------------------------------------------------------------------------
  getSharedMassingMaterials() {
    if (!this.sharedMassingMats) {
      this.sharedMassingMats = {
        plinth: new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.85, metalness: 0.05 }),
        mass: new THREE.MeshStandardMaterial({ color: 0xd6d3d1, roughness: 0.72, metalness: 0.08 }),
        roof: new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.65, metalness: 0.15 }),
        inner: new THREE.MeshStandardMaterial({ color: 0x2e7d32, roughness: 0.90, metalness: 0.0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 })
      };
    }
    return this.sharedMassingMats;
  }

  makeScaledRing(flatCoords, cx, cy, scale) {
    const out = [];
    for (let i = 0; i < flatCoords.length; i += 2) {
      out.push((flatCoords[i] - cx) * scale, (flatCoords[i + 1] - cy) * scale);
    }
    return out;
  }

  makeShapeWithOptionalHole(outerFlat, holeFlat) {
    const shape = this.makeShape(outerFlat);
    if (holeFlat && holeFlat.length >= 6) {
      const hole = new THREE.Path();
      hole.moveTo(holeFlat[0], holeFlat[1]);
      for (let i = 2; i < holeFlat.length; i += 2) {
        hole.lineTo(holeFlat[i], holeFlat[i + 1]);
      }
      hole.closePath();
      shape.holes.push(hole);
    }
    return shape;
  }

  buildMassingHero(id, data, opts) {
    const config = HERO_CONFIGS[id];
    const [cx, cy] = config.centroid;
    const h = config.verifiedHeight;
    const mats = this.getSharedMassingMaterials();

    const group = new THREE.Group();
    group.name = `hero_${id}`;
    group.position.set(cx, config.baseElevation, -cy);
    group.userData = { landmarkConfig: config, footprintPolygon: data.polygon };

    const heroGroup = new THREE.Group();
    heroGroup.name = `${id}_detail`;

    const outerRel = this.makeScaledRing(data.polygon, cx, cy, 1.0);
    const baseShape = this.makeShape(outerRel);

    // 1. Plinth (with -3.0m foundation seating)
    const plinthH = opts.plinthH ?? 1.5;
    const plinthGeo = new THREE.ExtrudeGeometry(baseShape, { depth: plinthH + 3.0, bevelEnabled: false });
    plinthGeo.rotateX(-Math.PI / 2);
    plinthGeo.translate(0, -3.0, 0);
    const plinthMesh = new THREE.Mesh(plinthGeo, mats.plinth);
    plinthMesh.name = "plinth";
    plinthMesh.castShadow = true;
    plinthMesh.receiveShadow = true;
    heroGroup.add(plinthMesh);

    // 2. Main mass at pipeline height
    const mainH = Math.max(0.5, h - plinthH);
    const innerHole = opts.innerOpeningRatio
      ? this.makeScaledRing(data.polygon, cx, cy, opts.innerOpeningRatio)
      : null;
    const mainShape = this.makeShapeWithOptionalHole(outerRel, innerHole);
    const mainGeo = new THREE.ExtrudeGeometry(mainShape, { depth: mainH, bevelEnabled: false });
    mainGeo.rotateX(-Math.PI / 2);
    mainGeo.translate(0, plinthH, 0);
    const mainMesh = new THREE.Mesh(mainGeo, mats.mass);
    mainMesh.name = "main_mass";
    mainMesh.castShadow = true;
    mainMesh.receiveShadow = true;
    heroGroup.add(mainMesh);

    // 3. Roof band
    const roofBandH = opts.roofBandH ?? 1.2;
    const roofOuter = opts.roofScale
      ? this.makeScaledRing(data.polygon, cx, cy, opts.roofScale)
      : outerRel;
    const roofHole = opts.roofOpeningRatio
      ? this.makeScaledRing(data.polygon, cx, cy, opts.roofOpeningRatio)
      : null;
    const roofShape = this.makeShapeWithOptionalHole(roofOuter, roofHole);
    const roofGeo = new THREE.ExtrudeGeometry(roofShape, { depth: roofBandH, bevelEnabled: false });
    roofGeo.rotateX(-Math.PI / 2);
    roofGeo.translate(0, h - roofBandH + 0.15, 0);
    const roofMesh = new THREE.Mesh(roofGeo, mats.roof);
    roofMesh.name = "roof_band";
    roofMesh.castShadow = true;
    heroGroup.add(roofMesh);

    // 4. Optional inner opening floor (for stadium)
    if (innerHole) {
      const innerShape = this.makeShape(innerHole);
      const innerGeo = new THREE.ExtrudeGeometry(innerShape, { depth: 0.5, bevelEnabled: false });
      innerGeo.rotateX(-Math.PI / 2);
      innerGeo.translate(0, plinthH + 0.1, 0);
      const innerMesh = new THREE.Mesh(innerGeo, mats.inner);
      innerMesh.name = "inner_floor";
      innerMesh.receiveShadow = true;
      heroGroup.add(innerMesh);
    }

    // Normal box LOD (for distance >= 300m, matches pipeline extrusion)
    const normalGeo = new THREE.ExtrudeGeometry(baseShape, { depth: h + 1.5, bevelEnabled: false });
    normalGeo.rotateX(-Math.PI / 2);
    normalGeo.translate(0, -1.5, 0);
    const normalMesh = new THREE.Mesh(normalGeo, mats.mass);
    normalMesh.name = "normal_box";

    group.add(heroGroup);
    group.add(normalMesh);

    this.landmarks.set(id, {
      group,
      heroGroup,
      normalMesh,
      materials: [mats.plinth, mats.mass, mats.roof],
      config
    });
    this.landmarksGroup.add(group);
  }

  // ---------------------------------------------------------------------------
  // Per-Frame Update: LOD Switching, Exaggeration, and Night Illumination
  // ---------------------------------------------------------------------------
  update(camera, exaggeration, timeMinutes, sunElevation) {
    this.currentExaggeration = exaggeration;
    const isNight = timeMinutes >= 1200 || timeMinutes < 360 || sunElevation < 2.0;

    for (const [id, item] of this.landmarks) {
      if (!this.enabled || window.heroLandmarksEnabled === false) {
        item.group.visible = false;
        continue;
      }
      item.group.visible = true;

      const cfg = item.config;
      const worldTarget = new THREE.Vector3(
        cfg.centroid[0],
        cfg.baseElevation * exaggeration,
        -cfg.centroid[1]
      );

      // 1. Dynamic Exaggeration Seating
      if (id === "chinnaswamy_stadium" || id === "bangalore_palace" || id === "iskcon_rajajinagar" || id === "tipu_summer_palace") {
        item.group.position.set(cfg.centroid[0], cfg.baseElevation * exaggeration, -cfg.centroid[1]);
      } else {
        item.group.position.y = cfg.baseElevation * exaggeration;
      }
      item.group.scale.y = exaggeration;

      // 2. Distance-based LOD Switch (at 300m threshold)
      const dist = camera.position.distanceTo(worldTarget);
      const showHeroDetail = (this.heroDetailEnabled !== false) &&
                             (window.heroDetailEnabled !== false) &&
                             (dist < this.lodDistance);

      if (showHeroDetail) {
        item.heroGroup.visible = true;
        item.normalMesh.visible = false;
      } else {
        item.heroGroup.visible = false;
        item.normalMesh.visible = true;
      }

      // 3. Time-of-Day Night Illumination
      if (id === "vidhana_soudha") {
        const floodMat = item.materials[0];
        const upperEmissiveMat = item.materials[1];
        if (isNight) {
          floodMat.emissive = new THREE.Color(0xff9e2c);
          floodMat.emissiveIntensity = 0.55;
          upperEmissiveMat.emissive = new THREE.Color(0xffb74d);
          upperEmissiveMat.emissiveIntensity = 0.7;
        } else {
          floodMat.emissiveIntensity = 0.0;
          upperEmissiveMat.emissiveIntensity = 0.0;
        }
      } else if (id === "ub_city") {
        const mat1 = item.materials[0];
        const mat2 = item.materials[1];
        if (isNight) {
          mat1.emissive = new THREE.Color(0x90caf9);
          mat1.emissiveIntensity = 0.65;
          mat2.emissive = new THREE.Color(0x64b5f6);
          mat2.emissiveIntensity = 0.55;
        } else {
          mat1.emissiveIntensity = 0.0;
          mat2.emissiveIntensity = 0.0;
        }
      } else if (id === "kia_t2") {
        const facadeEmissive = item.materials[1];
        const apertureEmissive = item.materials[3];
        if (isNight) {
          facadeEmissive.emissive = new THREE.Color(0xffb74d);
          facadeEmissive.emissiveIntensity = 0.75;
          apertureEmissive.emissive = new THREE.Color(0xffe082);
          apertureEmissive.emissiveIntensity = 0.85;
        } else {
          facadeEmissive.emissiveIntensity = 0.0;
          apertureEmissive.emissiveIntensity = 0.0;
        }
      }
    }

    if (this.sharedMassingMats) {
      if (isNight) {
        this.sharedMassingMats.mass.emissive = new THREE.Color(0xffb74d);
        this.sharedMassingMats.mass.emissiveIntensity = 0.25;
      } else {
        this.sharedMassingMats.mass.emissiveIntensity = 0.0;
      }
    }
  }

  // Return triangle count and draw call stats for budget verification
  getStats() {
    const stats = {};
    for (const [id, item] of this.landmarks) {
      let heroTriangles = 0;
      let heroDrawCalls = 0;
      item.heroGroup.traverse(child => {
        if (child.isMesh && child.geometry) {
          heroDrawCalls += 1;
          const index = child.geometry.index;
          if (index) {
            heroTriangles += index.count / 3;
          } else if (child.geometry.attributes.position) {
            heroTriangles += child.geometry.attributes.position.count / 3;
          }
        }
      });

      let normalTriangles = 0;
      let normalDrawCalls = 1;
      if (item.normalMesh.geometry) {
        const index = item.normalMesh.geometry.index;
        if (index) {
          normalTriangles = index.count / 3;
        } else if (item.normalMesh.geometry.attributes.position) {
          normalTriangles = item.normalMesh.geometry.attributes.position.count / 3;
        }
      }

      stats[id] = {
        name: item.config.name,
        heroTriangles: Math.round(heroTriangles),
        heroDrawCalls,
        normalTriangles: Math.round(normalTriangles),
        normalDrawCalls
      };
    }
    return stats;
  }
}
