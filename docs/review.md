# Revue indépendante du pilote

Le 9 décembre 2026, une seconde lecture par IA a produit 73 attentes sémantiques avant confrontation avec les fichiers d’extraction. Le jeu ne vaut ni validation humaine ni mesure d’exactitude. Il comprend 10 essais de frontière et 63 essais relatifs aux mots. Les vingt rôles de rapporteurs sont représentés. Une attente peut viser une information que le pilote n’a pas encore structurée.

## Mode d’emploi

1. Dans [le jeu de référence](../tests/reference.json), sélectionner un cas et ouvrir la page indiquée dans le témoin ci-dessous. Le numéro désigne le début ou la page principale de la preuve. Les pages 13–14, 14–15, 17–19, 20–21 et 25–26 contiennent des développements à lire ensemble.
2. Chercher le rôle précis et le premier membre `word`. Pour plusieurs membres, vérifier la même modalité depuis chaque membre de `members`. Deux membres peuvent être discontinus, notamment les deux badal de 2:8. Une transition a un champ `surah_boundary` ordonné et `word` nul. Ne créer aucune clé coranique artificielle.
3. Comparer le sens, le contexte et la portée aux champs `expected_fr` et `forbidden_fr`. Vérifier séparément la présence de l’attribution et l’absence de l’erreur visée. Un résultat vide est à instruire et ne prouve jamais l’exclusion attendue.
4. Noter pour chaque cas la décision, les identifiants concernés, le périmètre et la justification. Distinguer une lacune d’extraction d’une attribution erronée. Les formulations du jeu sont des synthèses de contrôle et ne doivent pas être importées dans les données scientifiques.

## Témoins consultés

- [Conventions d’al-Qāḍī, p. 5–11](https://quranpedia.app/books/b57/s1.html), notamment les termes collectifs, les rôles homonymes et la reprise implicite d’al-Sūsī.
- [Basmalah et début d’Al-Fātiḥah, p. 13–15](https://quranpedia.app/books/b57/s2.html). Le passage en 1 → 2 relève du cas général auquel renvoie la p. 16. Le passage 8 → 9 possède son traitement propre. Une interruption avec reprise à la sourate suivante et une liaison continue ont des conditions différentes.
- [Fin d’Al-Fātiḥah, début d’Al-Baqarah et bilan du premier rubʿ, p. 16–26](https://quranpedia.app/books/b57/s3.html). Les sections récapitulatives sont des preuves locales pour des mots antérieurs. Elles complètent les passages classés dans l’ordre des versets.
- [Clés QUL, première page](https://qul.tarteel.ai/word_roots/1) jusqu’à la [dix-septième](https://qul.tarteel.ai/word_roots/17), consultées séparément. Ces pages confirment les emplacements du pilote. Elles ne constituent pas une vérification d’un export complet.

## Contrôle du témoin et limites

- Le contexte après le verset 1:2 et avant 1:4 favorise 1:3:2 pour le développement sur l’arrêt. L’homographe 1:1:4 peut relever d’une application analogue. Ne pas dupliquer une preuve locale sans qualifier ce lien.
- Les deux occurrences de 1:7:4 et 1:7:7 ont un seul lemme dans le livre. Documenter la portée et l’expansion, sans créer deux citations indépendantes.
- À la page 20, le lemme associé à 2:7:9–10 manque du wāw dans le témoin consulté. La comparaison avec le [fac-similé de l’édition de 1981](https://turath.io/book/57), fichier 5571, index PDF 20, montre la même omission dans l’imprimé. Le commentaire décrit cependant l’assimilation dans cette lettre, attestée par [QUL 2:7:10](https://qul.tarteel.ai/word_roots/14). Conserver l’écart sans l’attribuer personnellement à l’auteur ou au transcripteur.
- Les quatre Kūfiens incluent ʿĀṣim, les trois Aṣḥāb l’excluent. Le nom Khalaf et le nom al-Dūrī nécessitent leur rôle précis. À 2:6, les options de première et seconde hamzah, les frontières du mīm et les conditions du waqf nécessitent des tests distincts. Un ensemble de choix n’autorise pas tous les produits cartésiens.

## Confrontation du lot budur-0004

Lecture visuelle ciblée du [fac-similé 5571](https://turath.io/book/57), pages imprimées 13 à 21, 25 et 26, en complément de la transcription. La collation n’est pas exhaustive. Les identifiants des vingt transmissions ont été confrontés au registre et tous les membres lexicaux du jeu à la liste des 121 positions consultées dans QUL.

Au 9 décembre 2026, 28 attentes concernent 2:5–10. La comparaison porte sur les 19 fiches du premier état du lot, avant compilation et sans test de la base.

| Résultat de lecture | Cas de la grille | Détail |
| --- | --- | --- |
| 21 concordances | 047–055, 057, 060, 062–071 | Cohérence du sens attendu, sous réserve d’une expansion correcte des groupes et compléments. Pour 062, la cible du renvoi doit encore être intégrée et contrôlée. |
| 2 réponses partielles | 056 et 061 | Vérifier aussi l’arrêt après le second mīm en poursuivant jusqu’à la fin du mot suivant. Formaliser les six combinaisons reliant la paire de badal au madd de fin de verset. |
| 5 attentes hors de ce lot | 035, 058, 059, 072 et 073 | Reprendre les récapitulatifs du premier rubʿ, p. 25–26. |

La fiche `b4-muminin` réserve l’ibdāl de Ḥamzah au waqf et ne structure pas pour lui le taḥqīq en liaison. Le complément des autres lecteurs ne doit pas lui attribuer le taḥqīq au waqf. Pour 2:10:8–9, l’interprétation du nom abrégé Khalaf s’appuie sur la proximité de Khallād et le renvoi aux traitements de Ḥamzah, p. 22. Conserver ce raisonnement visible jusqu’à arbitrage humain.

## Seconde confrontation

Les quatre lots ont ensuite été relus en regard des 73 attentes de la grille. Les deux lacunes et les cinq renvois aux inventaires ont été repris. Le sens des 73 réponses a été jugé concordant à la lecture par le réviseur IA, sous réserve de la bonne résolution des collectifs et des compléments. Cela ne mesure ni les omissions hors grille, ni la validité scientifique du corpus. La suite de contrôles mécaniques vérifie séparément les résultats des requêtes. Les ajouts après cette passe sont le maintien de la hamza de Ḥamzah en liaison en 2:3–4, les deux madd lāzim en 2:1 et une correction de français.
