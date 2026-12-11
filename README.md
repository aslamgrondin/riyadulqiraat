# Riyadul Qira’at — رياض القراءات — Le jardin des Qirâ’ât — projet co-conçu par Barrau et Aslam

**Pilote expérimental · 0.2.3 · 10 décembre 2026**
L’objectif est de retrouver les explications des ouvrages de qirāʾāt depuis les emplacements mot à mot de QUL et de parcourir les attributions par imam, transmission et modalité. Ce dépôt fournit les données et le code d’intégration. Le rendu du muṣḥaf reste indépendant.

**EN** · This experimental dataset maps selected reading variants from ʿAbd al-Fattāḥ al-Qāḍī’s Al-Budūr to QUL word locations. It includes a reproducible query engine, explicit reading contexts and traceable references. Partial coverage, pending expert review. Missing data never implies agreement.

**العربية** · رياض القراءات مشروع مشترك بين بارّو وأسلم لربط مسائل القراءات بمواضع الكلمات في القرآن الكريم. هذه عيّنة تجريبية من البدور الزاهرة للشيخ عبد الفتاح القاضي، تحتاج إلى مراجعة أهل الاختصاص. لا يدل غياب النتيجة على اتفاق القراء.

## Lire le pilote

Pour lire les fiches, télécharger le **carnet HTML** dans les [versions publiées](https://github.com/aslamgrondin/riyadulqiraat/releases) et l’ouvrir dans un navigateur. Dans le ZIP public extrait, ouvrir **exports/public-safe/Carnet-de-relecture.html**. Le sommaire conduit aux fiches par verset. Chaque fiche indique le contexte de lecture, la page imprimée, les transmissions et les éventuels renvois. Les formulations bilingues sont des synthèses de travail. Utiliser **review.csv** pour signaler une correction, en conservant les identifiants.

Le [témoin numérique](https://quranpedia.app/books/b57/index.html) reproduit l’édition de Dār al-Kitāb al-ʿArabī, Beyrouth, 1401/1981. [Turāth](https://turath.io/book/57) donne accès au fac-similé. Les corrections annexées demandent une vérification séparée.

| Mesure | Pilote du 10 décembre 2026 |
| --- | --- |
| Objet | Transitions, al-Fātiḥah et début d’al-Baqarah jusqu’à 2:141 |
| Registre | 10 imāms et 20 transmissions |
| Fiches | 535, dont 519 avec modalités |
| Modalités et attributions | 1 251 modalités contextualisées et 5 197 liens avec les transmissions |
| Repères | 2 522 positions lexicales, dont 503 liées à au moins une fiche |
| Contrôle | 2 954 comparaisons de référence, aucune validation scientifique humaine |

La vérification de l’archive QUL complète porte sur 77 432 mots et 6 236 marqueurs de versets. La couverture d’Al-Budūr reste partielle. L’absence de résultat ne prouve aucun accord. Le profil de diffusion exclut le texte intégral de QUL et celui du livre. Les [droits et licences](DATA_LICENSES.md) restent à établir avant toute réutilisation qui les requiert.

## Premier juzʾ · Vingt carnets individuels

La commande `python scripts/export_readers.py` crée dans `exports` une archive du premier juzʾ. Ouvrir le dossier **Carnets** pour consulter une seule transmission hors ligne. Les dossiers **CSV** et **JSONL** contiennent les mêmes 5 040 attributions. Les passages sans mot d’ancrage, les transitions générales et les repères sans attribution restent dans le carnet commun. Une note de contexte peut mentionner d’autres lecteurs.

## Huitième quart · 2:124–141

Les [notices](docs/revue014.md) et les [inventaires](docs/inventory014.md) ajoutent 68 fiches. Les onze occurrences d’إبراهيم du quart renvoient à une même notice. Chaque occurrence conserve les deux possibilités d’Ibn Dhakwān. Les [quatre couples de Warsh en 2:136](docs/budur-0014b.md) distinguent la lecture en liaison des durées finales déduites à l’arrêt. Les [arrêts en 2:140](docs/budur-0014c.md) séparent le mot pris isolément de la lecture après قُلْ.

## Septième quart · 2:106–123

Les [notices](docs/revue013.md) et les [inventaires](docs/inventory013.md) ajoutent 68 fiches. Parmi elles, les déductions sur [شَيْءٍ](docs/budur-0013e.md) et sur [trois mots de 2:112](docs/budur-0013f.md) sont identifiées séparément. Deux points de transcription demandent encore une vérification sur l’imprimé.

Chez Warsh, on retrouve les quatre couples du badal et du līn avec la portée `2:106:4+18` et les quatre couples de الدنيا et الآخرة avec `2:114:24+28`. La [documentation](docs/integration.md) explique quand le second mot peut être lu à l’arrêt.

## Sixième quart · 2:92–105

Les [notices](docs/revue012.md) et les [inventaires](docs/inventory012.md) ajoutent 40 fiches. Le premier mot de 2:106 permet de repérer la jonction العظيم ما. Ce mot appartient aussi au septième quart et conserve une seule clé.

Pour [comparer deux transmissions](docs/integration.md) sur un même mot, choisir la liaison ou l’arrêt. Par exemple, sur قلوبهم en 2:93:17, Ruways et Ḥafṣ se distinguent en liaison et partagent les mêmes deux opérations à l’arrêt. Les comparaisons indiquent quand les données sont insuffisantes.

## Cinquième quart · 2:75–91

Cette copie de travail ajoute 65 fiches. Les [notices](docs/revue011.md) et les [inventaires](docs/inventory011.md) permettent notamment de distinguer les deux emplois de أيديهم en 2:79, de consulter les quatre couples de Warsh en 2:86 et de comparer les arrêts sur فلم en 2:91. Les applications aux formes préfixées en 2:79:5 et 2:90:25 restent à confirmer.

## Quatrième quart · 2:60–74

Les [notices](docs/revue010.md) et les [inventaires](docs/inventory010.md) de 2:60 à 2:74 ajoutent 52 fiches. En 2:71, les [reprises de Warsh](docs/budur-0010c.md) distinguent le départ par le lām du départ par la hamzat al-waṣl. En 2:74, la kasra du hāʾ de فَهِيَ pour treize transmissions provient du [correctif n° 2 du supplément](https://shamela.ws/book/57/355). La fiche distingue ce correctif du texte imprimé.

## Interroger hors ligne

Python 3.12 avec sqlite3 suffit à reconstruire la base. Node.js permet d’utiliser séparément le moteur JavaScript. Aucun téléchargement de corpus ni serveur ne sont nécessaires pour ces exemples.

```sh
python scripts/verify_snapshot.py
python -m riyadul_qiraat query --word 2:11:2 --reader ruways-an-yaqub
python -m riyadul_qiraat query --word 2:22:7 --reader khalaf-an-hamza --mode mentions
python -m riyadul_qiraat query --word 2:8:11 --reader warsh-an-nafi --context waqf
python -m riyadul_qiraat combinations --reader susi-an-abu-amr --scope 2:55:8+9
python -m riyadul_qiraat query --word 2:71:18 --reader warsh-an-nafi --context ibtida --facet entry=lam
python -m riyadul_qiraat query --word 2:74:7 --evidence editorial_correction
python -m riyadul_qiraat combinations --reader warsh-an-nafi --scope 2:86:5+6
python -m riyadul_qiraat compare --word 2:93:17 --reader ruways-an-yaqub --context wasl
python -m riyadul_qiraat compare --word 2:93:22 --reader duri-an-abu-amr --against susi-an-abu-amr --context wasl
python -m unittest discover -s tests
node scripts/query.cjs test
python -m riyadul_qiraat export --format all --profile public-safe
python -m riyadul_qiraat resume
```

Le troisième élément d’une clé de position désigne le mot. Le mode `mentions` limite la recherche aux mentions locales, `references` inclut les renvois résolus et `all` inclut aussi les applications déjà encodées. Pour le détail des combinaisons, consulter les champs de contexte, les contraintes et la fiche source.

Les fichiers de référence sont les JSONL de [data/canonical](data/canonical). Les projections SQLite, SQL, JSON, JSONL, CSV et HTML sont reproductibles depuis ces fichiers. Les vues par sourate ne remplacent pas les relations entre fiches.

## Poursuivre le travail

Les notices et les inventaires des huit premiers quarts sont réunis. Le lot 0015 reprend en 2:142. Les [six points de source ouverts](reports/coverage.md) et la relecture humaine sont à suivre séparément. Al-Budūr demeure le seul ouvrage actif.

[Installation](docs/SETUP_PC.md) · [Données QUL](docs/qul.md) · [Intégration](docs/integration.md) · [Méthode](docs/methodology.md) · [Relecture](docs/scientific_review.md) · [Couverture](reports/coverage.md) · [Contrôles](reports/qa.md) · [Reprise](state/RESUME.md) · [Contribuer](CONTRIBUTING.md) · [Citer](CITATION.cff)
