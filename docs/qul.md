# Repères QUL et import privé

## Ce que contient le pilote

Les positions de mots de la Fātiḥah et des vingt-cinq premiers versets d’al-Baqarah ont été vérifiées sur les fiches publiques de [QUL](https://qul.tarteel.ai/word_roots/1) le 9 décembre 2026. Le fichier [sources/qul.json](../sources/qul.json) associe chaque verset à sa fiche. Le pilote initial conservait 360 références lexicales sur 32 versets. La version de travail atteint désormais la fin de 2:202. Chaque composante commence à 1. Les quatre premiers mots de la basmalah se trouvent en 1:1, la première position d’al-Baqarah en 2:1:1. L’index ne crée aucun emplacement avant cette dernière. Dans 1:7, les deux occurrences du même pronom occupent les positions 4 et 7. Le contexte distingue ces occurrences.

Ces références permettent de joindre des données sans diffuser le texte QUL. Elles indiquent où chercher. Elles ne mesurent ni la couverture du livre ni la complétude d’un téléchargement. Les outils de QUL ne montrent pas tous les mêmes lignes. Ainsi [la page de contrôle du tajwīd](https://qul.tarteel.ai/tajweed_words?page=2) affiche le numéro du verset en 1:7:10 alors que [la fiche lexicale](https://qul.tarteel.ai/word_roots/7) se termine au neuvième mot. L’import conserve toute position présente dans le fichier, marqueurs compris.

## Installer la ressource

1. Vérifier les conditions applicables à l’usage prévu. La [fiche KFGQPC Hafs, mot à mot](https://qul.tarteel.ai/resources/quran-script/kfgqpc-hafs-script-word-by-word) indique une licence non confirmée. La [FAQ de QUL](https://qul.tarteel.ai/docs/faq) demande de considérer ces droits comme non acquis tant qu’ils ne sont pas précisés. Le texte et les fichiers bruts restent exclus de la distribution.
2. Avec son propre compte QUL, sélectionner **JSON**, puis **Download**. Garder le fichier original, même si le navigateur propose de le décompresser. La page du 28 mai 2025 publie le MD5 `e9e35d01340bd554a943a3fac11253fa` pour ce téléchargement. Aucun mot de passe n'est requis par le code.
3. Depuis la racine du dépôt, remplacer le chemin d’exemple et lancer les commandes suivantes.

```powershell
python -m riyadul_qiraat import-qul --source "C:\dossier\fichier-original.json.zip" --dry-run
python -m riyadul_qiraat import-qul --source "C:\dossier\fichier-original.json.zip"
```

Le contrôle à blanc ne crée aucun fichier. L’import copie les octets sous `sources/private/qul/<sha256>.raw` puis active le reçu `current.json` par remplacement atomique. Un fichier antérieur différent conserve son nom propre. Le reçu privé indique l’URL, la date d’import, les empreintes de l’archive et du JSON, les décomptes de sourates, versets, positions, mots, marqueurs et éléments à classer. Le MD5 sert uniquement à rapprocher l’archive du catalogue. Le SHA-256 permet de détecter toute modification ultérieure. En cas d’écart, vérifier l’édition et l’empreinte officielle avant de versionner une nouvelle ressource et de revoir les ancrages.

## Contrat et limites

L’import cible l’[exporteur mot à mot de QUL](https://github.com/TarteelAI/quranic-universal-library/blob/9f2087f44492a5951ad4d96c5ef3fd3ad57f5d4a/lib/exporter/export_quran_word_script.rb) et son [conditionnement en ZIP](https://github.com/TarteelAI/quranic-universal-library/blob/9f2087f44492a5951ad4d96c5ef3fd3ad57f5d4a/lib/exporter/downloadable_resources.rb). L’objet JSON est indexé par `surah:ayah:word`. La valeur contient `id`, `surah`, `ayah`, `word`, `location`, `text`. Le premier champ est l’index global de QUL. Les trois composantes numériques sont comparées à la clé et à `location`. Le [tutoriel général](https://qul.tarteel.ai/docs/tutorial-quran-script-end-to-end) décrit également une autre présentation par verset. Ce format et SQLite ne sont pas les entrées retenues ici.

Les contrôles portent sur l’unicité des clés JSON et des identifiants, les textes UTF-8, les 114 sourates, la continuité des positions et des versets, les marqueurs numériques et la présence des références lexicales témoins. Le catalogue ne fournit pas sur cette fiche un nombre de mots à imposer. La continuité seule ne décèle pas une fin de sourate tronquée. L’empreinte du fichier d’origine est donc obligatoire. Après validation, `iter_installed()` restitue des triplets `(location, text, kind)` dans l’ordre numérique. Les types sont `word`, `marker` et `unknown`. La présence d’une lettre arabe et la forme des nombres servent au classement technique. Un symbole inconnu reste disponible pour contrôle.

La fonction `search_key` conserve une vue exacte au niveau 0. Le niveau 1 retire le taṭwīl et les marques vocaliques ordinaires en préservant notamment la hamza et l’alif suscrit. Le niveau 2 élargit la recherche en simplifiant des variantes d’alif et de hamza. Ces projections ne modifient jamais le champ `text`. Une correspondance ne suffit pas pour décider d’un ancrage.

Le ZIP fourni le 9 décembre 2026 contient 83 668 positions, dont 77 432 mots et 6 236 marqueurs numériques. Il couvre 114 sourates et 6 236 versets. Les 3 813 clés lexicales de cette version ont été contrôlées dans ce fichier. Le SHA-256 du ZIP est ef5d389e8e1fcc0babfdc4f5d8c301e5951041c504bf9f7b1932f21ba33d8af2. L’archive reste hors Git, de même que la base enrichie et le reçu d’import. Le contrôle complémentaire de scripts/verify_qul.py compare directement la base locale au JSON décompressé.

## Jonction entre deux quarts

Le champ `lexical_coverage_through` donne le dernier verset dont toutes les clés lexicales sont intégrées. Les 209 versets, soit al-Fātiḥah et 2:1–202, représentent 3 813 mots. Dans cette version, `junction_only` est vide. La jonction العظيم ما utilise les clés consécutives 2:105:25 et 2:106:1, chacune présente une seule fois.

La vérification privée compare toutes les positions dans l’ordre du fichier, vérifie la présence de chaque verset jusqu’à la limite et rejette un mot hors limite qui ne participerait pas à une jonction déclarée. Le compteur `verses` inclut toute référence à un verset, même partielle.

En 2:181, le [tableau KFGQPC Ḥafṣ](https://qul.tarteel.ai/word_texts/188) et le ZIP privé conservent مَا en quatrième position. La table de concordance en ligne consultée le 11 décembre 2026 décale la fin du verset. La jonction سَمِيعٌ عَلِيمٌ est ancrée aux positions 13 et 14.

Le douzième quart s’étend de 2:189:1 à 2:202:8. Le nouveau signe de quart est attaché à 2:203:1. L’index retient le génitif de النَّاسِ en 2:200:12 et la jonction الْحَرَامُ بِالشَّهْرِ en 2:194:2–3. Voir le [détail des ancrages](inventory018.md).
