# Reprise · Al-Budūr, Beyrouth 1981

Depuis le dépôt existant, exécuter `python -m riyadul_qiraat resume`. Si le raccourci Python du système ne répond pas, utiliser l’interpréteur Python 3.12 du projet. Depuis une archive extraite, commencer par `python scripts/verify_snapshot.py`.

1. Lire AGENTS.md et les fichiers de suivi. Vérifier la branche main, le dernier commit, les tags et l’état des modifications locales. Examiner les entrées stale et changed_inputs avant de relancer un lot. Respecter les corrections existantes.
2. Le douzième quart se termine en 2:202:8. Pour un lot marqué reviewed, vérifier le commit et les empreintes avant de le déclarer intégré. Conserver les corrections locales.
3. Vérifier `python scripts/lease.py inspect budur-0019`. Prendre le bail si le lot est disponible avec `python scripts/lease.py claim budur-0019`. Conserver le jeton hors Git, utiliser les commandes checkpoint et release avec le curseur.
4. Reprendre le cinquième quart du deuxième juzʾ en **2:203**. Contrôler les signes de quart attachés à 2:203:1 et 2:219:1 dans le ZIP QUL. À la [page 48](https://shamela.ws/book/57/44), distinguer les rappels sur وهو, قيل, رءوف et ولبئس de la notice sur في السلم. Vérifier la fin en 2:218.
5. Vérifier les deux moteurs et les exports. 11 fiches avec réserve figurent dans reports/unresolved.jsonl. Contrôler visuellement les pages 38 à 48 de l’imprimé. Aucun autre ouvrage n’est actif.
6. Sur un nouveau poste, réimporter le ZIP privé pour reconstruire le profil local-full. Ne publier ni texte intégral ni donnée de revue privée. Pour publier, partir de la branche publique [main](https://github.com/aslamgrondin/riyadulqiraat) et suivre [la procédure de transfert](../docs/releases.md). Aucun quota fiable ni redémarrage automatique n’est enregistré.
