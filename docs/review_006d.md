# Revue indépendante du complément 0006d

Le 9 décembre 2026, les 25 fiches de ce lot ont été confrontées aux [notices et récapitulatifs d’al-Qāḍī](https://quranpedia.app/books/b57/s3.html), aux [conventions de l’introduction](https://quranpedia.app/books/b57/s1.html) et au [fac-similé de Beyrouth, 1981, fichier 5571](https://turath.io/book/57), p. 17–21 et 25–26. Les positions ont été vérifiées sur les fiches QUL de [2:4](https://qul.tarteel.ai/word_roots/11) à [2:8](https://qul.tarteel.ai/word_roots/15) et de [2:11](https://qul.tarteel.ai/word_roots/18) à [2:25](https://qul.tarteel.ai/word_roots/32). Cette revue par IA reste à soumettre à un spécialiste.

## Contrôles effectués

Le [jeu de régression](../tests/reference_006d.json) comprend 233 requêtes sur 25 fiches. Chaque fiche a un contrôle positif. Les vingt rôles sont représentés. Toutes les requêtes ont retrouvé les listes de variantes attendues dans la base Python/SQLite construite en mémoire avec les fiches en préparation et les clés QUL vérifiées. Les vérifications sémantiques des durées et des renvois ont été effectuées en complément. Un identifiant de variante inchangé ne détecterait pas à lui seul une modification de durée.

| Pages | Contrôle indépendant | Limite ou exclusion |
| --- | --- | --- |
| 25 | En 2:16:5, le groupe des Aṣḥāb associe Ḥamzah, al-Kisāʾī et Khalaf X. Warsh a le taqlīl avec khulf. | Ne pas inclure ʿĀṣim ni restreindre la forme définie au seul arrêt sur les formes indéfinies. |
| 25 | Le second génitif en 2:20:19 complète 2:7:8. Le nom ʿAlī désigne al-Kisāʾī, notamment pour 2:15:6 et 2:19:12. | Ne pas inclure 2:20:4. Ne pas transférer la lecture du Dūrī d’al-Kisāʾī à son autre rôle. |
| 25 | En 2:19:19 et 2:24:13, Ruways rejoint Abū ʿAmr et le Dūrī d’al-Kisāʾī. En 2:20:15, le nom Khalaf coordonné à Ḥamzah donne aussi accès aux deux transmissions du dixième imam. | Rawḥ n’hérite pas de la mention de Ruways. L’imālah de 2:25:31 avec khulf concerne l’arrêt. |
| 26 | Les deux jonctions de 2:11 et 2:13 reviennent à al-Sūsī. Seule la jonction 2:20:17–18 comporte ici la participation de Ruways avec khulf. | La voyelle du qāf de 2:11:2 et 2:13:2 est un autre phénomène. L’assimilation en 2:21:6 est interne au mot. |
| 17–20 | Les deux systèmes de longueurs ont été examinés séparément pour les vingt rôles, sur les quatre fiches de muttaṣil et les deux fiches de munfaṣil. | Ne pas extrapoler les longueurs de liaison aux traitements de la hamzah à l’arrêt. L’application à 2:4:6–7 est déduite dans la plage citée. |
| 19–21 | Warsh admet six couples badal et arrêt occasionnel dans chaque parcours. En 2:8, les deux badal doivent en outre être égaux. Les deux sukūn du mīm en 2:6 sont déduits du khulf de Qālūn. | Le naql de Warsh en 2:8:8 doit rester distinct du renvoi concernant les deux transmissions de Ḥamzah. |

## Durées et renvois

Pour le muttaṣil, Warsh et Ḥamzah ont six temps dans les deux systèmes. Ibn ʿĀmir, al-Kisāʾī et Khalaf X en ont quatre. ʿĀṣim passe de cinq à quatre, les autres de trois à quatre. Pour le munfaṣil, parmi ces derniers, seuls Qālūn et le Dūrī d’Abū ʿAmr ont à la fois le qaṣr et une branche allongée. La cohérence du parcours exige de conserver le même système de part et d’autre. Les fiches décrivent ces contraintes sans calculer une récitation composite.

Le renvoi du second mot de 2:5 remonte au premier, puis à la règle du muttaṣil. La reprise porte sur la durée en liaison. Les deux notices d’arrêt de Ḥamzah restent distinctes. En 2:6:4, la comparaison avec 2:7:7–8 suit l’ordre inverse des deux types de madd dans le second exemple de l’auteur.

**Point de vigilance technique.** Lors de la première comparaison bidirectionnelle, les six couples de 2:4 concordaient littéralement. En 2:8, la valeur longue de `b4-badal-pair` portait le code `madd` et la liste inverse de `b6d-arid-muminin` attendait `ishba`. L’équivalence locale de ces deux libellés a rétabli les six couples. Pour les intégrations, comparer des degrés homogènes et vérifier les six couples dans les deux sens. La substitution automatique du terme générique `madd` par `ishba` dans les autres catégories serait injustifiée.

## Vérification après intégration

Le rejeu du 9 décembre 2026 sur les huit fichiers canoniques a confirmé 392 comparaisons, dont les 233 de ce lot et les huit essais complémentaires des notices directes. Les deux modalités explicites de 2:22:7 sont désormais retrouvées en mode `mentions` pour Khalaf rapporteur de Ḥamzah. Les six couples de 2:4 et les six de 2:8 concordent désormais littéralement dans les deux sens, sans conversion de code à la volée.
