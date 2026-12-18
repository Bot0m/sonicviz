# Contributing to SonicViz

SonicViz currently ships a **macOS-first preview**. **Linux and Windows ports are welcome through pull requests.** A passing unit test or package build alone does not establish support for a platform: capture, terminal interaction and graphical rendering need real validation.

## Platform contributions

Start with [PORTING.md](docs/PORTING.md). Open a platform-support issue describing the OS/version, CPU architecture, Python/CAVA versions, terminal, audio backend and what works. Small, reviewable PRs for capture, terminal behavior, packaging or graphics are welcome; you do not have to implement a complete port at once. The existing macOS behavior must remain functional.

Keep platform-specific code behind explicit platform checks. Keep graphical imports out of the default terminal path. Do not silently substitute synthetic data for failed real capture. Keep preferences compatible and preserve the documented key assignments. Slots 6–9 in graphical mode are reserved for the owner's upcoming designs; discuss changes to these assignments before implementing them.

## Development

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e . build
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/sonicviz --demo
.venv/bin/sonicviz --graphics --demo
.venv/bin/sonicviz --audio-check
.venv/bin/sonicviz --graphics --self-test work/validation
```

Windows: use `.venv\Scripts\python.exe` and `.venv\Scripts\sonicviz.exe`. The macOS shell helper is not a Windows installer. macOS graphics regression check: `.venv/bin/python script/verify_visuals.py`. Tests requiring a display must run in a real graphical session. Synthetic tests do not validate actual audio capture.

The CI template is in `docs/ci/checks.yml`; it is not active because the current GitHub token cannot create workflows. Do not claim CI success without a completed run.

## Pull requests

Use the [PR template](.github/PULL_REQUEST_TEMPLATE.md). Project convention: French title and sections **Résumé**, **Modifications**, **Tests**; English technical explanations are welcome if needed. Commits use Conventional Commits with an English type and French description. Include what you actually tested and what remains untested. Do not enable automatic merging.

## Licenses and provenance

Contributions to original SonicViz files are under the MIT license. Keep existing author notices. Every new third-party file must have a verified redistribution license, source URL, version and attribution. Update `THIRD_PARTY_NOTICES.md`, packaged license notices and the shader provenance manifest where applicable. Do not paste shaders with unknown or incompatible licenses.

Eye of Phi is excluded from this public release; do not restore it or slot 2 without verified compatible redistribution permission. See [the release blockers](docs/release/READINESS.md). Resolve permissions before public redistribution; credits alone do not establish permission. Do not bundle CAVA/FFTW binaries without reviewing their separate license and source obligations.

Do not include credentials, tokens, private logs, recordings or signing keys in issues or commits.

## Français

Les adaptations **Linux et Windows sont bienvenues par pull request**. macOS est la plateforme actuellement validée ; les autres restent des ports à construire et tester. Le guide de portage décrit les essais attendus. Conserver les commandes, les préférences et le fonctionnement macOS. Expliquer précisément les tests réalisés et les limites, sans présenter une compilation ou une animation synthétique comme une validation de la capture audio réelle. Respecter les licences et mentions d’auteur. Eye of Phi est exclu de la version publique et la touche graphique 2 reste réservée tant que son autorisation de redistribution n’est pas vérifiée.
