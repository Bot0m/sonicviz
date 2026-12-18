# Third-party notices / Mentions des tiers

Original SonicViz code: Copyright (c) 2026 Tom Perrocheau, MIT. Full text in LICENSE and licenses/SONICVIZ-MIT.txt.

## CAVA

Seven shader files derive from CAVA 1.0.0 (Karl Stavestrand and contributors), distributed under MIT. CAVA-MIT.txt is retained in the package; Orion SPDX headers credit 2026 rezky_nightky. Source URLs and original hashes: docs/SHADER-PROVENANCE.json. Sources: https://github.com/karlstav/cava/tree/1.0.0 .

Northern Lights has palette/background/alpha changes; Winamp has a bounded gradient index. SonicViz wraps the bar shader for orientations at runtime. Original notices and Orion author headers are preserved.

## Excluded effect

Eye of Phi / ChunderFPV is NOT included in the public source, wheel or release archive. Slot 2 is reserved until compatible redistribution permission is verified. No claim is made that CAVA distributes it illegally; this release avoids an unverified origin license.

## External analyzer

CAVA is installed separately by Homebrew and used as a subprocess. SonicViz does not bundle or link its audio engine. FFTW normally used by CAVA has GPL terms: https://www.fftw.org/faq/section1.html#isfftwfree . Future bundling/linking requires a new license review.

## Python dependencies

- pygame-ce 2.5.8: LGPL-2.1-or-later, with additional notices for bundled native libraries. https://github.com/pygame-community/pygame-ce/tree/2.5.8
- ModernGL 5.13.0: MIT. https://github.com/moderngl/moderngl
- glcontext 3.3.0: MIT. https://github.com/moderngl/glcontext

Homebrew installs their unmodified upstream wheels, pinned by SHA-256. Their package metadata and bundled license files are preserved. These dependencies remain replaceable in the isolated environment; their corresponding upstream sources remain available at the project/version links and PyPI source archives. No dependency is relabeled as SonicViz-owned code.

## Français

Le code propre à SonicViz est sous MIT. Les sept effets CAVA conservent leurs mentions et licence, notamment celles de l’auteur Orion. Eye of Phi est exclu de la version publique et 2 reste réservé. CAVA/FFTW sont installés séparément. Les dépendances Python gardent leurs propres licences, métadonnées et fichiers de mentions.
