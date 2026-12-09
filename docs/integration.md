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

Le mode mentions exclut les renvois résolus, les rectifications du supplément et les applications calculées. Le mode references ajoute les renvois et les rectifications. Le mode all inclut aussi les applications déjà encodées. L’attribution par le contexte d’une liste reste distincte. Un résultat vide conserve l’état de couverture. Consulter records pour les onze fiches sans attribution et related_constraints pour les dépendances hors ancrage. Le renvoi vers un passage ne propage pas toutes ses autres règles. Les index d’un seul chapitre peuvent pointer vers une fiche d’un autre chapitre.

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

Dans une archive extraite, le contrôle vérifie les empreintes des fichiers, recharge le SQL et le fichier SQLite en mémoire, vérifie les liens et compare les données avec une reconstruction indépendante des projections. Les deux moteurs exécutent les 1 110 comparaisons de référence. L’export JavaScript produit un jeu séparé dans exports/js.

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
