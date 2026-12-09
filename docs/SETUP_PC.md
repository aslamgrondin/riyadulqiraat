# Installation hors ligne

Prévoir un dossier neuf, par exemple `$HOME\Documents\riyadul-qiraat`. Conserver tout dépôt existant et travailler dans un dossier distinct en cas de doute. Une centaine de Mo disponibles suffit normalement au pilote avant corpus privé. L’espace nécessaire aux éditions intégrales dépendra des fichiers obtenus.

Le diagnostic initial a identifié Windows 10.0.26300, Git 2.56.0.windows.4, Python 3.12.16 avec SQLite 3.53.1 dans l’environnement de travail, et Node 24.22.3. Le raccourci Python du système ne répondait pas. Les commandes suivantes utilisent une installation accessible dans le terminal. Les composants internes de l’application ne sont pas un prérequis.

- [Python](https://www.python.org/downloads/) 3.12 ou 3.13 avec sqlite3 et venv pour la reconstruction.
- [Git](https://git-scm.com/downloads) pour l’historique. [GitHub CLI](https://cli.github.com/) facultatif, seulement pour publier.
- [Node.js](https://nodejs.org/) 22 ou 24 pour le moteur JavaScript portable. Aucune installation npm ou pip. Aucun OCR, serveur, conteneur ni service payant.

## Windows PowerShell

Extraire le ZIP puis ouvrir PowerShell dans le dossier contenant README.md. `py -3.12` peut remplacer `python` si nécessaire.

```powershell
git --version
python --version
node --version
node scripts/query.cjs test
.\scripts\bootstrap.ps1
.\.venv\Scripts\python.exe -m riyadul_qiraat resume
.\.venv\Scripts\python.exe -m riyadul_qiraat query --word 1:4:1 --reader hafs-an-asim
```

Si le système bloque le script PowerShell, exécuter les lignes ci-dessous directement sans modifier la politique du poste.

```powershell
python -m venv --without-pip .venv
.\.venv\Scripts\python.exe -m riyadul_qiraat doctor
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe -m riyadul_qiraat validate
```

## Linux et macOS

```sh
sh scripts/bootstrap.sh
.venv/bin/python -m riyadul_qiraat status
.venv/bin/python -m riyadul_qiraat export --format all --profile public-safe
```

L’import du texte reste facultatif pour le pilote. Voir [QUL](qul.md). Le sous-dossier privé est exclu des paquets publics. Les tests utilisent des entrées synthétiques pour la partie QUL complète. L’archive fournie le 9 décembre 2026 a également été contrôlée en local. Après import et construction de la base privée, la commande `python scripts/verify_qul.py` permet de refaire le contrôle.

## Contrôle du transfert

Après extraction du ZIP de reprise et avant modification des données, lancer `python scripts/verify_snapshot.py` depuis la racine. Cette vérification porte sur les fichiers du transfert. La reconstruction régénère une archive avec ses propres empreintes. Dans un dépôt Git, le script vérifie les sources et reconstruit la base en mémoire.
