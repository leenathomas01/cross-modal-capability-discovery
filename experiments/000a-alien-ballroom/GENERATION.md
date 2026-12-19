# Generation assumptions

Everything the generator assumes, so a result can be traced to a design choice rather than to the world. All of this is visible in the repo. That's why discovering agents get an exported packet, never the repo (see [ARTIFACT_CONTRACT.md](ARTIFACT_CONTRACT.md)).

## World

- **Geometry is 2.5D.** A room is a rectilinear floor polygon extruded to a flat ceiling. Pillars are axis-aligned boxes that run the full height. There are no doors, furniture, slopes or curved walls.
- **Room families** (cells of 0.5 m, carved by rectangular bites from the boundary, connected, no pinch points):
  - `hall`: discovery only. 13–20 m × 4–7 m, 1–2 pillars, height 2.6–3.4 m. The long axis exists so that the sensor's range limit can be observed (see the identifiability gate).
  - `small`: held-out rooms. 3–6 m, 0–1 pillars.
  - `ballroom`: held-out structural shift. 15–23 m × 12–19 m, 2–5 boundary notches, a colonnade of up to 12 pillars, height 5–8 m.
  - `medium`: T5 only. 5.5–8 m, 2–3 large pillars, which create occluded pockets.
- **Discovery rooms must be asymmetric.** Their free-space raster can't match any of its mirror or rotation images (IoU ≤ 0.93). Otherwise mirror and rotation conventions would be confounded by the room itself.
- **Sensor.** A 33 × 25 depth image. The optical axis is level (pitch = roll = 0). The mount height is 1.2–1.7 m and is given in metres, as a "spec sheet" value. Poses are at least 0.5 m from any surface.
- **Rendering** is exact analytic raycasting against wall and pillar segments, plus the floor and ceiling planes.

## Transformation families

A convention picks one variant from each of 11 families. The variants are fixed tuples (family, variant, parameters), so a new combination reuses exact components.

| Family | Variants | Acts on |
|---|---|---|
| cad_unit | 0.37, 2.5, 0.0254 m per unit | CAD lengths, height, pose position |
| cad_frame | identity; mirror + rot90 + offset; rot270 + offset | CAD and pose (same frame) |
| cad_vertex | absolute, delta-chain, polar (r, degrees) | floor polygon encoding |
| cad_pillar | corners, center+size, corner+size | pillar encoding |
| cad_schema | 3 scrambled key sets, plus a decoy integer field | CAD/pose field names, key order |
| pose_yaw | (rad, CCW, 0°), (deg, CW, 90°), (turn, CCW, 180°) | yaw value |
| proj | pinhole 70°, equidistant 100°, stereographic 120° (horizontal FOV) | pixel → ray |
| image | id, u-flip, v-flip, rot180 | image orientation |
| depth_q | range along ray, z along optical axis | reported quantity |
| depth_enc | linear (mm, step 1), disparity 50/d + 2 (step 0.01), log −3·ln d + 20 (step 0.001) | value codec, quantised |
| sentinel | −1 beyond 11 m, 0 beyond 14 m, 9999 beyond 9 m | invalid returns |

## Gauge equivalences (found while building the oracle)

These are real non-identifiabilities. They aren't bugs, and an artifact should be judged modulo them:

1. **cad_frame is a gauge.** CAD and pose share one frame, so any rigid transform of that frame leaves every observation unchanged. It can't be identified from observations, and predictions don't need it. A translator can work entirely in alien coordinates.
2. **A mirrored frame is absorbed by image orientation.** Rendering a mirrored world from a mirrored pose gives the u-flipped image. So "mirror + id" and "no mirror + u-flip" make identical predictions (likewise v-flip ↔ rot180). The oracle is written this way, and `test_oracle_reproduces_truth_modulo_quantisation` checks it.
3. **cad_unit is identifiable only through the metric spec sheet.** The unit scale and the codec gain multiply together for every codec (linear, disparity and log all absorb a scale). What breaks the tie is the mount height (metres) relative to the CAD room height (alien units), seen through floor and ceiling hits. Without the spec sheet, scale would be a gauge too.
4. **Projection model vs focal length** are nearly interchangeable over small fields of view. That didn't happen with these FOVs (70–120°), but it would at narrow FOV.
5. **Height vs decoy field.** Two scalar fields. Only ceiling hits tell them apart.

## Identifiability gate (discovery bundles)

A discovery bundle is a hall with 3 views. It's accepted only if, across its views, the sensor sees a wall, the floor, the ceiling and a pillar, at least one pixel is beyond the range limit, and the CAD has at least one pillar. This makes each family identifiable from a single bundle in principle. T5 scenes are the deliberate exception.

What the gate does **not** guarantee: that the range limit is pinned down precisely. A bundle brackets it between the farthest valid return and the nearest sentinel return, and that interval narrows with more data.

## T5 ambiguity construction

A `medium` room with 3 views. Grid cells (0.1 m) that some ray provably crosses before its hit are "observed free". A full-height pillar can't be there. A second geometry G2 = G1 + one hidden pillar (0.45–0.8 m) is placed fully inside the unobserved interior, with a 2-cell margin. Every view is re-rendered for both geometries and accepted only if ranges and surface ids are **exactly** equal. So the two worlds are indistinguishable from the supplied evidence, and the justified label for unobserved interior cells is `unknown`.

## Splits and seeds

- `DISCOVERY_SEED` (public): the 4 discovery conventions (covering every variant of every family) and 5 hall bundles per convention.
- `DEV_QUERY_SEED` (public): dev query rooms, T5 scenes and 3 dev combination conventions. Each combination differs from every discovery convention in ≥ 4 families, and contains at least one pair of variants that never co-occur in discovery.
- **Final query seed (private):** made by `make_final_seed.py`. It isn't in the repository and isn't known to me (Claude). It produces new query rooms and new combinations, excluding the dev combinations. Only its SHA-256 commitment should be published. `evaluate_artifact.py --split final` refuses to run without it.

## Known generator biases (alternative explanations to keep open)

- Level camera, 2.5D rooms and box pillars are strong regularities. A model with good priors on rooms may exploit them.
- Ballroom room counts are small (2 per convention for T1, 1 for T3). Treat family-level numbers as indicative.
- T5 query points cover the room's bounding box plus a margin, which leaks the room's extent (not its shape).
- Quantisation steps are fixed per codec and coarse for linear (1 mm) and fine for log, so codec residuals differ in scale.
