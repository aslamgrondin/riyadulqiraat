# Relecture et corrections

Comparer les deux contextes de lecture et les deux rôles homonymes dans le [jeu de référence](../tests/reference.json). Inscrire les propositions sur une copie de review.csv exportée en UTF-8. Les cellules qui risquent d’être interprétées comme des formules reçoivent une apostrophe dans les CSV. Les originaux JSONL sont conservés sans transformation.

```sh
python -m riyadul_qiraat import-review --source corrections.csv --dry-run
python -m riyadul_qiraat import-review --source corrections.csv
```

Le script met les propositions en attente sous sources/private/review, indexées par SHA-256 du CSV. Rejouer le même fichier n’applique rien deux fois. Il ne modifie aucune attribution. Une validation exige la décision explicite d’une personne compétente, son accord pour l’identification, la date et les limites précises de son contrôle. Conserver la version précédente, le motif et les liens aux preuves. Traiter les divergences au lieu d’écraser une lecture concurrente.


La version de travail 0.2.3 contient une version de lecture, exports/public-safe/Carnet-de-relecture.html, et une feuille review.csv de 5 197 lignes de données. Le carnet inclut aussi les seize fiches sans attribution. Pour signaler une remarque sur l’une de ces fiches, indiquer son identifiant et la page imprimée dans un ticket de revue. Les jeux supplémentaires sont décrits dans [la revue des notices](review_006.md) et [celle des inventaires](review_006d.md).

Pour le cinquième quart, vérifier en priorité la portée des deux lemmes أيديهم et الكافرين sur les occurrences préfixées 2:79:5 et 2:90:25. Ces deux fiches conservent le statut de déduction. Contrôler aussi les quatre couples de Warsh en 2:86:5–6 et leur condition de liaison.

Pour le sixième quart, confronter le report à وَجِبْرِيلَ en 2:98:7 aux pages 37 et 323. La restriction du tashīl à l’arrêt sur وميكال repose sur le contexte. Vérifier également l’objet du rappel sur خير لو en 2:103 et distinguer en 2:105 le renvoi sur le verbe de l’application déduite sur la jonction أن ينزل.

## Septième quart

Comparer les [notices](revue013.md) avec les pages imprimées 38 et 39. La transcription de Shamela laisse indéterminée la voyelle du premier nūn de ننسخ chez Ibn ʿĀmir. Le [témoin parallèle](https://www.islamweb.net/amp/ar/library/content/229/15/الربع-السابع-من-الجزء-الأول) précise la ḍamma. En 2:123:11, le même témoin et QUL donnent منها alors que Shamela présente منهما. Garder l’accord sur le yāʾ de يقبل distinct du contrôle de ce pronom.

Contrôler la portée des [applications déduites](budur-0013e.md) et des [compléments](budur-0013f.md). Vérifier les quatre couples de Warsh en 2:106 et 2:114, la réalisation du mīm en 2:113:24–25 chez as-Sūsī, et le caractère recommandé du rawm de فيكون à la lecture au rafʿ en 2:117.

## Huitième quart et premier juzʾ

Revoir les pages imprimées 39 à 41. Le [témoin parallèle](https://islamweb.net/ar/library/content/229/16/الربع-الثامن-من-الجزء-الأول) confirme les indications principales de la transcription. La collation visuelle reste à faire. Pour إبراهيم, la portée déclarée est toute la sourate. Le pilote expose les onze emplois déjà atteints. Poursuivre ce contrôle lors du dépouillement des versets suivants.

Contrôler la préférence en cas d’arrêt sur مُصَلًّى, la condition de liaison entre les six repères de 2:136 et la déduction des durées de l’arrêt sur النبيون. Vérifier la distinction entre la lecture isolée et la lecture après قُلْ pour ءأنتم en 2:140. Vérifier les exclusions d’idghām en 2:132 et 2:139 et la portée des rappels de fin de quart. Les [420 cas](revue014.md) et les [25 entrées d’inventaire](inventory014.md) servent de support de revue.

Les carnets individuels conservent les identifiants des modalités du carnet commun. Pour proposer une correction, reporter ces identifiants dans la feuille commune `review.csv` avec le rapporteur concerné. Les CSV des carnets individuels servent uniquement à la consultation.

## Neuvième quart · 2:142–157

Comparer à l’imprimé les [pages 41 à 43](https://shamela.ws/book/57/37). Le [témoin parallèle](https://islamweb.net/ar/library/content/229/17/الربع-الأول-من-الجزء-الثاني) confirme la suite de نرى au changement de page. Les numéros s3 et s4 sont des repères de continuité du découpage numérique. Les liens directs vers les pages de Shamela font foi pour localiser les passages.

Relire le renvoi aux voyelles de قلوبهم العجل, la portée du premier ولئن de 2:145 et les arrêts sur أبناءهم et أهواءهم. Distinguer les choix d’entrée et de finale en 2:154. Vérifier la déduction pour أولئك sans préfixe en 2:157 et l’application à بِشَيْءٍ en 2:155. L’inventaire imprime جاء, que le relevé rattache à l’unique جاءك en 2:145:26. Les [379 cas de référence](revue015.md) et les [15 entrées d’inventaire](inventory015.md) sont des contrôles techniques. La validation scientifique humaine reste ouverte.

## Dixième quart · 2:158–176

Les quatre couples de Warsh entre آباؤهم et شيئًا en 2:170 sont conservés sans produit supplémentaire. L’inventaire de يَرَى en 2:165 distingue la liaison et l’arrêt. La limite du quart provient de la transition vers 2:177.

Relire le rappel sur les pronoms, les deux emplois de تبرّأ et les contextes de اضطرّ. En 2:171, les deux finales restent indexées séparément. Contrôler les pages 43–44 sur l’imprimé. Aucune validation humaine attestée.

## Onzième quart · 2:177–188

En 2:184, Yaʿqūb suit la lecture en tāʾ de تَطَوَّعَ. En 2:158 il suit la lecture en yāʾ. Les quatre et six combinaisons de Warsh en 2:177–178, les six de Qālūn en 2:186, les choix sur أُخَرَ et الْبَأْسَاءِ et les deux avis sur شَهْرُ رَمَضَانَ sont conservés par contexte.

Les dix fiches avec réserve comprennent quatre nouvelles entrées pour trois questions. La durée du qaṣr de الْبَأْسَاءِ reste à vérifier sur l’imprimé, les deux mentions de فَهُوَ sont déduites du parallèle وَهُوَ, et le titre ولتكلموا de Shamela est rapproché de وَلِتُكْمِلُوا. La catégorie imala.khaf concerne uniquement l’alif de خاف en 2:182. Contrôler les pages 44–46 sur l’imprimé. Aucune validation humaine attestée.

Pour le point de graphie de 2:185, comparer la [notice de Shamela](https://shamela.ws/book/57/42), la [transcription parallèle](https://www.islamweb.net/ar/library/content/229/19/الربع-الثالث-من-الجزء-الثاني) et le [repère QUL](https://qul.tarteel.ai/word_texts/192). Il s’agit du même ouvrage. Le rappel sur فَهُوَ concerne deux fiches, la voyelle du hāʾ et le hāʾ de pause. Les deux références à la page 27 restent classées parmi les déductions.

## Douzième quart · 2:189–202

En 2:200, Warsh a cinq combinaisons entre آباءكم et ذكرًا. Le tawassuṭ du badal impose le tafkhīm du rāʾ. Les liaisons de الدنيا avec الآخرة en 2:200 et 2:201 sont traitées séparément, avec quatre couples déduits pour chacune.

La conjonction entre ورش et السوسي, pour وَأْتُوا en 2:189:20, est absente chez Shamela et présente chez Islamweb. Relire le passage sur l’imprimé. Distinguer aussi les arrêts au second mot de la jonction du mīm et les choix du mot pris isolément. Contrôler les pages 47–48 sur l’imprimé. Aucune validation humaine attestée.
