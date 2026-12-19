# HK2077 Flight v2.3 — Hero GLB Replacement Spec (Route B)

All dimensions, triangle counts, and animation hooks below were measured directly from `worker_v2.3.js` output (Three.js right-handed **Y-up**, meters).

---

## 1. Current Baseline (Measured after Index Buffer Deduplication)

| Asset / Node | Current Tris | Current Verts | Bounding Box (X × Y × Z, m) | Material Styles | Notes |
|---|---:|---:|---|---|---|
| `Pearl` / `Pearl2` | 10,004 | 18,627 | `8.87 × 3.21 × 9.47` | `[1,2,3,5,6,7,10]` | Separate child nodes: `.Hatch` (576 tris), `.Stair` (316 tris) |
| `07A` / `09` (Skyrail) | 24,246 | 35,944 | `18.00 × 4.15 × 3.61` (`09`: `3.99 × 3.82`) | `[1,2,3,5,6,7,10]` | Door nodes attached as `R.07*` / `R.09*` |
| `IS` / `NB` (MTR) | 25,162 / 25,910 | 37,096 / 38,408 | `22.00 × 3.80(4.04) × 3.22` | `[1,2,3,5,6,7,10]` | Door nodes attached as `R.IS*` / `R.NB*` |
| `Shuttle04` (Transfer Cab) | 248 | 480 | `3.90 × 3.22 × 2.65` | `[1,2,3,5,7]` | Raw box — highest visual ROI to replace |
| `Star` (Star Ferry) | 5,232 | 9,942 | `8.05 × 13.28 × 36.44` | `[1,2,3,5,6,7]` | Pivots from pier berth transform in `worker_v2.3.js` |
| `Waterbus` | 956 | 1,848 | `16.96 × 8.22 × 6.22` | `[1,2,3,5,6,7]` | Very low-poly hull — upgrade cabin & windows |
| `Hand` (POV arm & watch) | **47,198** | **93,833** | `0.39 × 0.24 × 0.52` | `[2,3,5,6,8]` | **Over-budget:** heavier than Pearl + 07A combined |

**Full Scene Index Buffer Savings (`worker_v2.3.js`):**
- Meshes: `1,064` (`1,059` `Uint16`, `5` `Uint32`, `0` out-of-bounds indices)
- Vertices: `4,842,183 → 2,969,294` (**−38.7%**)
- GPU Buffer Memory: `117.14 MiB → 82.24 MiB` (**−29.8%**, **34.9 MiB saved**)

---

## 2. Priority Order & Target Budgets (GLB + KTX2)

| Priority | Module | Target Tris (LOD0 / LOD1) | Textures (Packed ORM) | File Budget |
|---:|---|---|---|---:|
| **1** | **Pearl Air-Taxi (`Pearl_v2.3.glb`)** | `12k–16k` / `3.5k` | 1× `1024` Exterior + 1× `1024` Cabin Interior (Albedo + Normal + ORM, **baked AO in O channel**) | ≤ 1.8 MB |
| **2** | **Rail Car Kit (`Rail_07_09_v2.3.glb`, `Rail_MTR_v2.3.glb`)** | `14k–18k` / `4k` | 1× `1024` Body/Frame + 1× `1024` Interior Seats/Floor/Doors (Albedo + Normal + ORM) | ≤ 2.0 MB |
| **3** | **Lift / Transfer Cab (`Lift_Module_v2.3.glb`, `Shuttle04_v2.3.glb`)** | `4k–7k` / `1.2k` | Shared `512` Brushed Metal + `512` Stone/Tile + Emissive Ceiling Strip | ≤ 0.8 MB |
| **4** | **POV Hand & Watch (`Hand_v2.3.glb`)** | `8k–10k` (down from **47k**) | 1× `1024` Skin/Fabric + 1× `512` Watch Dial/Metal | ≤ 1.0 MB |
| **5** | **Star Ferry & Waterbus** | `6k–10k` / `2.5k` | 1× `1024` Shared Hull/Wood/Canvas Atlas | ≤ 1.2 MB |

---

## 3. Blender Export & Rigging Contract

1. **Units & Orientation**: Metric (`1.0 = 1m`), apply all Scale/Rotation transforms (`Ctrl+A`), export glTF 2.0 Binary (`.glb`) with **+Y Up** enabled.
2. **Exact Origin & Node Names** (so `actors_v2.3.js` `setTime()` continues driving tracks without code changes):
   - `Pearl` / `Pearl2`: Root origin at cabin ground contact center; child nodes **`Pearl.Hatch`** (gullwing pivot at `(0, 2.717, -1.272)` matching `actors_v2.3.js` hinge math) and **`Pearl.Stair`** (retractable boarding stair).
   - `07A`, `07B`, `07C`, `09`, `IS`, `NB`: Root origin at car center along track axis (`X` = length); keep sliding door leaf names matching `R.<id><doorSuffix>` so `trip.tracks` continues animating them.
   - `Shuttle04`: Root origin at floor center; include beveled recessed ceiling light strip (`emissive`), brushed steel handrails, and framed low-E glass walls.
3. **Materials & Glass Rules**:
   - **Never** mix vehicle/lift glass with skyscraper curtain-wall textures.
   - Use **2 glass materials max**:
     - `Mat_Glass_Clear` (`transparent`, `opacity: 0.24–0.30`, `roughness: 0.05`, `metalness: 0.2`, `depthWrite: false`) for transparent windows/doors.
     - `Mat_Glass_DarkReflect` (`opaque`, `roughness: 0.07`, `metalness: 0.4`, `envMapIntensity: 1.9`) for tinted exterior canopies/spandrels.
   - Bake **static crevice AO** into the **R (Occlusion) channel** of each asset's `ORM` texture (`R=AO, G=Roughness, B=Metalness`), **only after** bevels and lookdev are finalized.
4. **Drop-In Integration Point (`actors_v2.3.js`)**:
   - Load replacement GLBs lazily on demand (`GLTFLoader` + `KTX2Loader` when available).
   - When a GLB finishes loading for key `k`, hide the procedural fallback children inside `docks.get(k)`, keep the original `Group` transform driven by `setTime()`, and rebind matching animated child nodes (`.Hatch`, `.Stair`, `R.<id>*`).
   - Keep procedural fallback meshes until each GLB is verified so offline/single-file `Flight_v2.3.html` never breaks.
