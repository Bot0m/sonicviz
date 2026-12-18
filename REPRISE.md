# SonicViz 0.4.0 — public release

macOS Apple Silicon distribution, clean source history. Eye of Phi is excluded; graphical 2 is reserved until verified license permission. Private 0.3.1 history is archived in Bot0m/sonicviz-private and the original local code checkout.

Terminal 0–3 orientations; graphics 0,1,3,4,5 with comma variants on 3/5. Linux and Windows ports welcome via PR. Preferences preserved. Homebrew recipe is in Bot0m/homebrew-tap. See README and third-party notices.

Build with python -m build; test with python -m unittest discover -s tests -v and sonicviz --graphics --self-test work/validation. Source tests are separate from real audio permission checks.

Published: https://github.com/Bot0m/sonicviz/releases/tag/v0.4.0 ; install with `brew install Bot0m/tap/sonicviz`. Anonymous release download and SHA-256 verified. Public tap installation and `brew test` passed on the development Mac. Real audio capture still requires terminal permissions; synthetic checks do not replace it. The tap omits a redundant version declaration to pass Homebrew audit.
