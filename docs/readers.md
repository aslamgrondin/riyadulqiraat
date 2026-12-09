# Lecteurs, transmissions et symboles

## Comment lire le registre

Dans [readers.json](../registry/readers.json), 28 personnes occupent 30 rôles. Chaque entrée de `readings` désigne la lecture d’un imam. Chaque entrée de `narrations` lie un transmetteur à une lecture par `reading_id`. L’ordre des rapporteurs est celui de la présentation d’al-Qāḍī. Il n’implique aucune préférence. La préposition عن dans le nom qualifié désigne la transmission, sans garantir une rencontre directe.

| Imam | Premier transmetteur | Second transmetteur | Système d’affichage |
| --- | --- | --- | --- |
| نافع | قالون | ورش | الشاطبية |
| ابن كثير | البزي | قنبل | الشاطبية |
| أبو عمرو | الدوري | السوسي | الشاطبية |
| ابن عامر | هشام | ابن ذكوان | الشاطبية |
| عاصم | شعبة | حفص | الشاطبية |
| حمزة | خلف | خلاد | الشاطبية |
| الكسائي | أبو الحارث | الدوري | الشاطبية |
| أبو جعفر | ابن وردان | ابن جماز | الدرة |
| يعقوب | رويس | روح | الدرة |
| خلف العاشر | إسحاق | إدريس | الدرة |

Les noms vocalisés et les translittérations sont des aides éditoriales. Les alias comprennent des formes abrégées, des kunyas et des variantes grammaticales. Une recherche par nom renvoie des candidats. Par exemple, أبو الحارث peut désigner le transmetteur d’al-Kisāʾī ou apparaître dans la biographie d’Ibn Wardān. Éviter de déduire une attribution d’une simple correspondance.

### Deux cas à contrôler

- `person-khalaf` relie `khalaf-an-hamza` et `khalaf-al-ashir`. La mention explicite de la transmission d’après Ḥamzah renvoie au premier rôle. Les formulations précisant le choix propre de Khalaf renvoient au second. L’auteur peut omettre cette dernière précision lorsque les deux lectures concordent. Vérifier la syntaxe et les conventions avant de conclure.
- `person-duri` relie `duri-an-abu-amr` et `duri-an-kisai`. Quand al-Qāḍī coordonne al-Dūrī au lecteur de Baṣra dans son exemple sur l’imālah, le rôle ajouté est celui d’al-Kisāʾī. Dans son exemple sur l’idghām, la restriction à une transmission d’Abū ʿAmr vise al-Dūrī d’après Abū ʿAmr. La graphie courte ne décide donc jamais seule.

### Voies et limites

Les 21 entrées de `transmission_paths` indexent les voies abrégées de l’introduction, dont deux pour Idrīs. Le champ `via_ar` suit l’ordre allant du transmetteur de la voie vers le rāwī. Un tableau vide signifie qu’aucun intermédiaire supplémentaire n’est encodé. Les chaînes complètes et les compatibilités entre options de récitation restent à établir. Une voie recensée dans le registre ne permet pas de lui attribuer automatiquement une variante.

## Provenance

Le relevé s’appuie sur la [transcription numérique d’Al-Budūr](https://quranpedia.app/books/b57/s1.html) de ʿAbd al-Fattāḥ al-Qāḍī, tome 1. La [notice](https://quranpedia.app/books/b57/index.html) donne Dār al-Kitāb al-ʿArabī, Beyrouth, 1ʳᵉ édition, 1401 H / 1981. Les pages sont celles indiquées par le témoin numérique. Les fac-similés de cette édition n’ont pas été collationnés pour ce registre.

| Pages | Repère | Ce que le registre en tire |
| --- | --- | --- |
| 7–8 | القراء | Les dix lectures et leurs titulaires |
| 8–9 | الرواة | Les vingt rôles et les deux personnes qui cumulent des rôles |
| 9–10 | الطرق | Les voies résumées par l’auteur |
| 10–11 | Définitions et مصطلح الكتاب | Niveaux de transmission et ambiguïtés contextuelles |

## Symboles individuels

[reader_symbols.json](../registry/reader_symbols.json) fournit une couche d’affichage facultative. Chaque symbole s’interprète avec son système. Par exemple, ض désigne Khalaf d’après Ḥamzah dans la Shāṭibiyyah et Isḥāq d’après Khalaf dans la Durrah. La paire `(scheme, symbol)` est unique. Une application peut remplacer ce fichier en conservant les identifiants de rôle. Les lettres ne constituent aucune preuve que l’auteur d’Al-Budūr ait employé un symbole à un endroit donné.

Les correspondances ont été consultées le 9 décembre 2026 dans [le tableau individuel de la Shāṭibiyyah](https://alshatibiyyah.com/symbols) et dans [l’étude comparative publiée par l’université de Taibah](https://www.taibahu.edu.sa/sites/default/files/2025-07/iss38paper%20%2899%29-3.pdf#page=16), rubrique consacrée aux symboles de la Durrah. Pour cette dernière, les attributions ط à Ruways et ي à Rawḥ suivent le tableau de la Durrah et l’ordre de ses rapporteurs. Ces références auxiliaires servent uniquement à l’affichage. Les groupes d’al-Qāḍī relèvent des conventions du livre.

**Relecture attendue.** Vérifier les noms et voies sur le volume imprimé, confirmer les libellés, puis consigner la personne, la date et le périmètre de la revue. Les tests de cohérence ne constituent pas une validation scientifique.
