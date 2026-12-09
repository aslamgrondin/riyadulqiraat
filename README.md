# Riyadul Qira’at — رياض القراءات — Le jardin des Qirâ’ât — projet co-conçu par Barrau et Aslam

**Pilote expérimental · 0.2.1 · 9 décembre 2026**
L’objectif est de retrouver les explications des ouvrages de qirāʾāt depuis les emplacements mot à mot de QUL et de parcourir les attributions par imam, transmission et modalité. Ce dépôt fournit les données et le code d’intégration. Le rendu du muṣḥaf reste indépendant.

**EN** · This experimental dataset maps selected reading variants from ʿAbd al-Fattāḥ al-Qāḍī’s Al-Budūr to QUL word locations. It includes a reproducible query engine, explicit reading contexts and traceable references. Partial coverage, pending expert review. Missing data never implies agreement.

**العربية** · رياض القراءات مشروع مشترك بين بارّو وأسلم لربط مسائل القراءات بمواضع الكلمات في القرآن الكريم. هذه عيّنة تجريبية من البدور الزاهرة للشيخ عبد الفتاح القاضي، تحتاج إلى مراجعة أهل الاختصاص. لا يدل غياب النتيجة على اتفاق القراء.

## Lire le pilote

Dans le ZIP extrait, ouvrir **exports/public-safe/Carnet-de-relecture.html**. Le sommaire conduit aux fiches par verset. Chaque fiche indique le contexte de lecture, la page imprimée, les transmissions et les éventuels renvois. Les formulations bilingues sont des synthèses de travail. Utiliser **review.csv** pour signaler une correction, en conservant les identifiants.

Le [témoin numérique](https://quranpedia.app/books/b57/index.html) reproduit l’édition de Dār al-Kitāb al-ʿArabī, Beyrouth, 1401/1981. [Turāth](https://turath.io/book/57) donne accès au fac-similé. Les corrections annexées demandent une vérification séparée.

| Mesure | Pilote du 9 décembre 2026 |
| --- | --- |
| Objet | Transitions, al-Fātiḥah et début d’al-Baqarah jusqu’à 2:59 |
| Registre | 10 imāms et 20 transmissions |
| Fiches | 242, dont 234 avec modalités |
| Modalités et attributions | 629 modalités contextualisées et 2 578 liens avec les transmissions |
| Repères | 876 positions lexicales, dont 213 liés à au moins une fiche |
| Contrôle | 809 comparaisons de référence, aucune validation scientifique humaine |

La vérification de l’archive QUL complète porte sur 77 432 mots et 6 236 marqueurs de versets. La couverture d’Al-Budūr reste partielle. L’absence de résultat ne prouve aucun accord. Le profil de diffusion exclut le texte intégral de QUL et celui du livre. Les [droits et licences](DATA_LICENSES.md) restent à établir avant toute réutilisation qui les requiert.

## Interroger hors ligne

Python 3.12 avec sqlite3 suffit à reconstruire la base. Node.js permet d’utiliser séparément le moteur JavaScript. Aucun téléchargement de corpus ni serveur ne sont nécessaires pour ces exemples.

```sh
python scripts/verify_snapshot.py
python -m riyadul_qiraat query --word 2:11:2 --reader ruways-an-yaqub
python -m riyadul_qiraat query --word 2:22:7 --reader khalaf-an-hamza --mode mentions
python -m riyadul_qiraat query --word 2:8:11 --reader warsh-an-nafi --context waqf
python -m riyadul_qiraat combinations --reader susi-an-abu-amr --scope 2:55:8+9
python -m unittest discover -s tests
node scripts/query.cjs test
python -m riyadul_qiraat export --format all --profile public-safe
python -m riyadul_qiraat resume
```

Le troisième élément d’une clé de position désigne le mot. Le mode `mentions` limite la recherche aux mentions locales, `references` inclut les renvois résolus et `all` inclut aussi les applications déjà encodées. Pour le détail des combinaisons, consulter les champs de contexte, les contraintes et la fiche source.

Les fichiers de référence sont les JSONL de [data/canonical](data/canonical). Les projections SQLite, SQL, JSON, JSONL, CSV et HTML sont reproductibles depuis ces fichiers. Les vues par sourate ne remplacent pas les relations entre fiches.

## Poursuivre le travail

Les notices et les inventaires des trois premiers quarts sont réunis. Le lot 0010 reprend en 2:60. Les [quatre points de source ouverts](reports/coverage.md) et la relecture humaine sont à suivre séparément. Al-Budūr demeure le seul ouvrage actif.

[Installation](docs/SETUP_PC.md) · [Données QUL](docs/qul.md) · [Intégration](docs/integration.md) · [Méthode](docs/methodology.md) · [Relecture](docs/scientific_review.md) · [Couverture](reports/coverage.md) · [Contrôles](reports/qa.md) · [Reprise](state/RESUME.md) · [Contribuer](CONTRIBUTING.md) · [Citer](CITATION.cff)
