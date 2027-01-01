# Planning and encounter design

## Give the team one playable target

Use the smallest plan that unblocks production. Match the language, intent and constraints of the actual request. On a plan-only job, deliver the plan and stop. On a production job, send the contract to the coordinator as soon as dependent specialists can begin. Revise it when observed play changes the assumptions.

1. **Establish the brief.** Name the target build, engine, platform, player count, player fantasy, inputs, essential constraints, budget and deadline. Separate observed facts from assumptions. State one unresolved risk that could change scope and one cheap experiment to check it.
2. **Write the play path.** Describe what a player sees, chooses, does, learns and repeats, then how they recover. For a puzzle, plan discovery, a plausible wrong inference, a clue and undo. For a builder, test placement, constrained resources and save/reload. For a co-op encounter, name the reason to coordinate, who resolves an action and how the remaining group recovers when someone leaves.
3. **Order the work.** Put required promises and their dependencies first. Among independent optional tasks, favor those that remove the most uncertainty per unit of effort. Distinguish must deliver, useful next and deferred. Protect time for integration, a cold launch and one fix/retest pass. If capacity runs short, reduce optional breadth before cutting the player feedback or test that demonstrates the promise.
4. **Budget explicitly.** Record available worker slots, engine access, reusable assets and paid-service limits. Estimate ranges only when grounded. Count serial dependencies along the longest path and include time blocked on tools. Parallelism cannot shorten that path. Keep spend, memory, frame time, asset density, network load and encounter points in separate units. Mark unmeasured goals as targets.
5. **Prove the result.** Agree on one representative success, one failure or edge case and one retry with expected observations. For multiplayer include a real client test and simultaneous actions on the same target. For presentation include a small-screen or target-camera check. Use a reproducible scene, inputs, build, seed and evidence location. Revise scope if an early test disproves the design.

## Handoff from planner to production

Use one short work order for each independently writable output. Let a single integrator own shared scenes, manifests, builds and merges. Escalate incompatible contract edits to that owner before downstream work diverges. Do not include credentials, unrelated files or organization-wide data.

| Item | Agree before work starts |
| --- | --- |
| Objective | One observable change, player path, priority and explicit boundaries |
| Dependencies | Exact input versions or paths, preconditions, owned output, next consumer and fallback |
| Art | Silhouette at the gameplay camera, palette, units, axes, origin, sockets, clip names, duration, collider, material and geometry targets |
| Engineering | Entity IDs, event payload and units, authoritative owner, lifecycle, reset and duplicate handling |
| Evidence | Acceptance scene, command or input sequence, expected result, log or capture, unresolved limitations |

Return the brief, decisions and assignments to the coordinator. Route artists and programmers concurrently against agreed interfaces. For example, a modeler can build a patrol boat with a named bow socket while the controller developer binds input and shot origin to a temporary socket with the same transform. Replace the temporary mesh and retest contact in the shared scene before success is claimed.

## Build a replayable encounter schedule

Run from the installed skill directory with Python 3.9+. Choose a fresh output path outside the skill or consume stdout as JSON. Enemy parameters are fictional design values. Tune with actual play observations.

    python3 scripts/waves.py --seed 22 --players 1 --waves 4 --budget 6 --growth 3 --group 3 --lanes 3 --interval-ms 2400 --rest-ms 4000 --enemy drone:1:4:1 --enemy armored:2:1:2

- Provide an integer seed. Keep the emitted schedule for exact cross-engine playback. Each repeated --enemy is id:cost:weight:first_wave and replaces the built-in roster as a set. Use distinct IDs beginning with an ASCII letter. Allow letters, digits, underscores and hyphens. Use positive integer cost, relative weight and unlock wave. Validate all IDs against the game's spawn catalog before a run.
- Start with the solo budget, add growth per completed wave, then scale by 1 + (players − 1) × extra-player-pct / 100. The default increase per teammate is 65%. Round nonnegative halves upward. Snapshot team size before generation and retain the plan during a wave. Changing a party size mid-run must never respawn completed events.
- Maximize affordable spend with unlocked types. Leave impossible remainders in unspent. After wave one, favor one newly unlocked type in the opening group if a maximum-spend allocation permits. Draw other picks by weight among feasible continuations. For staged teaching, allow just one type initially. Weight is a relative chance, never a quota.
- Group size limits simultaneous entries per nominal interval. Each group uses distinct zero-based lanes. Set --group no larger than --lanes. Enforce a separate runtime limit on live entities. Defer excess events in order and avoid dumping a backlog into one frame. Check spawn visibility, navigable paths and separation in the actual scene.
- Read waves[].events with unique event id per schedule, enemy, cost, lane, one-based group, offset_ms from wave start and nominal at_ms from run start. Use integer simulation time and a pause-aware monotonic clock. Include a run ID when deduplicating retries. Resolve spawns, deaths, despawns and transitions once on the authority.
- Treat start_ms as earliest nominal launch. Start the next wave after both the current spawn window and final resolution, plus rest_ms. Delays shift all later events. Use offset_ms from actual launch. Do not enforce absolute at_ms after a delay. Clear the wave only when no unresolved, live or deferred enemies remain.
- Interpret duration_ms as group count times interval_ms. Intensity equals spent points per second of that spawn window, excluding rests. It measures scheduled pressure. Observe clear time, concurrent peaks, damage and player decisions to assess game difficulty or performance.
- Validate totals, uniqueness, unlock timing, lane conflicts, unspent points, replay and an intentionally delayed final enemy. Test the minimum and maximum supported player counts. The helper bounds roster size to 32 and total schedule points to 50,000. Generate bounded segments for endless play.
