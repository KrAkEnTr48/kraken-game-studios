# Build a playable slice

## Choose the smallest meaningful scene

Write one sentence defining the player action, the pressure, the tradeoff, the feedback and the end condition. For instance, defend a gate with an automatically firing boat. Move closer for a reliable hit or stay back to keep three lanes inside the next shockwave. Show a recharge ring and gate damage. A breach ends the run and retry takes one action.

Identify one reason to play again. For a puzzle this could be a shorter solution, for an endless wave game a harder decision after the first shop. For creative or open-ended games use a meaningful success checkpoint and undo or return. Spend the first pass on the requested promise. See what the player actually experiences before multiplying maps, items or cinematics.

For new code separate the rules from input and rendering enough to run deterministic checks. Isolate changeable tuning values. Use a simulation clock or engine physics updates for gameplay and interpolation for visuals. Clamp recovery after tab suspension. Add a reproducible seed for randomized tests if useful. Limit active entities and clear references, listeners, timers and temporary objects on retry.

## Match the project

Read relevant instructions and manifests. Keep other changes intact. Prefer existing project test commands and local, trusted toolchains. Work in a separate writable output for new deliverables. Inspect licenses before including fonts, samples, models or dependencies. Do not commit credentials or machine-specific output.

| Target | Inspect first | Integrate and exercise |
| --- | --- | --- |
| Unity | ProjectSettings/ProjectVersion.txt, Packages/manifest.json, startup scene, render pipeline, input package, assembly boundaries | Preserve GUIDs and .meta files. Follow the current prefab, scene and data conventions. Wire serialized references and input maps. Check compilation, missing bindings, Edit Mode rules and Play Mode recovery. Exercise the actual player build when available. |
| Godot | project.godot, run/main_scene, input actions, renderer, engine version and autoloads | Connect scenes, resources and signals. Update physics on physics ticks. Check scene reload and dangling nodes. Use the matching version for headless checks and an actual visible run for rendering. |
| Unreal | .uproject, module rules, Config, maps and existing pawn/controller/game mode | Respect Blueprint and C++ ownership. Bind the active input context. Check editor logs, PIE, collision and packaged paths. Use native tools to edit binary assets. |
| Roblox | Place or Rojo tree, services, remotes, shared modules, persistence adapter | Place input and display on the client. Decide hits, ownership and rewards on the server. Test server plus multiple clients in Studio, touch controls, disconnect and rejoin. Keep live data isolated. |
| Browser | HTML entry, build scripts, lockfile, asset paths, scaling, local versus server dependencies | For offline single files inline essential code and art. Check cold load, no unexpected requests, console errors, pointer capture, key release, focus loss, resize, pause and restart. Try portrait, landscape and keyboard. |
| Other | Project marker, engine version and nearby working scene | Reuse the established flow. Verify the first scene actually loads edited code and assets. |

Confirm version-sensitive APIs against the project's installed version and current official documentation when needed. If only an exported game is available, separate observations from proposed source changes. Avoid fabricating editor paths, imported prefabs or test runs.

## Multiplayer and progression

- Define who owns spawn, damage, deaths, rewards, cooldowns and transition to the next round. Use stable IDs. Confirm that two clients hitting the same enemy yield one death, one reward and one wave update.
- For wave games track scheduled, alive, removed and pending attackers separately. Finish only when resolution conditions hold. Have a bounded recovery for unreachable or despawned enemies. Test the last enemy trapped, a split group and a player leaving mid-wave.
- Specify who can join mid-round and what state to restore. Try latency, loss, duplicate events, reconnect during reward and host exit where relevant. A local bot test cannot establish real capacity.
- Store a single entitlement per cosmetic item. Show preview, price and balance before a purchase. Keep transactions idempotent. For a cosmetic-only store verify identical combat values and silhouette readability. Check double taps, insufficient funds, interrupted saves and reload. Use a test wallet.
- For saves, preserve the original, test version migration on a copy and verify recovery from interruption. Log seed, build and platform for any reproducible failure.

## Scope and handoff

If work spans disciplines, agree on units, sockets, state names, event payloads and ownership of shared scenes or manifests. Give separate responsibilities to available agents only when helpful. Integrate assets and changes in one playable path and rerun it. If a dependency is missing, return the implemented work, the concrete blocker, and the minimum input to verify the remainder.
