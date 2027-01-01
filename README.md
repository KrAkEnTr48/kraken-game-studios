# Kraken Game Studios

[Explore the studio](https://kraken-game-studios.cottonbarn513.chatgpt.site/?lang=en) · [Download the skill](https://kraken-game-studios.cottonbarn513.chatgpt.site/kraken-game-studios.zip) · [Play the demo](https://kraken-game-studios.cottonbarn513.chatgpt.site/demo.html?lang=en) · [Türkçe](README.tr.md)

**An open-source game development skill for ChatGPT and Codex.** Give it a playable goal. It can divide the work, build original assets, implement a game loop and check what works. Version 2.0.0 includes 60 specialist roles across 10 departments and 8 Python tools.

[![An original harbor patrol boat and scout drone rendered in Blender](docs/media/harbor.jpg)](https://kraken-game-studios.cottonbarn513.chatgpt.site/?lang=en#workshop)

## Try a first mission

> $kraken-game-studios Build a small harbor defense game for phones and keyboards. The gate needs power. Make the player choose between defending it and leaving to collect batteries. Give me a working prototype and test win, loss and restart.

For a modeling task, try the [interactive 3D viewer](https://kraken-game-studios.cottonbarn513.chatgpt.site/?lang=en#workshop). A planner, art director, prop artist and reviewer worked on the Tidal chest. Inspect the hinge and download the [1,472-triangle GLB](docs/Tidal.glb).

## Install

**ChatGPT.** If your account supports skill imports, download [kraken-game-studios.zip](https://kraken-game-studios.cottonbarn513.chatgpt.site/kraken-game-studios.zip) and leave it zipped. Open **Plugins → Skills → Add → Upload from your computer**. Review the import, select Kraken Game Studios in a new chat and try the mission above. Choose the skill ZIP, which contains a single folder with `SKILL.md`.

**Codex.** Extract the skill ZIP into `~/.agents/skills/` or a project's `.agents/skills/`. Check that `kraken-game-studios/SKILL.md` sits directly below that directory. Start a session and select `$kraken-game-studios`.

**With the [Vercel Skills CLI](https://github.com/vercel-labs/skills).** Run this in your Codex project and review the proposed installation.

```sh
npx skills add KrAkEnTr48/kraken-game-studios --skill kraken-game-studios -a codex
```

**From the full source.** In the extracted project root, use Python 3.9+ to preview and then install for the current user. On Windows use `py` in place of `python3`.

```sh
python3 install.py --check
python3 install.py
```

The installer copies local files, skips caches and refuses to overwrite an existing installation. To choose another destination, pass `--skills-dir PATH` to both commands. To use only the command-line tools, skip installation.

## Inside the studio

| Task | Where to start | What you can check |
| --- | --- | --- |
| Split a job | [Dispatch guide](skills/kraken-game-studios/references/dispatch.md) | Ownership, dependencies and acceptance criteria |
| Improve combat | [Game feel](skills/kraken-game-studios/references/feel.md) | Timing, damage and frame-time distribution |
| Build an asset | [Modeling](skills/kraken-game-studios/references/models.md) | Exported geometry, pivots and animation clips |
| Prepare a release | [Release checks](skills/kraken-game-studios/references/release.md) | Test evidence, unverified items and blockers |

The host controls how many agents can run concurrently. On a single-agent host, the assistant can cover the selected roles in sequence. The task tracker records work. The host launches agents. Blender with glTF support is required for model generation. Engine tests require the appropriate editor and project access.

## Run locally

From the full source root, list the art team, generate a repeatable wave plan and check the included model.

```sh
python3 skills/kraken-game-studios/scripts/studio.py catalog --profile art
python3 skills/kraken-game-studios/scripts/waves.py --seed 22 --players 5 --waves 4
python3 skills/kraken-game-studios/scripts/inspect_glb.py docs/Tidal.glb --max-triangles 1500
```

The [full skill guide](skills/kraken-game-studios/SKILL.md) explains each tool. Open `docs/demo.html` for offline play. To run the whole site, use `python3 -m http.server 8000 --bind 127.0.0.1 --directory docs` and open [localhost](http://127.0.0.1:8000/).

## Contribute

Keep examples original. Include a reproducible test with changes to behavior. After editing skill files, run `python3 build.py` to regenerate the archive, [checksum](docs/SHA256SUMS.txt), role data and demo. Run `python3 -m unittest discover -s tests -v` before submitting changes. Describe which engines or devices you actually tested.

## License

[MIT](LICENSE) © 2027 Kraken Studios. Use, modify and redistribute the toolkit with the license notice. The toolkit is free. Third-party products and hosted AI services have their own terms and costs. This is an independent project by Kraken Studios, unaffiliated with OpenAI.
