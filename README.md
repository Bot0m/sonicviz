# SonicViz

[Français](README.fr.md) · [Contributing](CONTRIBUTING.md) · [Licenses & credits](THIRD_PARTY_NOTICES.md)

**An audio visualizer for your terminal, with an optional graphical mode.** Powered by [CAVA](https://github.com/karlstav/cava) for local system-audio analysis.

```sh
sonicviz             # Classic spectrum in the terminal
sonicviz --graphics  # OpenGL visuals in a separate window
```

**Current version: 0.4.0 — macOS Apple Silicon release.** Linux and Windows ports are welcome through community pull requests. They are not yet supported releases. The public source snapshot excludes Eye of Phi; graphical slot 2 is reserved until verified redistribution permission is available.

## Platform support

| Platform | Status |
| --- | --- |
| macOS 14.2+, development Apple Silicon Mac | Current validated preview |
| Linux | Community port wanted; runtime not validated |
| Windows | Community port wanted; runtime not validated |

See the [porting guide](docs/PORTING.md) for architecture, suggested contribution scopes and validation expectations. Intel macOS and other hardware need their own evidence.

## Install with Homebrew

```sh
brew install Bot0m/tap/sonicviz
sonicviz
sonicviz --graphics
```

Initial support: macOS 14.2+ on Apple Silicon. Intel, Linux and Windows ports are welcome.

## Install from source

Requirements: Python 3.10+, CAVA 1.0.0 with CoreAudio tap, macOS 14.2+ for system-output capture. The graphical mode additionally needs OpenGL 3.3 support.

```sh
brew install cava python@3.11
git clone https://github.com/Bot0m/sonicviz.git
cd sonicviz
SONICVIZ_PYTHON="$(brew --prefix python@3.11)/bin/python3.11" ./script/install.sh
~/.local/bin/sonicviz
```

The installer uses an isolated environment under `~/.local/share/sonicviz/venv`, preserves preferences and installs the command in `~/.local/bin`. If your shell cannot find it, add `export PATH="$HOME/.local/bin:$PATH"` to `~/.zshrc`, then open a new terminal.

On first use, allow your terminal application to record system audio in macOS Privacy & Security settings; restart the terminal if requested. No microphone is used. Audio processing is local: no recordings are written or uploaded. Standard Homebrew CAVA is sufficient; SonicViz supplies its own renderer.

Homebrew uses the public [Bot0m/homebrew-tap](https://github.com/Bot0m/homebrew-tap). This is a third-party tap, not an entry in Homebrew Core. Native Python dependencies are pinned macOS arm64 wheels with verified hashes.

## Terminal controls

| Key | Action |
| --- | --- |
| `0` | Bottom → top; white by default |
| `1` | Top → bottom |
| `2` | Middle → top; lower half empty |
| `3` | Middle → top and bottom, symmetric |
| `←` / `→` | Narrower / wider continuous bars |
| `↑` / `↓` | Sensitivity |
| `f` / `b` | Palette / background |
| `r` / `h` | Reset / show or hide all information |
| `q` / Escape | Quit |

The four orientations share their settings. Keys 4–9 and comma do nothing in terminal mode. Unicode and ANSI 256-color support are required; the default mode creates no graphical window or Python Dock icon. The terminal is restored on exit.

## Graphical controls

| Key | Visual or action |
| --- | --- |
| `0` | Classic block spectrum |
| `1` | Northern Lights |
| `2` | Reserved — Eye of Phi excluded pending license permission |
| `3` | Spectrum bars; `,` cycles the four orientations |
| `4` | Winamp-style spectrum |
| `5` | Orion; `,` cycles Circle, Rotate, Saturn Subring and Saturn Core |
| `6`–`9` | Reserved for future creations |
| `←` / `→` | Thinner / thicker elements; no camera zoom |
| `↑` / `↓` | Sensitivity |
| `f` / `b` | Palette / background |
| `r` / `h` | Reset current effect / show or hide all information |
| `q` / Escape | Quit |

Click the graphics window to use shortcuts. macOS graphics runs as an accessory application without a Python Dock icon; close any older running version after updating. Both modes start on 0, with no permanent information overlays.

Preferences save automatically, separately for terminal (`~/.config/sonicviz/terminal-preferences.json`) and graphics (`~/.config/sonicviz/preferences.json`). `$XDG_CONFIG_HOME` is respected; the Windows config root is `%APPDATA%`. Graphical preferences follow shader names and survive the 4/5 renumbering.

## Updates and diagnostics

From the existing clone on the implementation branch:

```sh
git pull --ff-only
SONICVIZ_PYTHON="$(brew --prefix python@3.11)/bin/python3.11" ./script/install.sh
```

Quit and relaunch SonicViz. For explicit synthetic demos, use `--demo` in either mode. `sonicviz --audio-check` prints real CAVA capture diagnostics for five seconds. `--cava /path/to/cava` or `SONICVIZ_CAVA` selects the external analyzer. Failed capture is never silently replaced by synthetic animation.

## Community contributions

**Linux and Windows adaptations are welcome as pull requests**, including partial work on capture, console handling, graphics or packaging. Read [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/PORTING.md](docs/PORTING.md); use the platform issue and PR templates. Report the exact environment and distinguish real capture from synthetic and unit tests. Do not claim support merely because the package builds.

For development, install with `python -m pip install -e . build` in a venv, then run `python -m unittest discover -s tests -v`. Display checks: `./script/build_and_run.sh --verify` and `.venv/bin/python script/verify_visuals.py`. Current local validation: 11 tests, 11 graphical/orientation cases, native macOS Dock/focus checks. The [CI template](docs/ci/checks.yml) is inactive because the current GitHub token lacks workflow scope.

## License and credits

Original SonicViz code is **MIT**. CAVA and shader authors are credited, with full notices included in the package. CAVA/FFTW remain external dependencies with their own terms. **Eye of Phi is not included in this public release.** Slot 2 remains reserved until verified compatible redistribution permission is available. See [licensing](docs/LICENSING.md), [third-party notices](THIRD_PARTY_NOTICES.md) and [shader provenance](docs/SHADER-PROVENANCE.json). Independent project; no endorsement by CAVA's authors is implied.
