# Revue indépendante · Al-Baqarah 2:11–25

Le [jeu de référence](../tests/reference_006.json) rassemble 52 contrôles de sens et de portée, fixés avant lecture des lots 0006a, 0006b et 0006c. Il porte sur les notices directes du premier quart, jusqu’au repère de fin. Les rubriques récapitulatives sur l’imālah et l’idghām demandent une passe séparée. Les vérifications sont réalisées par IA. Aucun contrôle humain ou score global d’exactitude ne s’en déduit.

## Sources et ancrages

- [Al-Budūr, édition de Beyrouth, 1981, p. 21–25](https://quranpedia.app/books/b57/s3.html). La lecture inclut les explications qui chevauchent les pages et les antécédents des renvois.
- [Fac-similé Turāth, fichier 5571](https://turath.io/book/57), pages 21 à 25. Contrôle visuel ciblé, sans prétendre à une collation caractère par caractère.
- [QUL, racines de 2:11](https://qul.tarteel.ai/word_roots/18) jusqu’à [2:25](https://qul.tarteel.ai/word_roots/32), quinze pages consultées, 239 emplacements distincts. Chaque membre du jeu de contrôle correspond à une position lue. Le texte coranique complet ne figure pas dans le jeu.

Les numéros de cas ci-dessous sont les trois derniers chiffres des identifiants. `members` désigne la jonction à tester depuis chacun des mots. Le champ `context` distingue liaison, arrêt et propriété commune. L’arrêt sur une expression composée porte sur son dernier mot. Le cas 052 vérifie un repère de structure, sans rôle assigné. Une réponse vide à cette requête ne prouve pas que le repère a bien été enregistré.

## Points de vigilance

| Cas | Preuve et portée |
| --- | --- |
| 001–010 | Les deux emplois de 2:11:2 et 2:13:2 sont visés. La paire de hamzahs se trouve en 2:13:12–13. Le second homographe de 2:13:16 ne participe pas à cette paire. La réalisation de la première hamzah en liaison est distincte du traitement à l’arrêt. |
| 011–019 | Le renvoi de 2:14:8–9 reprend les règles de 2:10:8–9. En 2:15:2, deux analyses aboutissent à la même réalisation. Les cinq analyses donnent quatre résultats pratiques. |
| 020–025 | Le livre traite 2:18:6 avant 2:17:17. Classer les occurrences par clé numérique indépendamment de l’ordre des paragraphes. La hamzah de 2:17:7 est interne. Celle de 2:20:6 est finale. |
| 026–030 | L’ordre des notices situe le hāʾ en 2:19:5 et distingue trois frontières successives en 2:19:6–9. Vérifier la jonction du milieu et les deux rôles de Khalaf. |
| 031–040 | Les formes au nominatif et à l’accusatif illustrent d’autres contextes que le génitif de 2:20:24. En 2:21:1, QUL réunit l’appel et le mot qui suit en une seule clé. |
| 041–047 | En 2:22:7, la négation de la présence du badal chez Warsh n’exclut pas les autres causes d’allongement. Le renvoi de 2:23:14 porte sur Ḥamzah uniquement. |
| 048–052 | À l’arrêt sur 2:25:12, les deux transmetteurs de Ḥamzah ont deux options. La fin du rubʿ en 2:25:34 renseigne la structure de l’ouvrage. |

## Confrontation technique

Les 52 attentes de sens ont été comparées aux notices des lots 0006a, 0006b et 0006c. Les champs `checks` et `probes` ont été ajoutés ensuite pour rejouer la comparaison par identifiants. Le premier test a utilisé le moteur Python/SQLite du dépôt en mémoire avec les fichiers de préparation et les positions vérifiées dans QUL, sans modifier la base canonique.

- Les 76 recherches ciblées de `checks` ont retrouvé les listes de variantes attendues. Plusieurs recherches portent sur le même cas parce que les deux membres ou les deux contextes sont contrôlés séparément. Le marqueur de fin a également été retrouvé dans `anchor_members`.
- Sept essais complémentaires sur huit ont réussi au premier passage. La recherche de 2:22:7 pour Khalaf rapporteur de Ḥamzah en mode `mentions` omettait les deux modalités de la notice locale parce que le rapprochement avec 2:17:7 primait sur la mention explicite. Le test `review-006-probe-bina-explicit` conserve les deux modalités attendues. L’explication de 2:23:14, elle, est effectivement reprise par renvoi.
- Le passage sur la paire de hamzahs p. 21 renvoie aussi à la discussion du muttaṣil p. 17–19. Ce lien demeure en note. Les seules durées du munfaṣil ne suffisent pas à résoudre ce renvoi.

### Rejouer après intégration

À partir de la racine du dépôt, exécuter ce code avec Python. Les lots doivent être intégrés et les clés du pilote disponibles. Le test échoue si une modalité attendue manque ou si une modalité supplémentaire apparaît. Toute évolution des listes doit faire l’objet d’un arbitrage documenté.

```python
from riyadul_qiraat import core

db = core.build()
suite = core.read("tests/reference_006.json")
for group in ("checks", "probes"):
    errors = []
    for case in suite[group]:
        params = {k: v for k, v in case.items() if k not in ("test", "expected")}
        rows = core.query(db, **params)["associations"]
        actual = [row["variant_id"] for row in rows]
        if actual != case["expected"]:
            errors.append((case["test"], actual, case["expected"]))
    if errors:
        raise ValueError(errors)
    print(group, len(suite[group]))
marker = db.execute(
    "SELECT COUNT(*) FROM anchor_members WHERE anchor_id=? AND location=?",
    ("b6c-rub-end", "2:25:34"),
).fetchone()[0]
if marker != 1:
    raise ValueError("Fin du premier quart absente ou répétée")
```


## Résolution des écarts

La vérification du 9 décembre a confirmé les 76 comparaisons et les huit contrôles supplémentaires. Les deux modalités nommées en 2:22:7 sont accessibles en mode mentions, même lorsque la notice compare avec un passage antérieur. Le renvoi de 2:23:14 reste filtré en mode mentions. Les inventaires complémentaires font l’objet de [leur propre revue](review_006d.md).
