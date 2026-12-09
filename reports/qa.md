# Contrôles de la version 0.2.1

| Contrôle | Résultat observé |
| --- | --- |
| Python | 38 tests réussis, dont les régressions sur les inventaires et la compatibilité des modalités |
| JavaScript | 3 315 vérifications réussies, dont 809 comparaisons de référence et 2 360 contrôles d’inventaires |
| Inventaires | 59 entrées × 20 transmissions × 2 contextes, vérifiées dans les deux moteurs |
| Concordance | 242 fiches, 2 578 liens, 5 mentions générales et 114 parcours locaux concordants |
| Projections | Les deux fichiers SQL sont rechargeables en mémoire sans erreur d’intégrité ni de clé étrangère |
| HTML | 242 fiches, tous les identifiants de modalités et 83 destinations internes contrôlés |
| QUL privé | 83 668 chaînes contrôlées à l’identique, 876 positions du pilote retrouvées et aucun marqueur inconnu |

Les 809 comparaisons se rapportent à 788 cas distincts. Un même cas peut nécessiter plusieurs requêtes. Les résultats d’un moteur ne jouent pas le rôle de référence scientifique pour l’autre. Les attentes sont conservées dans les jeux de référence. Les tests ne certifient pas la compréhension de toutes les nuances du livre.

## Points sensibles vérifiés

- **2:31** · Qālūn et Warsh ont chacun 18 parcours documentés jusqu’à l’arrêt sur le dernier mot, avec deux logiques différentes. Les 13 possibilités d’arrêt de chacun des deux transmetteurs de Ḥamzah sur le démonstratif sont vérifiées séparément.
- **2:49** · L’arrêt sur سوء appelle deux possibilités et celui sur بلاء cinq pour chacun des rapporteurs concernés.
- **2:54** · Les rôles homonymes d’ad-Dūrī ne se confondent pas. Les deux occurrences et les deux questions de lecture sont distinguées.
- **2:55** · Les trois couples d’as-Sūsī en liaison excluent le fatḥ associé au tarqīq du lām du nom divin.
- **2:58** · La règle de Warsh pour نؤمن ne s’étend pas à شئتم. Une application déduite reste distincte d’un renvoi explicitement résolu.

[Collation](../docs/collation-0007.md) · [Troisième quart](../docs/revue009.md) · [Inventaires](../docs/inventory009.md)
