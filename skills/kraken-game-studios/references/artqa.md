# Independent art and animation checks

Use the modeler's GLB, the intended import settings, a gameplay camera and the approved asset brief. Agree on dimensions, axes, origin, sockets, collision, clip names, loop rules, LOD and target device budgets before judging. Check the actual export handed to the integrator. Keep the source untouched.

## Inspect the file

Run from the installed skill directory. The first command discovers names. Adapt the example budgets and case-sensitive clip name to the agreed brief. Repeat --require-clip for multiple clips.

    python3 scripts/inspect_glb.py /path/to/boat.glb
    python3 scripts/inspect_glb.py /path/to/boat.glb --max-triangles 12000 --max-vertices 20000 --max-materials 8 --require-clip RadarSweep

Read the JSON. Exit 0 clears the selected metadata checks. Exit 1 indicates a budget overrun, missing or ambiguous required clip name, or external buffer or image reference. Exit 2 indicates unreadable, unsupported or malformed input. Resolve external references with their owner before importing. Never automatically follow asset URIs. The reader requires a local regular GLB 2.0 file and caps JSON at 8 MiB. It skips binary payloads.

- Sum POSITION counts per primitive across mesh definitions. Shared accessors can be counted twice. Instances, active scene visibility, LOD selection and GPU cost require engine measurement. Triangle estimates include strip and fan degenerates. Material count includes unused definitions.
- Treat local_min_max as raw local accessor bounds. Transforms, quantization, animation and skinning may change the rendered extent. Check dimensions again after import.
- Read a channel's node index against the zero-based nodes list. Each channel reports the target property. Clip duration is latest minus earliest declared input time across channels in seconds. Missing ranges yield null. Inspect keys and interpolation visually.
- Review warnings. This check cannot validate all glTF semantics, extension payloads, texture quality, rig weights, motion, licenses or engine compatibility. A clip may exist without visible motion.

## Verify in context

1. Import a copy with the target engine settings. Compare world scale to a known prop, confirm pivot and forward axis, inspect seams, normals, UVs and material slots. Check silhouette against both dark and bright backgrounds at gameplay size.
2. Exercise each clip in isolation, across transitions and through three loops. Watch the first and final frames, motion arcs, foot or hand contact, attachment drift, clipping and unintended root motion. Scrub the contact frame against the gameplay event. For rigid parts check the hinge or axle stays attached.
3. Place two instances at different rotations. Animate one and confirm the other remains independent. Verify colliders, visibility, shadows and LOD changes at play distance. Test a realistic simultaneous count on the target device.
4. Return asset revision, importer version, command and actual result, camera or timecode, observed discrepancy, owner and smallest retest. Separate metadata, reimport, in-engine motion and device results. Mark every unavailable check untested and route fixes to the owning modeler, rigger, animator or integrator.
