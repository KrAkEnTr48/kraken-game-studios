# Build evidence, capture and handoff

## Decide what can be demonstrated

Tie each result to a build identifier, platform, environment and input. Inspect original logs, footage and current files when available. Separate reported historical results from fresh reproduction. Resolve conflicting claims by checking the relevant build and test. Mark missing evidence untested. A broken test harness leaves the feature unverified unless a separate failure is observed.

| Check | Evidence to seek |
| --- | --- |
| Start | Clean launch of the intended build into the correct level, usable controls, no blocking errors |
| Core loop | A player action, clear response, consequence and progression or completion |
| Failure and recovery | Death, loss, undo or interruption followed by retry without stale input, duplicate spawns or rewards |
| Presentation | Gameplay at actual resolutions, localized HUD, readable prompts, audio settings and muted play |
| Stability | Several restarts, an extended session, loading, save recovery and relevant input changes |
| Performance | Target machine, settings, repeatable worst case, frame durations and peak memory |
| Network | Intended number of real client instances, server state, latency, disconnect, reward resolution and rejoin |
| Distribution | Clean install, correct version and dependencies, no secrets or test data, attribution and redistribution checks |

Choose requirements by scope. A small local prototype and a public multiplayer release have different acceptance criteria. If a claim is essential to the intended audience, make the corresponding test required before reviewing results.

## Check the manifest

Copy assets/gates.csv next to the review evidence. Replace BUILD_ID on every row with the same actual build ID. Keep the header. Use unique test names, yes or no for required and pass, partial, fail or untested for status. Add representative checks for the brief. For each pass put a relative path to one nonempty regular file within the checklist directory. Use a test log with an index if several artifacts belong to one check. No links, absolute paths or parent traversal.

    python3 scripts/release.py /path/to/review/gates.csv --build RC1

Exit 0 means the required entries are marked pass and files are present. Exit 1 identifies required blockers. Exit 2 means invalid input. Check optional issues and read the evidence before deciding. The tool does not inspect evidence contents, infer missing checklist rows, establish authenticity, grant approval or publish anything.

Report the exact scope that can be shared internally or released. For a blocker give reproduction steps, expected versus observed result, the evidence location and what would close it. Do not promote a solo demonstration to a multiplayer claim. Preserve the last known good build when changes have risk.

## Gameplay trailer

- Confirm the destination, duration, language, aspect ratio, release state and call to action. Verify any public date or store link. Inventory available recordings, check their contents and separate real play, in-engine staging, concept art and mock-ups. Label staged or conceptual material where it may be mistaken for live play.
- Find the best readable moment in actual footage. Keep cause and effect together. For a short teaser open on the distinctive decision, show one quiet setup, increase pressure, deliver the payoff, then hold a clear title and truthful next step. Avoid promising untested player counts, visuals or modes.
- For an edit list record source file, in/out time, what the shot proves, text, sound and transition. Use authorized audio, original work or silence. Check intelligibility on a phone, subtitle safety and clipping. Reframe vertical shots around the action. Inspect the actual exported file for duration, black frames, cropping, sync and legibility.
- If only source assets are available, use them for an explicitly labeled concept when appropriate. For a gameplay-only brief, give the missing shot list and exact capture setup. Never claim rendered footage exists based on a storyboard.

## Brief for another developer or agent

Write in the requested language with real paths or clearly marked unknowns. Cover the following items.

1. Game identity, tested baseline and what the player should experience by the end.
2. Scope, constraints, ownership of shared files, interfaces, excluded work and protected existing behavior.
3. A reproducible issue or representative scene with inputs, timing, outcome and failure cases.
4. Implementation sequence from a working thin slice through integration, feedback and balance. Specify what can run in parallel and what must merge first.
5. Acceptance checks including the exact command where verified, target platform, evidence, fallback and regression coverage.
6. Delivery expectations for playable output, changed files, reproducible logs, actual gaps and recovery. Never ask an agent to report a pass unless it ran the relevant check.

For a prompt-only request, return a self-contained brief the recipient can use without access to this skill or conversation.
