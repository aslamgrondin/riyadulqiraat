# Reprise · Al-Budūr, Beyrouth 1981

Depuis le dépôt existant, exécuter `python -m riyadul_qiraat resume`. Si le raccourci Python du système ne répond pas, utiliser l’interpréteur Python 3.12 du projet. Depuis une archive extraite, commencer par `python scripts/verify_snapshot.py`.

1. Lire AGENTS.md et les fichiers de suivi. Vérifier la branche main, le dernier commit, les tags et l’état des modifications locales. Examiner les entrées stale et changed_inputs avant de relancer un lot. Respecter les corrections existantes.
2. Les données atteignent la fin du quatrième quart, 2:74:37. Si un lot demeure marqué reviewed, contrôler son commit et ses empreintes avant de le déclarer intégré. Ne pas traiter les mêmes notices une deuxième fois.
3. Vérifier `python scripts/lease.py inspect budur-0011`. Prendre le bail si le lot est disponible avec `python scripts/lease.py claim budur-0011`. Conserver le jeton hors Git, utiliser les commandes checkpoint et release avec le curseur.
4. Reprendre en **2:75**, [page 35](https://shamela.ws/book/57/31), à partir de la notice sur أن يؤمنوا لكم qui suit la mention de ميثاقكم. Examiner la suite du quart et les inventaires des pages 36 et 37. Vérifier les renvois au moyen des seules clés QUL officielles.
5. Conserver l’indépendance entre extraction et contrôle, rapprocher les renvois et les corrections, puis vérifier les deux moteurs et les exports. Les quatre questions de source restent ouvertes. Aucun autre ouvrage n’est actif.
6. Sur un nouveau poste, réimporter le ZIP privé pour reconstruire le profil local-full. Ne publier ni texte intégral ni donnée de revue privée. Pour publier, partir de la branche publique [main](https://github.com/aslamgrondin/riyadulqiraat) et suivre [la procédure de transfert](../docs/releases.md). Aucun quota fiable ni redémarrage automatique n’est enregistré.
