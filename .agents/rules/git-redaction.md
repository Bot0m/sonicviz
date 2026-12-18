# Rédaction des commits et pull requests

Règles définies dans les paramètres Git de l’utilisateur et reprises ici pour les interventions en conversation ou au terminal.

## Commits
- Utiliser Conventional Commits (format Commitizen) pour tous les messages de commit.
- Conserver les types en anglais : feat, fix, refactor, docs, test, build, chore, etc.
- Rédiger la description en français, de manière concise et descriptive.
- Ajouter un scope lorsqu’il améliore la clarté : `fix(connexion): corriger la reprise de session`.

## Pull requests
- Rédiger le titre et la description en français.
- Choisir un titre clair et concis qui résume le changement principal.
- Structurer la description avec **Résumé**, **Modifications** et **Tests**.
- Dans Résumé, expliquer brièvement le changement et sa raison.
- Dans Modifications, indiquer les changements techniques ou fonctionnels principaux.
- Dans Tests, décrire les vérifications effectuées et celles qui restent à faire.
- Signaler les ruptures de compatibilité, migrations, changements de configuration et limites connues lorsqu’ils existent.
- Utiliser Markdown ; rester concis et utile, sans répéter l’historique des commits.
- Ne pas activer la fusion automatique : elle est désactivée dans les paramètres de l’utilisateur.
