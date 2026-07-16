# G-Tower source model

- Model: `g타워`
- Creator: `찹쵸`
- Source: https://3dwarehouse.sketchup.com/model/f92d9875-e29a-4db6-bf81-ea4a825dc99a/g%ED%83%80%EC%9B%8C
- 3D Warehouse model ID: `f92d9875-e29a-4db6-bf81-ea4a825dc99a`
- Retrieved: 2026-07-13
- Local asset: `g-tower.glb`
- SHA-256: `1D38779556C611E9788E23A75A05295D99E08E5B1E1CDF82C558B895934DBC9D`

## Integration changes

- Removed the source geolocation ground plane so it does not cover the live map.
- Preserved the model's source georeferenced X/Z offset around the tower-core anchor.
- Scaled the source model to the architect-published height of 145.8 m.
- Preserved the source geometry, orientation, materials, and embedded textures.
- Disabled cast shadows to match the color-restoration map's soft lighting.
- Anchored the landmark at the source geolocation `126.63420617580414, 37.39608829506252`.
- Suppressed generic OSM building extrusions inside the source model's buffered site footprint.
- Removes generic 2D/3D building fills only when the dedicated G-Tower mission is completed.
- Masks the four exact simplified map footprints rather than covering the surrounding site.
- Keeps the high-detail model hidden until the landmark restoration event, then reveals it with a short rise-and-light animation.
- Rendered the landmark above road and POI labels to prevent facade overlap.

This is a community-authored reference model, not an official BIM or construction model.
Use and redistribution remain subject to the 3D Warehouse Terms of Use.
