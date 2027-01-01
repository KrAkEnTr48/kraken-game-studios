# Game feel, art direction and measurement

## Find the moment the player can feel

Record a repeatable situation. Compare baseline and change with the same camera, input, seed and target. Tie feedback to an observable issue such as the weapon passing through a shoulder before the sound, a foot sliding on contact, or an unreadable ability windup. Prefer a short before/after clip or frame sequence with timestamps. Mark proposed values as hypotheses until checked in motion.

## Attacks and animation

1. Define the player's intent, attack arc and readable counter. For a heavy swing stage a weight shift, a planted pivot, hip and torso rotation, a delayed weapon arc and a recoverable follow-through. Vary timing and posture with direction and weight. Align the first-person hand rig, world model and collision in gameplay space.
2. Separate anticipation, active ticks and recovery. Track the previous and current weapon base and tip. Sweep between samples during the active interval, respecting cover, range and facing. Track hit targets per swing. Deliberately handle a second contact, shield or wall. A miss should carry momentum. Distinguish a glancing hit, block, stagger and lethal impact.
3. Use the confirmed contact for damage, impulse, surface effect, audio and local camera response. Keep a whoosh independent of a hit. Blend hit pose into recovery or a physically plausible ragdoll with existing velocity. Prevent double damage or reward when state changes. Keep camera shake optional. Local hit emphasis must not stop the shared simulation.
4. Check tap, hold, buffered follow-up, cancellation, death, sprint transition, reload interruption, wall, moving target, multiple targets and different render rates. Show where the visual, hit and cue occur on the same timeline. Slow playback can expose a late attack cue even when total damage looks right.

### Timing calculator

Copy assets/moves.csv and replace its sample moves. Keep UTF-8 headers move,windup,active,recovery,damage,feedback_tick in that order. Use integer ticks from input tick zero, positive active duration and damage. feedback_tick represents a contact cue measured from input. Use the simulation rate, independent of render FPS.

    python3 scripts/combat.py moves.csv --hz 60 --hp 120 --armor 15 --window 1150
    python3 scripts/combat.py assets/moves.csv --hz 60 --hp 120 --armor 15 --window 1150 --sequence Sweep Slam --gap 4

An attack hits once on the first tick in [windup, windup + active). The cycle is the sum of the three phases. Effective damage is damage less flat armor per hit, down to zero. The defeat tick is windup plus one full cycle per additional hit. Immunity yields no defeat time. Compare an inclusive deadline against unrounded ticks. Damage by deadline counts all attacks against an immortal dummy. A positive cue offset means a late cue relative to the first possible hit. Real contact varies with movement and geometry. This model omits misses, crits, stagger, range, stamina and network delay. Explain which missing variable could reverse the choice. If no attack meets the deadline, say so and calculate one reasonable adjustment if useful.

Each move row assumes repetition. Use --sequence to test a finite chain once in order, quoting names with spaces. The optional --gap adds ticks after the full recovery of each move before starting the next. Verify the actual game allows each transition. With the example table Sweep followed by Slam deals 125 after armor. A four-tick gap puts the second contact at tick 69, exactly 1150 ms at 60 Hz. One more tick misses the deadline. If a cancel is required, measure its timing in game before substituting shorter phases.

## Encounter and hero design

Give each enemy a recognizable silhouette, sound, tell, action, vulnerable state and response available to the player. Introduce one new threat in isolation before combining it. Preserve escape space. Budget nearby path updates, crowd separation, offscreen simulation, particles and corpses independently. Avoid unfair visible spawning. Record concurrent enemies and failed paths, not just total spawned.

Define a hero by the decision they make for the team. For a requested three skills plus ultimate, define input, activation cue, target, cost, duration, interruption, cooldown, feedback and server rule for each. Test synergy, simultaneous ultimates, revive conflicts and restarts. Keep a baseline weapon useful. Choose rewards that change priorities without making the next wave automatic.

## Art, sound and HUD

- Pick a visual hierarchy for the player, objective, threat, interactable objects and background. Test a small grayscale gameplay view. Use shape, motion and contrast as well as color. Keep decorative effects out of primary aiming space.
- For low-poly work, settle scale, silhouette, bevels, face normals, material grouping, texel density, light direction and palette with one hero object and an in-engine test. Confirm pivot, axes, collision, UVs, skin weights, attachment transforms, root motion and LOD before creating variants. Check hands, wrists and foot planting at extremes. Keep editable sources separate from imported files.
- Make damage, danger direction, ammo and cooldowns readable on the smallest target. Test localization, long names, color-vision differences, safe area, UI scale, remapping, reduced motion, mute and touch targets as relevant.
- Map gameplay events to cues. Prioritize critical warnings over ambience, limit repeated voices and stack sounds by material and distance. Keep essential cues visible when muted. Use original or authorized audio. Do not fetch protected music.

## Performance

Log the same route or seed, game version, machine, resolution, settings, frame cap, render scale, warmup and sample length. Capture baseline and changed build under matched conditions. Use frame durations in milliseconds with one row per frame, default header frametime_ms. A timestamp or instantaneous FPS column needs conversion first.

    python3 scripts/perf.py baseline.csv --fps 60 --column frametime_ms --warmup 30 --compare revised.csv

Use 1000 / target FPS as the budget. Report sample count, throughput FPS (1000 / mean duration), p95 and p99 frame times, over-budget fraction, frames over twice budget and longest consecutive over-budget run. Percentiles use nearest rank. Deltas are revised minus baseline and percentages change in percentage points. Check baseline and revised independently against the target. Short traces have noisy tails. A fast average can hide a stutter.

Profile the longest frames before choosing a fix. Split script, physics, navigation, draw submission, GPU, allocation and asset streaming where evidence permits. Change one bottleneck at a time and rerun. Record memory growth across restarts. Avoid inferring device FPS from a headless test, video frame rate or a spreadsheet model.
