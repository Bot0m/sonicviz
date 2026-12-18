# Linux and Windows ports / Portages Linux et Windows

## Current support

| Platform | Status | Contribution scope |
| --- | --- | --- |
| macOS 14.2+, development Apple Silicon Mac | Current supported preview; user-tested | Regressions, packaging, wider hardware validation |
| Linux | Community port wanted; not declared supported | Capture backend selection, terminal/graphics, packaging |
| Windows | Community port wanted; not declared supported | Output capture, console handling, graphics, installer |

Intel macOS, other display drivers, distros and Windows builds need explicit evidence; do not infer coverage from the development machine.

## Architecture

- `audio.py`: runs the independently installed CAVA executable and reads 64 ASCII frequency bands. macOS explicitly uses CoreAudio tap; Linux and Windows currently use CAVA's default backend.
- `terminal.py`: Unicode/ANSI output, input and cleanup. POSIX uses termios/select; Windows has a console/virtual-terminal path which remains unvalidated.
- `app.py`: optional pygame-ce/ModernGL display, no graphical import in default terminal mode.
- `macos.py`: macOS-only accessory activation policy; must not run on Linux/Windows.
- `state.py`: preferences and graphical controls. Preferences follow platform config roots.

CAVA remains an external dependency. Keep its discovery override (`--cava` / `SONICVIZ_CAVA`) and return clear diagnostics when it stops. An analyzer failure must not turn into a fake music animation.

## Evidence to include with a PR

1. OS/version, architecture, Python and CAVA versions, terminal and graphics driver/context.
2. Installation and `sonicviz --version` / `--help`.
3. Real system-output capture (`--audio-check`) with known playback; verify the visual responds to starting/stopping playback. Report whether manual routing/backend settings are needed. Do not upload private audio.
4. Terminal orientations 0–3, width arrows, sensitivity, palettes/background, help, reset, resize, quit/Ctrl+C and terminal restoration. Unsupported 4–9/comma must have no effect.
5. Optional graphics 0–5, orientation cycle on 3, Orion cycle on 5, thickness without zoom, focus and quit. Report separately if graphics is not yet supported.
6. Saved preferences, clean install and update behavior; avoid regressions on existing paths.
7. Unit-test results and explicit skipped tests; display/synthetic checks and real capture results reported separately.

## Packaging proposals

Linux: document the specific distro, CAVA package/backend and dependency versions; propose packaging after a reproducible installation works. Windows: propose a venv-based installer or appropriate package format, including CAVA discovery and Unicode/ANSI console behavior. A packaging PR must not advertise unvalidated capture/graphics as supported.

## Français

Un port partiel est utile : capture, Terminal, interface graphique ou installation peuvent être proposés séparément. La PR doit identifier l’environnement exact, expliquer ce qui fonctionne et ce qui reste à faire. Les adaptations communautaires n’obligent pas à réécrire le moteur macOS. Les nouveaux droits sur du code tiers doivent être vérifiés avant intégration.
