# SonicViz

[English](README.md) · [Contribuer](CONTRIBUTING.md) · [Licences et crédits](THIRD_PARTY_NOTICES.md)

**Un visualiseur audio pour le Terminal, avec un mode graphique optionnel.** L’analyse locale du son système est assurée par [CAVA](https://github.com/karlstav/cava).

```sh
sonicviz             # Spectre classique dans le Terminal
sonicviz --graphics  # Visuels OpenGL dans une fenêtre séparée
```

**Version actuelle : 0.4.0 — version macOS Apple Silicon.** Les ports Linux et Windows sont ouverts aux contributions par pull request ; ces plateformes ne sont pas encore prises en charge. Le dépôt public exclut Eye of Phi ; la touche graphique 2 est réservée tant que son autorisation de redistribution n’est pas vérifiée.

## Plateformes

| Plateforme | État |
| --- | --- |
| macOS 14.2+, Mac Apple Silicon de développement | Préversion actuellement validée |
| Linux | Port communautaire souhaité ; fonctionnement non validé |
| Windows | Port communautaire souhaité ; fonctionnement non validé |

Le [guide de portage](docs/PORTING.md) décrit l’architecture, les contributions possibles et les essais attendus. Les Mac Intel et les autres matériels nécessitent leurs propres vérifications.

## Installation Homebrew

```sh
brew install Bot0m/tap/sonicviz
sonicviz
sonicviz --graphics
```

Prise en charge initiale : macOS 14.2+ sur Apple Silicon. Ports Intel, Linux et Windows bienvenus.

## Installation depuis les sources

Prérequis : Python 3.10+, CAVA 1.0.0 avec CoreAudio tap, macOS 14.2+ pour la capture de sortie système. OpenGL 3.3 est nécessaire uniquement au mode graphique.

```sh
brew install cava python@3.11
git clone https://github.com/Bot0m/sonicviz.git
cd sonicviz
SONICVIZ_PYTHON="$(brew --prefix python@3.11)/bin/python3.11" ./script/install.sh
~/.local/bin/sonicviz
```

L’installation utilise un environnement isolé dans `~/.local/share/sonicviz/venv`, conserve les préférences et crée la commande dans `~/.local/bin`. Si le shell ne la trouve pas, ajouter `export PATH="$HOME/.local/bin:$PATH"` à `~/.zshrc`, puis ouvrir un nouveau Terminal.

Au premier lancement, autoriser le Terminal à enregistrer l’audio système dans les réglages macOS Confidentialité et sécurité ; le redémarrer si demandé. Aucun microphone n’est utilisé. Le traitement est local, sans enregistrement sur disque ni envoi du son. Le CAVA Homebrew standard suffit : SonicViz possède son propre rendu.

Homebrew utilise le dépôt public [Bot0m/homebrew-tap](https://github.com/Bot0m/homebrew-tap). Il s’agit de notre tap, pas d’une entrée Homebrew Core. Les dépendances Python natives sont des wheels macOS arm64 épinglées et vérifiées par empreinte.

## Commandes Terminal

| Touche | Fonction |
| --- | --- |
| `0` | Du bas vers le haut, blanc par défaut |
| `1` | Du haut vers le bas |
| `2` | Du milieu vers le haut, moitié basse vide |
| `3` | Du milieu vers le haut et le bas, symétriquement |
| `←` / `→` | Barres continues plus fines / plus larges |
| `↑` / `↓` | Sensibilité |
| `f` / `b` | Palette / fond |
| `r` / `h` | Réinitialiser / afficher ou masquer toutes les informations |
| `q` / Échap | Quitter |

Les quatre orientations partagent leurs réglages. Les touches 4–9 et la virgule ne font rien dans le Terminal. Unicode et ANSI 256 couleurs requis. Ce mode ne crée aucune fenêtre graphique ni icône Python dans le Dock ; le Terminal est restauré à la fermeture.

## Commandes graphiques

| Touche | Visuel ou action |
| --- | --- |
| `0` | Spectre classique à blocs |
| `1` | Northern Lights |
| `2` | Réservé — Eye of Phi exclu en attente d’autorisation de licence |
| `3` | Barres ; `,` alterne les quatre orientations |
| `4` | Spectre façon Winamp |
| `5` | Orion ; `,` alterne Circle, Rotate, Saturn Subring et Saturn Core |
| `6`–`9` | Emplacements réservés aux futures créations |
| `←` / `→` | Éléments plus fins / plus épais, sans zoom de la scène |
| `↑` / `↓` | Sensibilité |
| `f` / `b` | Palette / fond |
| `r` / `h` | Réinitialiser l’effet actif / afficher ou masquer toutes les informations |
| `q` / Échap | Quitter |

Cliquer dans la fenêtre graphique pour les raccourcis. Sur macOS, elle fonctionne en mode accessoire sans icône Python dans le Dock ; fermer toute ancienne version après une mise à jour. Les deux modes démarrent sur 0, sans bandeau permanent.

Les préférences sont sauvegardées séparément : `~/.config/sonicviz/terminal-preferences.json` et `~/.config/sonicviz/preferences.json`. `$XDG_CONFIG_HOME` est respecté ; Windows utilise `%APPDATA%`. Les réglages graphiques suivent les noms des shaders et survivent à la renumérotation 4/5.

## Mises à jour et diagnostic

Depuis le clone existant, sur la branche d’implémentation :

```sh
git pull --ff-only
SONICVIZ_PYTHON="$(brew --prefix python@3.11)/bin/python3.11" ./script/install.sh
```

Fermer puis relancer SonicViz. `--demo` lance une démonstration synthétique explicite dans chaque mode. `sonicviz --audio-check` fournit un diagnostic de capture réelle pendant cinq secondes. `--cava /chemin/vers/cava` ou `SONICVIZ_CAVA` sélectionne l’analyseur externe. Un échec de capture n’est jamais masqué par une animation synthétique.

## Contributions communautaires

**Les adaptations Linux et Windows sont bienvenues par pull request**, même partielles : capture, console, rendu graphique ou installation. Lire [CONTRIBUTING.md](CONTRIBUTING.md) et [le guide de portage](docs/PORTING.md), puis utiliser les modèles d’issue et de PR. Indiquer l’environnement exact et séparer capture réelle, tests synthétiques et tests unitaires. Une compilation réussie ne suffit pas à annoncer une plateforme compatible.

Pour développer : installer `python -m pip install -e . build` dans un venv, puis `python -m unittest discover -s tests -v`. Contrôles graphiques : `./script/build_and_run.sh --verify` et `.venv/bin/python script/verify_visuals.py`. Vérifications locales actuelles : 11 tests, 11 cas graphiques/orientations et politique Dock/focus macOS. Le [modèle CI](docs/ci/checks.yml) est inactif car le jeton GitHub actuel n’a pas le droit workflow.

## Licence et crédits

Le code propre à SonicViz est sous **MIT**. CAVA et les auteurs des shaders sont crédités, avec leurs mentions complètes dans le paquet. CAVA/FFTW restent des dépendances externes soumises à leurs propres conditions. **Eye of Phi n’est pas inclus dans cette version publique.** La touche 2 reste réservée en attendant une autorisation de redistribution compatible vérifiée. Voir [les licences](docs/LICENSING.md), [les mentions des tiers](THIRD_PARTY_NOTICES.md) et [la provenance des shaders](docs/SHADER-PROVENANCE.json). Projet indépendant sans approbation implicite des auteurs de CAVA.
