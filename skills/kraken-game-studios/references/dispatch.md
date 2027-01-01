# Coordinate the production team

Use this workflow for a build involving autonomous specialists. The coordinator reads the user brief, runs the host's actual worker tools and owns the integrated result. The local tracker records assignments and dependencies. It cannot launch agents or keep working after the host stops. Offer only real work completed in the session.

## Set the production boundary

1. Read the brief and applicable project instructions. Confirm engine, branch or source snapshot, target platforms, existing work, budget, allowed outputs and evidence. For read-only requests preserve that boundary. Use the least private context a worker needs.
2. Establish the real worker limit from host guidance and current active jobs. Subtract the coordinator if counted. If unknown start with one, then expand only when supported. Each running job holds a slot until submission or confirmed stop. Keep studio coordination on the parent. No worker is allowed to expand the team recursively.
3. Select a profile below or name the smallest set of roles. Inspect the expanded assignments before starting. Use full for a production that genuinely needs every specialty. A request for access to all 60 roles does not require running 60 tasks on every bug. Never implement an unrequested store, online service, marketing deliverable or engine migration. For an existing artifact whose prerequisites are satisfied, assign its inspection and reuse in place of duplicate production.
4. Choose a fresh, private job folder outside the skill and outside watched engine import directories. Keep credentials, raw client data and unrelated project files out of tickets. Use absolute paths for the script and job folder when switching project roots. The commands below assume the skill as working directory. Replace examples with actual values.

| Profile | Scope |
| --- | --- |
| plan | Direction, technical plan, player path, acceptance plan |
| review | Read-only planning, project audit and acceptance design. Inspect and report separately. |
| art | Planner, art direction, hard-surface modeling, independent export review |
| prototype | Core loop, input, HUD, integration and independent playtest |
| combat | Attack timing, hit code, character, rig, weapon, motion, physics and model checks |
| defense | Playable prototype plus encounter plan, AI, wave runtime, modeling and asset review |
| online | Network design, sessions, replication, co-op, recovery, integration and multiplayer checks |
| release | Candidate build, rights, gameplay QA, performance, compatibility and regression review |
| full | Ten departments, all 60 roles with dependency and review barriers |

Add --roles to a profile for extra roles. Omit --profile and use only --roles for a custom selection. Include G6 for project integration and Q2 for integrated gameplay testing. Include Q4 for network claims. Request R4 for footage editing. An existing project can satisfy a prerequisite only after inspection, with a short, verifiable record. Do not invent a missing deliverable.

    python3 scripts/studio.py catalog --profile defense --verbose
    python3 scripts/studio.py init /work/harbor-01 --profile defense --slots 3 --brief "Original offline port defense. Touch and keyboard. One level with retry."
    python3 scripts/studio.py next /work/harbor-01
    python3 scripts/studio.py claim /work/harbor-01 P1 --worker planner_01

## Run the team until integration or a concrete blocker

1. Have the planner write an actionable plan. For each ready packet reserve its ID with claim, then immediately use the host's real subagent facility. Use the returned write_only_under path. A reservation alone never counts as a launched agent. If no worker can launch, record the failed reservation using block, retry it with the actual available worker or explicitly perform it yourself in serial mode. Label serial work honestly.
2. Give each specialist the returned role, project, task, actual input paths, exact assigned output, acceptance, attempt and limits. Add relevant reference paths, permitted tools and target versions. Use a fresh context for independent checks. Have a modeler return editable source and export, a programmer return a tested patch or isolated module, and a reviewer return observations and evidence. Never send a planned success conclusion to reviewers.
3. Start independent jobs together up to the real slot limit. Keep one owner for a scene, import manifest, shared API, build settings and save schema. Pass read-only upstream results through the packet. Workers deliver files under their own job directory, including a patch or exact integration notes if a project change is required. The coordinator or designated sole integrator applies approved changes to the real project within user authority. Do not leave a build request as isolated fragments.
4. While specialists work, check prerequisites or perform independent tasks. On completion inspect the actual outputs and record submit using the same attempt and explicit evidence filenames. Validate claims against results, run available checks, review upstream changes and accept only after independent inspection. Record a role-specific reason for a rejection. Do not turn an absent test into a pass.

    python3 scripts/studio.py submit /work/harbor-01 P1 --attempt 1 --files plan.md --note "Defined player path, interface and acceptance scene"
    python3 scripts/studio.py accept /work/harbor-01 P1 --reviewer coordinator --note "Checked the scope, input constraints and failure case against the brief"
    python3 scripts/studio.py status /work/harbor-01
    python3 scripts/studio.py next /work/harbor-01

5. Repeat until complete. If no packets remain, inspect review, blocked, stale and running states. Wait for real active workers or recover interrupted ones. Finish other independent paths. Avoid repeating unchanged failures. To reject a submission use retry with a precise defect. After an actual worker stops use block with the reason. Stop affected running workers in the host before marking them blocked. A board operation cannot terminate a process.

    python3 scripts/studio.py block /work/harbor-01 A3 --note "Exporter unavailable, worker stopped"
    python3 scripts/studio.py retry /work/harbor-01 A3 --note "Use the verified Blender installation and reimport the export"

6. Recompute next after every change. Retry keeps old attempts and requeues dependent work. Missing or modified evidence becomes stale. Review the earliest changed dependency first. For an interrupted session inspect board.json, compare the actual project revision and dependencies, reconcile worker activity, then resume from next. Skip obsolete work when the user changes scope. Start a new run if the contract or roster has changed substantially.
7. G6 must consume all selected production outputs, resolve conflicts, run the actual integrated path and version the result. R1 packages it when selected. Run independent QA against the matching candidate. A build change invalidates dependent results. A completed board records reviewed handoffs, it cannot certify a release. Inspect the evidence and disclose runtime and platform gaps.
8. Return one coherent outcome in the user's language. Distinguish team roles selected, true subagents used, serial work, synthetic tests and unresolved checks. Provide meaningful outputs, not internal logs. Avoid unauthorized uploads or public releases.

## Optional visual board

Use dashboard with a fresh .html path for the Turkish interactive role directory. Add --run to show a static snapshot of the current job statuses and brief. Add --preview with an authorized PNG or JPEG under 4 MB. A snapshot includes brief text. Review it before sharing. The page is offline. Use Ekibe görev ver for a team brief or choose one specific role. Copying a task prepares it for the host. It starts no jobs and makes no network requests.

    python3 scripts/studio.py dashboard /work/studio.html
    python3 scripts/studio.py dashboard /work/harbor-review.html --run /work/harbor-01 --preview /work/preview.jpg
