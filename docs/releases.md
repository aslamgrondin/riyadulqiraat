# Reconstruire et publier une version

Le [dépôt public](https://github.com/aslamgrondin/riyadulqiraat) existe depuis la v0.2.1. La branche de référence est `main`. Les sept premiers commits de la copie de travail ont été transférés par dossiers. La première publication et la copie locale ont donc deux historiques distincts. Le fichier `.bundle` restaure les commits locaux. Le commit de `BUILD.json` correspond au dépôt ayant servi à construire le ZIP.

## Depuis GitHub

```sh
git clone https://github.com/aslamgrondin/riyadulqiraat.git
cd riyadulqiraat
git switch -c preparation-lot-suivant
python scripts/verify_snapshot.py
python -m riyadul_qiraat resume
```

Pour poursuivre depuis le bundle, utiliser un autre dossier vide et vérifier les empreintes de la version avant la restauration.

```sh
git clone riyadul-qiraat-v0.2.3.bundle copie-locale
cd copie-locale
git bundle verify ../riyadul-qiraat-v0.2.3.bundle
git status --short --branch
```

## Avant chaque diffusion

1. Contrôler les droits, les différences de fichiers et l’historique à partager. Conserver les sources privées et les journaux de préparation hors de Git.
2. Tester les deux moteurs, le profil public, les liens du carnet et le paquet décompressé dans un dossier vide.
3. Reporter les seuls fichiers vérifiés sur une branche fondée sur le dernier état public. Passer par une demande de fusion. Ne pas forcer une réécriture de branche ou de tag.
4. Vérifier les contrôles GitHub, le contenu de la branche principale, les empreintes et le tag avant la publication. Préciser la couverture réelle et les limites de validation.

```sh
python -m unittest discover -s tests
node scripts/query.cjs test
python -m riyadul_qiraat validate
python -m riyadul_qiraat export --format all --profile public-safe
node scripts/query.cjs export
python scripts/verify_exports.py
python scripts/export_readers.py
python -m riyadul_qiraat package --profile public-safe
```
