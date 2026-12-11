# Relecture et corrections

Comparer les deux contextes de lecture et les deux rôles homonymes dans le [jeu de référence](../tests/reference.json). Inscrire les propositions sur une copie de review.csv exportée en UTF-8. Les cellules qui risquent d’être interprétées comme des formules reçoivent une apostrophe dans les CSV. Les originaux JSONL sont conservés sans transformation.

```sh
python -m riyadul_qiraat import-review --source corrections.csv --dry-run
python -m riyadul_qiraat import-review --source corrections.csv
```

Le script met les propositions en attente sous sources/private/review, indexées par SHA-256 du CSV. Rejouer le même fichier n’applique rien deux fois. Il ne modifie aucune attribution. Une validation exige la décision explicite d’une personne compétente, son accord pour l’identification, la date et les limites précises de son contrôle. Conserver la version précédente, le motif et les liens aux preuves. Traiter les divergences au lieu d’écraser une lecture concurrente.


L’édition 0.2.2 contient une version de lecture, exports/public-safe/Carnet-de-relecture.html, et une feuille review.csv de 3 044 lignes de données. Le carnet inclut aussi les onze fiches sans attribution. Pour signaler une remarque sur l’une de ces fiches, indiquer son identifiant et la page imprimée dans un ticket de revue. Les jeux supplémentaires sont décrits dans [la revue des notices](review_006.md) et [celle des inventaires](review_006d.md).
