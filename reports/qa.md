# Contrôles de la version 0.2.3

| Contrôle | Résultat observé |
| --- | --- |
| Python | 70 tests réussis, dont les régressions sur les inventaires et la compatibilité des modalités |
| JavaScript | 10 132 vérifications réussies, dont 2 954 comparaisons de référence et 6 760 contrôles d’inventaires |
| Inventaires | 169 fiches × 20 transmissions × 2 contextes, vérifiées dans les deux moteurs |
| Concordance | 535 fiches, 5 197 liens, 10 mentions générales et 147 parcours locaux concordants |
| Projections | Les deux fichiers SQL sont rechargeables en mémoire sans erreur d’intégrité ni de clé étrangère |
| HTML | 535 fiches, tous les identifiants de modalités et 188 destinations internes contrôlés |
| QUL privé | 83 668 chaînes contrôlées à l’identique, 2 522 positions du pilote retrouvées et aucun marqueur inconnu |

Les 2 954 comparaisons se rapportent à 2 933 cas distincts. Un même cas peut nécessiter plusieurs requêtes. Les résultats d’un moteur ne jouent pas le rôle de référence scientifique pour l’autre. Les attentes sont conservées dans les jeux de référence. Les tests ne certifient pas la compréhension de toutes les nuances du livre.

## Points sensibles vérifiés

- **2:31** · Qālūn et Warsh ont chacun 18 parcours documentés jusqu’à l’arrêt sur le dernier mot, avec deux logiques différentes. Les 13 possibilités d’arrêt de chacun des deux transmetteurs de Ḥamzah sur le démonstratif sont vérifiées séparément.
- **2:49** · L’arrêt sur سوء appelle deux possibilités et celui sur بلاء cinq pour chacun des rapporteurs concernés.
- **2:54** · Les rôles homonymes d’ad-Dūrī ne se confondent pas. Les deux occurrences et les deux questions de lecture sont distinguées.
- **2:55** · Les trois couples d’as-Sūsī en liaison excluent le fatḥ associé au tarqīq du lām du nom divin.
- **2:58** · La règle de Warsh pour نؤمن ne s’étend pas à شئتم. Une application déduite reste distincte d’un renvoi explicitement résolu.

- **2:61** · Les rappels du badal de Warsh sont conservés sans durée imposée. Les lectures de عليهم avant الذلة sont vérifiées pour les vingt transmissions, en liaison et à l’arrêt.
- **2:63** · L’exclusion de l’idghām dans ميثاقكم est une information expresse, distincte d’une recherche sans résultat.
- **2:67** · Les deux faces d’arrêt de Ḥamzah sur هزوا restent distinctes de la lecture de Khalaf comme dixième imām.
- **2:71** · Les trois choix en liaison et les quatre reprises locales de Warsh sont séparés.
- **2:74** · Les sept transmissions avec sukūn et les treize avec kasra sont comparées au relevé de l’imprimé et du supplément. La mention d’une ḍamma dans le relevé de l’écart ne génère aucune lecture.

- **2:79** · La portée du lemme sans préfixe reste distincte de son application à la forme préfixée. Les attributions du grand idghām sur la même jonction restent rattachées à deux pages différentes.
- **2:85** · Les lectures de Khalaf comme dixième imām et comme transmetteur de Ḥamzah diffèrent sur le dernier verbe.
- **2:86** · Les quatre couples de Warsh sont testés aux deux extrémités de la jonction, avec poursuite et arrêt. Les combinaisons fatḥ avec tawassuṭ et taqlīl avec qaṣr sont exclues.
- **2:91** · Le repère de fin du quart est distinct de la notice sur l’ibdāl.

- **2:93** · La comparaison des couples de voyelles de قلوبهم distingue la liaison et l’arrêt. Sur يأمركم, le choix supplémentaire d’ad-Dūrī reste distinct du sukūn partagé avec as-Sūsī.
- **2:97 et 2:98** · Les quatre formes du nom sont distinguées du traitement de la hamza à l’arrêt. L’application au nom précédé d’un wāw est exclue en modes mentions et references.
- **2:102** · Les deux associations de ولكن الشياطين et les deux arrêts sur المرء sont indivisibles. Les tests écartent les associations croisées.
- **2:105** · La jonction du nūn au yāʾ en 2:105:10–11 est signalée comme déduite. La dernière jonction du quart s’étend seulement à 2:106:1.

- **2:106 et 2:114** · Les quatre couples de Warsh dans chacun des deux passages sont testés en liaison et à l’arrêt. L’exception à l’ibdāl d’as-Sūsī sur ننسأها fait l’objet d’un test distinct.
- **2:109–113** · Les répétitions déduites de شيء et les compléments de 2:112 restent hors des mentions directes. Les deux mots de يحكم بينهم portent la même jonction, avec ikhfāʾ et ghunnah chez as-Sūsī.
- **2:117 et 2:123** · Le rawm recommandé concerne les dix-huit transmissions avec rafʿ. Le yāʾ de يقبل est attribué aux vingt transmissions.

- **2:124–141** · Les onze occurrences d’إبراهيم couvrent chacune les vingt transmissions et les deux formes chez Ibn Dhakwān.
- **2:125 et 2:136** · Les choix de Warsh sont contrôlés par couples. Les durées d’arrêt sur النبيون portent la trace de leur déduction.
- **2:140** · Les tests excluent le cumul du naql et du taḥqīq de la seconde hamza chez Ḥamzah. Les deux rôles de Khalaf et les deux contextes d’entrée sont distingués.
- **Carnets individuels** · Les 5 040 associations sont comparées aux attributions SQL. Les contrôles portent sur les identifiants HTML, les liens, l’ordre des CSV et des JSONL et la séparation des vingt transmissions.

[Huitième quart](../docs/revue014.md) · [Inventaires du huitième quart](../docs/inventory014.md) · [Septième quart](../docs/revue013.md) · [Inventaires du septième quart](../docs/inventory013.md) · [Sixième quart](../docs/revue012.md) · [Inventaires du sixième quart](../docs/inventory012.md) · [Cinquième quart](../docs/revue011.md) · [Inventaires du cinquième quart](../docs/inventory011.md) · [Quatrième quart](../docs/revue010.md) · [Inventaires du quatrième quart](../docs/inventory010.md) · [Collation](../docs/collation-0007.md) · [Troisième quart](../docs/revue009.md) · [Inventaires](../docs/inventory009.md)
