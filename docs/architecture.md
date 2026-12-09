# Architecture et dictionnaire

Le fichier JSONL de chaque lot est canonique. Le schéma de fiche figure dans schemas/passage.schema.json. Les références s’appuient sur les registres et le manifeste versionné. schemas/schema.sql contient la projection relationnelle. Les clés des assertions et des ancrages reprennent ici celle de la fiche. Une fiche représente une unité d’analyse du projet, et plusieurs unités peuvent citer le même paragraphe. Les modalités d’une fiche sont ordonnées. Leur identifiant est constitué de la fiche, de .v puis de leur rang initial. Ajouter en fin de liste sans renuméroter. Toute scission ou fusion exige une table d’équivalence avant migration.

| Élément | Sens |
| --- | --- |
| id, section, page, locator | Identifiant permanent, chapitre web, début dans l’imprimé et repère de lecture |
| kind, words, boundary | Type et membres ordonnés. Une frontière de sourates ne crée pas de mot fictif |
| variants | Modalités du phénomène. Une liste vide appelle la consultation de ref ou issue |
| ar, fr | Résultats reformulés, distincts des citations |
| mentions | Paires de libellé et rôle. Les reprises et expansions contiennent aussi des libellés de résolution. La position textuelle non vérifiée reste nulle |
| context | wasl, waqf, both pour liaison et arrêt, ibtida ou transition |
| ops, facets | Suite ordonnée d’opérations et propriétés locales, dont khulf, système de longueurs et conditions |
| ref | Cible vérifiée du rappel, limitée au phénomène décrit |
| allowed_arid | Degrés autorisés avec le degré du badal dans le cas étudié |
| issue | Problème à soumettre au spécialiste |

La table variant_attributions lie une variante, une transmission et une mention résolue. La vue word_associations multiplie les lignes par membre pour permettre la recherche depuis les deux termes. Compter les attributions dans variant_attributions pour éviter les doubles comptes. NULL signifie inconnu. Une absence d’ancrage, une absence de traitement et une absence de mention après inventaire constituent trois états distincts.

L’édition, le référentiel d’imams et le périmètre de transmission sont fixés pour ce pilote. L’arbre par préfixe fournit un premier niveau de classement. Les chemins complets, le graphe à plusieurs parents, les contraintes globales de taḥrīrāt et le moteur général d’applications restent à construire. Un passage PostgreSQL ultérieur peut conserver les clés textuelles et employer JSONB pour les facettes, après vérification croisée de chaque vue.
