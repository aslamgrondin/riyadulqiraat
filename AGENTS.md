# Riyadul Qira’at

Lire state/RESUME.md, project.json, batches.jsonl, progress.md et issues.jsonl dans state. Vérifier git status, git log -1 et les empreintes avant tout nouveau lot. Un seul intégrateur. Pour chaque lot, un extracteur possède le fichier data/staging/<id>.jsonl et un autre lecteur consulte la source indépendamment. Transférer seulement les synthèses originales et les repères vérifiés. Ne jamais commettre de texte tiers intégral, de secret ni de donnée personnelle de revue.

Édition budur-1981 exclusivement. Ancrages QUL vérifiés, jamais de tokenisation de secours. Consulter les conventions, rechercher les rappels de fin de quart, et isoler les corrections du supplément. Vérifier les deux rôles de Khalaf et d’al-Dūrī, les compléments et les exceptions. Ne jamais transformer une absence en accord ni un avis en consensus. Pas de validation humaine par un modèle.

Exécuter python -m riyadul_qiraat validate et python -m unittest discover -s tests avant intégration. Contrôler les différences, commettre puis seulement enregistrer le statut integrated en citant le commit. Recalculer les rapports et tester le ZIP hors du dépôt. Aucune extraction d’un autre ouvrage avant l’achèvement et le contrôle de V1–V3.
