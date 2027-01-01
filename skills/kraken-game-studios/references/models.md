# Modeling worker

Establish a single asset contract before sculpting or writing a generator. Record the gameplay use, screen size, reference rights, target dimensions, units, front axis, pivot, named attachment points, rig or rigid parts, clip names, material limits, collision, LOD needs and destination. Reserve independent source and export paths. Give shared scenes and importer settings to one integrator.

## Generate a working example

Use scripts/model.py for a patrol boat, supply case or maintenance drone when one fits the brief. Run from the skill directory in a fresh background Blender process. Use a new output path outside the skill for each variant. Blender 4.3.2 with the glTF extension was tested.

    blender -b --factory-startup --python-exit-code 1 --python scripts/model.py -- boat /path/to/output/patrol.glb --blend
    blender -b --factory-startup --python-exit-code 1 --python scripts/model.py -- crate /path/to/output/case.glb --accent E09826
    blender -b --factory-startup --python-exit-code 1 --python scripts/model.py -- drone /path/to/output/drone.glb --scale 0.5

Use six hexadecimal digits without a hash for --accent. Set --scale from 0.01 to 100 for uniform size. Add --blend for an editable sidecar with the same stem. The generator refuses existing destinations. It builds an empty scene, batches geometry per moving part and exports one GLB. It checks manifold edges, face area and clip metadata, then reimports the result and checks geometry counts, bounds, animated pivots and actual rotation before copying the requested files. Read the final STUDIO_MODEL JSON line and check exit status.

| Preset | Origin | One-second clip at 30 fps | Playback |
| --- | --- | --- | --- |
| boat | Waterline | RadarSweep | Loop |
| crate | Base center | OpenLid | Play once and hold, reverse to close |
| drone | Body center | Hover | Loop counter-rotating rotors |

Use metres. Blender Z points up and the boat and drone face +Y. Standard GLB conversion yields Y up and -Z forward. Reported dimensions follow Blender X, Y and Z at the first frame. The presets use flat metallic-roughness materials and rigid object transforms. Add any required UVs, skeletal rigs, colliders, sockets and LOD meshes separately.

## Integrate and inspect

1. For custom assets, build the silhouette to scale from the concept or authorized source. Adapt generator code in an independent project file when useful. Preserve the user's original source.
2. Check moving clearances, normals, material boundaries, seams and transparency from gameplay angles. Set physical pivot points before keying. For characters test extreme poses, foot contacts, hand grips and deformation. Match clip boundaries and verify transitions.
3. Render a still or turntable and review it at intended screen size. Validate the exported file in the actual engine when available. Record import settings, triangle and material counts, clip timing and unsupported features. A Blender round trip only verifies Blender compatibility.
4. Report editable source, runtime asset, preview if requested, collision and shader assumptions, unverified items and a concrete integration test. Avoid turning an unrelated preset into a substitute for the requested character or prop.
