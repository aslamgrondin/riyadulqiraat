# Requêtes et transfert

## JavaScript

Le fichier scripts/pilot.js expose une fonction pure. Son argument associe chaque chemin relatif à sa chaîne UTF-8. La fonction renvoie les fiches, les attributions, les renvois, les index et query. Le petit lanceur Node charge les fichiers depuis le dossier. Les exemples ci-dessous utilisent la syntaxe de PowerShell 7 ou bash.

```sh
node scripts/query.cjs
node scripts/query.cjs test
node scripts/query.cjs '{"word":"1:7:1","reader":"khallad-an-hamza","category":"farsh"}'
node scripts/query.cjs '{"word":"2:6:6","reader":"warsh-an-nafi","category":"hamza.double","any":["tashil.2","ibdal.2"]}'
node scripts/query.cjs '{"word":"2:4:10","context":"wasl","facets":{"khulf":true},"all":["sakt"]}'
node scripts/query.cjs '{"boundary":[8,9],"reader":"hafs-an-asim"}'
node scripts/query.cjs '{"passage":"b4-akhir","reader":"hamza"}'
```

All, any et not s’entendent sur une même variante d’une même occurrence pour un même rôle. Tous les termes de all, au moins un terme de any si renseigné et aucun terme de not. Les facettes demandées se cumulent. Une catégorie inclut ses descendants séparés par un point. La sélection d’un imam retourne ses deux rôles sans fusion. Les symboles d’affichage sont qualifiés par leur système.

Le mode mentions exclut les renvois résolus, les rectifications du supplément et les applications calculées. Le mode references ajoute les renvois et les rectifications. Le mode all inclut aussi les applications déjà encodées. L’attribution par le contexte d’une liste reste distincte. Un résultat vide conserve l’état de couverture. Consulter records pour les treize fiches sans attribution et related_constraints pour les dépendances hors ancrage. Le renvoi vers un passage ne propage pas toutes ses autres règles. Les index d’un seul chapitre peuvent pointer vers une fiche d’un autre chapitre.

## Python et SQLite

```sh
python -m riyadul_qiraat validate
python -m riyadul_qiraat query --word 1:4:1
python -m riyadul_qiraat query --reader hafs-an-asim --book budur-al-qadi --mode mentions
python -m riyadul_qiraat query --category hamza.double --op tahqiq.1 --op tashil.2 --exclude idkhal
python -m riyadul_qiraat query --category sakt --facet khulf=true --op sakt --context wasl
python -m riyadul_qiraat query --boundary 8,9 --reader hafs-an-asim
python -m riyadul_qiraat query --search الآخرة --limit 20 --offset 0
python -m riyadul_qiraat build-db
python -m riyadul_qiraat export --format all --profile public-safe
python -m riyadul_qiraat package --profile public-safe
```

La commande query reconstruit localement la projection à partir des sources, sans serveur. Le code de sortie 2 signale une entrée ou une vérification invalide. Les commandes de génération acceptent --dry-run. Le profil local-full active uniquement les données installées en privé. Le ZIP privé est désactivé.

```sql
SELECT reader, ar, fr, kind, page, source_url
FROM word_associations
WHERE location='1:4:1' AND category='farsh.alif'
ORDER BY reader;
SELECT DISTINCT location, passage_id FROM word_associations
WHERE reader='hafs-an-asim' AND category='farsh.alif';
```

Traiter les clés comme des chaînes, trier leurs trois composantes numériquement. Cacher par version et SHA-256. Pour une comparaison entre ouvrages, conserver un champ de couverture par couple ouvrage et occurrence. Distinguer donnée absente, inventaire achevé sans mention, attribution contraire et différence de périmètre. Aucun deuxième corpus dans cette version.

## Reconstituer la projection fournie

Les commandes suivantes ciblent une base neuve. Elles ne s’appliquent qu’après extraction de l’archive de reprise.

```sh
python scripts/verify_snapshot.py
node scripts/query.cjs export
```

Dans une archive extraite, le contrôle vérifie les empreintes des fichiers, recharge le SQL et le fichier SQLite en mémoire, vérifie les liens et compare les données avec une reconstruction indépendante des projections. Les deux moteurs exécutent les 2 041 comparaisons de référence. L’export JavaScript produit un jeu séparé dans exports/js.

## Contrat 0.3.0 et base de travail 0.2.1

Sur une base 0.2.0, conserver les sources privées et les corrections locales, puis reconstruire la projection dans un nouveau dossier. Le schéma SQLite de cette version utilise **user_version 300**. La création par le script est prévue pour une base vide. Pour reprendre une ancienne feuille de revue, vérifier les identifiants avant son import.

- `associations` contient les modalités applicables. `general_mentions` conserve les lecteurs seulement évoqués. `unattributed_passages` conserve les notices sans modalité dans les requêtes sans filtre de lecteur. Ces trois listes peuvent se rapporter au même passage. Le total de la requête Python compte les associations.
- Un renvoi avec une modalité déduite conserve le lien vers la fiche source. La modalité déduite ne ressort que dans le mode `all`. L’option `mentions` omet les applications et les renvois résolus.
- `source_url` permet de choisir le témoin exact de chaque page. La valeur de repli pointe sur la section numérique. Les noms de lecteurs cités sans opération sont résolus à partir du registre et conservent le contexte indiqué dans la notice.
- En 2:45:5–6, le naql suppose la liaison. La recherche d’un arrêt sur 2:45:5 l’exclut. Un arrêt après liaison, en 2:45:6, le permet. Le champ `requires_join` doit alors être lu avec `waqf_target`.
- `local_combinations` et `combination_members` associent un parcours à ses modalités ordonnées. `combinations.json` présente les mêmes données regroupées par parcours. Une combinaison est locale à son périmètre et à sa transmission. Les listes sont partielles. Ne jamais multiplier l’ensemble des options d’un mot par celles du suivant.

```sh
python -m riyadul_qiraat combinations --reader qalun-an-nafi --scope 2:31:12-13_to_15
python -m riyadul_qiraat query --word 2:33:16 --reader warsh-an-nafi --mode mentions
python -m riyadul_qiraat query --word 2:55:8 --reader susi-an-abu-amr --context wasl --op fath --op tarqiq
node scripts/query.cjs combinations
```

La première requête donne 18 parcours. La deuxième retourne un rappel nominal sans modalité locale. La troisième doit rester vide. Les deux opérations ne forment pas un couple admis dans cette jonction. Le lanceur Node affiche tous les parcours. En JavaScript on peut filtrer la liste retournée par `engine.combinations()` avec `reader` et `scope`.

## Reprise et corrections · version 0.2.2

Le contexte `ibtida` est distinct de `wasl` et de `waqf`. Sur 2:71:18 pour Warsh, `entry=hamzat_wasl` renvoie trois degrés et `entry=lam` le seul qaṣr. Les parcours `2:71:17+18_wasl` et `2:71:18_ibtida` comportent respectivement trois et quatre entrées. Le second exclut le traitement de la jonction précédente.

Le type `editorial_correction` permet de retrouver les modalités dont le libellé repose sur une correction séparée de l’ouvrage. Le champ `facets.correction` conserve les références, le numéro du correctif et l’écart. Dans la feuille de relecture, le lien de preuve conduit au supplément pour les treize attributions corrigées. Le repère de page reste celui du corps de l’ouvrage.

```sh
python -m riyadul_qiraat combinations --reader warsh-an-nafi --scope 2:71:18_ibtida
python -m riyadul_qiraat query --word 2:74:7 --evidence editorial_correction
```

## Liaison en 2:86 et application aux formes préfixées

La requête `python -m riyadul_qiraat combinations --reader warsh-an-nafi --scope 2:86:5+6` renvoie quatre couples. Chacun suppose que le mot 5 et le mot 6 soient reliés. Un arrêt sur le mot 6 préserve la jonction réalisée. Un arrêt sur le mot 5 l’empêche. Les requêtes sur `b11c-dunya-badal` utilisent `requires_join` et `waqf_target` pour filtrer ces cas. Les entrées autonomes d’imālah du mot 5 restent consultables séparément.

Les rattachements de `b11a-biaydihim` et `b11d-kafirin-li` à un lemme cité sans préfixe sont marqués `general_rule_application`. Pour les exclure, limiter la recherche à `mentions` ou à `references`. L’indexation des lemmes de l’inventaire respecte le contexte grammatical. Ainsi النارِ en 2:81:10 est distingué de النارُ en 2:80:4.

## Comparer deux transmissions sur un mot

La commande `compare` et la fonction JavaScript `engine.compare(options)` comparent les opérations ordonnées d’une même fiche. Utiliser deux identifiants de transmissions distinctes. Le premier est `reader` et le second `against`, qui vaut `hafs-an-asim` par défaut. Choisir un mot QUL et un contexte précis parmi `wasl`, `waqf` et `ibtida`. Les filtres `passage`, `category` et `mode` sont facultatifs. Les filtres qui supprimeraient une partie des opérations ne sont pas acceptés.

```sh
python -m riyadul_qiraat compare --word 2:93:17 --reader ruways-an-yaqub --context wasl
python -m riyadul_qiraat compare --word 2:93:17 --reader ruways-an-yaqub --context waqf
node scripts/query.cjs compare '{"word":"2:93:22","reader":"duri-an-abu-amr","against":"susi-an-abu-amr","context":"wasl"}'
```

| Valeur de `comparison` | Interprétation limitée à la fiche | Exemple |
| --- | --- | --- |
| `different_ops` | Aucune séquence d’opérations en commun | 2:93:17, Ruways et Ḥafṣ en liaison |
| `same_ops` | Mêmes ensembles de séquences | Même mot et mêmes rapporteurs à l’arrêt |
| `overlapping_ops` | Une partie des choix est commune | 2:93:22, ad-Dūrī d’après Abū ʿAmr et as-Sūsī ont le sukūn. Le premier a aussi l’ikhtilās. |
| `insufficient_evidence` | Au moins un côté sans modalité dans cette fiche | 2:96:23, seul Warsh est nommé pour le tarqīq |

Les listes `left` et `right` contiennent les identifiants, les textes bilingues, les opérations, les facettes et la provenance. Consulter les facettes avant de conclure sur une longueur ou une condition. Deux opérations du même type peuvent avoir des précisions différentes. Les codes décrivent seulement les opérations indexées. Ils ne valident ni la réalisation intégrale d’un mot, ni un parcours de récitation. Une liste `items` vide ne signifie aucun accord. La clé `coverage_status` permet de distinguer un mot extérieur au pilote d’un mot repéré. Interroger `query` pour les rappels généraux et les repères sans attribution. L’exemple couvre Al-Budūr, édition de Beyrouth, 1981.

## Limite entre quarts

Le [contrôle QUL](qul.md) conserve une seule fois la clé 2:106:1, désormais incluse dans les 148 versets entièrement indexés. Conserver cette dernière lors du chargement des fiches de 2:105. L’entrée `b12d-azim` suppose la liaison, tandis que le repère `b12c-rub-end` est indépendant des transmissions.

## Combinaisons de Warsh

La commande `combinations` associe chaque possibilité à une seule variante. On peut interroger le premier ou le second repère en liaison. Si on sélectionne l’arrêt, seul le second mot retourne le couple. Pour l’arrêt sur le premier, consulter sa fiche propre.

| Portée | Passage | Couples, dans l’ordre de lecture |
| --- | --- | --- |
| 2:106:4+18 | `b13a-badal-lin` | Badal et līn en temps, 2/4, 4/4, 6/4, 6/6 |
| 2:114:24+28 | `b13c-dunya-badal` | Fatḥ et badal de 2 ou 6 temps, taqlīl et badal de 4 ou 6 temps |

Les champs `badal_harakat` et `lin_harakat` distinguent les deux durées même quand elles sont égales. Les champs `method` et `harakat` identifient le second type de couple. Ces contraintes locales ne suffisent pas à déterminer tous les choix d’une récitation complète.

## Premiers exports par transmission

`python scripts/export_readers.py` construit `exports/Riyadul-Qiraat-Juz-01-20-transmissions-v0.2.3.zip` à partir du profil de diffusion. Le profil privé est rejeté. Les 20 carnets HTML, les 20 tableaux CSV et les 20 fichiers JSONL sont associés dans `manifest.json` par `file_stem`. Le champ `reader` désigne une transmission précise. Les expressions des fiches et les notes restent communes, même quand d’autres lecteurs y figurent.

Le filtre exige au moins une position lexicale et retient les fiches dont tous les mots se situent dans le premier juzʾ. Les 157 attributions sans clé lexicale restent accessibles dans la base générale. Aucun des 5 040 couples modalité–rapporteur n’est dupliqué. Le nombre de modalités varie selon le rapporteur. Il ne mesure pas un écart par rapport à Ḥafṣ. Les CSV utilisent une virgule et l’encodage UTF-8 avec marqueur initial. La colonne des conditions contient du JSON. Les scripts ne lisent pas le texte coranique privé pour ces carnets.

## Choix liés dans le huitième quart

| Portée de `combinations` | Transmission | Possibilités |
| --- | --- | ---: |
| `2:125:11_waqf` | Warsh | 2 |
| `2:136:2+16+17+18+20+21` | Warsh | 4 |
| `2:140:13+14_waqf` | Khalaf d’après Ḥamzah | 5 |
| `2:140:13+14_waqf` | Khallād | 3 |

Pour l’arrêt sur le dernier mot de قُلْ ءَأَنْتُمْ, préciser le contexte d’entrée. La première commande renvoie les cinq possibilités de Khalaf après liaison et la seconde les deux possibilités du mot isolé. Le filtre sur `2:140:13` à l’arrêt exclut les deux séries.

```sh
python -m riyadul_qiraat query --word 2:140:14 --reader khalaf-an-hamza --context waqf --facet entry=joined
python -m riyadul_qiraat query --word 2:140:14 --reader khalaf-an-hamza --context waqf --facet entry=isolated
```

En 2:136, `badal_targets` identifie quatre mots, `dhat_ya_targets` les deux autres. `allowed_arid` décrit les durées finales compatibles à l’arrêt sur النبيون, d’après la p. 22. `arid_basis.derived` permet de distinguer cette application des quatre couples cités p. 40.

## Export par intervalle et contrôle du neuvième quart

```sh
python scripts/export_readers.py --start 2:142 --end 2:157
python -m riyadul_qiraat query --word 2:142:8 --reader rawh-an-yaqub --context wasl
python -m riyadul_qiraat query --word 2:157:7 --reader khalaf-an-hamza --context waqf
```

Les bornes indiquent les sourates et versets, sans rang du mot. L’export repose sur la base de diffusion. Il vérifie l’index de l’intervalle et exige au moins une fiche attribuée à chaque transmission pour constituer les vingt carnets. Le classement conserve les identifiants du carnet général. L’archive réunit les copies HTML, CSV et JSONL, un index de lecture, un manifeste et les empreintes des fichiers. Les limites de la sélection et la validation scientifique en attente figurent dans `manifest.json`.

En 2:154:10, interroger séparément `b15c-bal-hamza` pour la jonction et `b15c-ahya-waqf` pour la finale. Le moteur ne forme aucun produit de ces choix. Les [applications de la règle de شَيْءٍ](budur-0015e.md) conservent les mêmes opérations pour les deux mots et le préfixe de 2:155:2 dans `facets.prefix`.

## Dixième quart · Requêtes de contrôle

```sh
python scripts/export_readers.py --start 2:158 --end 2:176
python -m riyadul_qiraat query --word 2:165:18 --reader susi-an-abu-amr --context wasl
```

Les quatre couples de Warsh entre آباؤهم et شيئًا en 2:170 sont conservés sans produit supplémentaire. L’inventaire de يَرَى en 2:165 distingue la liaison et l’arrêt. La limite du quart provient de la transition vers 2:177.

## Onzième quart · Requêtes de contrôle

```sh
python scripts/export_readers.py --start 2:177 --end 2:188
python -m riyadul_qiraat query --word 2:186:9 --reader qalun-an-nafi --context wasl --passage b17c-qalun-six
```

En 2:184, Yaʿqūb suit la lecture en tāʾ de تَطَوَّعَ. En 2:158 il suit la lecture en yāʾ. Les quatre et six combinaisons de Warsh en 2:177–178, les six de Qālūn en 2:186, les choix sur أُخَرَ et الْبَأْسَاءِ et les deux avis sur شَهْرُ رَمَضَانَ sont conservés par contexte.

## Migration du contrat de données 0.3.0 vers 0.3.1

Le schéma de passage et le registre des catégories ajoutent `imala.khaf`. Cette catégorie décrit خاف en 2:182:2 et conserve le parent `imala`. Les fiches 0.3.0 restent lisibles. Un validateur qui fige les catégories doit charger ensemble [le schéma](../schemas/passage.schema.json) et [le registre](../registry/ontology.json) avant de lire le lot 0017. Aucun identifiant antérieur ne change.

Les données canoniques restent en JSONL. La structure SQL reste en `user_version 300`. Recréer les projections dans un dossier de travail à partir de cette version avec `python -m riyadul_qiraat export --profile public-safe --format all`, puis contrôler les résultats avec `python scripts/verify_snapshot.py`. Les revues et l’archive QUL privée restent séparées.

Le contrôle des inventaires admet un préfixe de contexte sur une opération, par exemple `wasl:imala`. L’absence de préfixe conserve la portée de la ligne. Les deux avis de lecture sur شهر رمضان sont identifiés par des portées distinctes. Le rawm leur est commun et ne doit être compté qu’une fois lorsqu’on dénombre les réalisations phonétiques.

## Douzième quart · Requêtes de contrôle

```sh
python scripts/export_readers.py --start 2:189 --end 2:202
python -m riyadul_qiraat query --word 2:200:10 --reader warsh-an-nafi --context wasl --passage b18b-badal-dhikra
```

En 2:200, Warsh a cinq combinaisons entre آباءكم et ذكرًا. Le tawassuṭ du badal impose le tafkhīm du rāʾ. Les liaisons de الدنيا avec الآخرة en 2:200 et 2:201 sont traitées séparément, avec quatre couples déduits pour chacune.
