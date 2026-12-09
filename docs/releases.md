# Préparer une publication

Le jalon local et la publication distante sont distincts. Le 9 décembre 2026 le compte GitHub connecté était aslamgrondin. Aucun dépôt du nom recherché n’était visible, ce qui ne suffit pas à établir l’absence de conflit. Le connecteur ne permettait pas de créer le dépôt, gh était absent et le terminal ne résolvait pas github.com. Conserver les fichiers privés hors de Git. Revoir les droits des données et obtenir la décision des responsables sur la licence du code.

Le bundle fourni restaure le dépôt, ses commits et ses tags dans un répertoire neuf avec `git clone riyadul-qiraat-v0.2.1.bundle riyadul-qiraat`. Les commandes d’initialisation ci-dessous concernent uniquement une restauration sans historique depuis le ZIP. Pour un dépôt existant, conserver l’historique.

```powershell
git init -b main
git status --short --branch
git add -- .github .gitignore .gitattributes .env.example AGENTS.md README.md CHANGELOG.md CONTRIBUTING.md CITATION.cff DATA_LICENSES.md LICENSE SECURITY.md pyproject.toml requirements.lock docs registry schemas data/canonical sources/*.json scripts riyadul_qiraat tests state reports examples
git diff --cached --stat
git diff --cached
git commit -m "feat: add traceable Al-Budur pilot and independent checks"
git log --all --stat
git remote -v
gh auth login --web
gh api user --jq .login
gh repo view aslamgrondin/riyadul-qiraat
```

Si le compte est le bon et que l’absence du dépôt est vérifiée, une fois la publication autorisée et l’historique examiné, utiliser le [flux officiel](https://cli.github.com/manual/gh_repo_create).

```powershell
gh repo create aslamgrondin/riyadul-qiraat --public --source=. --remote=origin --description "Open, source-traceable Quranic reading variants (Qira’at) aligned to QUL word locations — co-designed by Barrau and Aslam."
git push -u origin main
# Uniquement après restauration du bundle et vérification des deux tags
git push origin refs/tags/v0.2.0 refs/tags/v0.2.1
```

Si le dépôt distant est créé manuellement et vide, sans remote origin local, utiliser à la place `git remote add origin https://github.com/aslamgrondin/riyadul-qiraat.git` puis vérifier les branches distantes avant tout push. Ne jamais forcer. Si des commits existent déjà, intégrer via une branche et une pull request. Ne taguer v0.2.1 qu’après validation de la reconstruction, des exports et de leur périmètre. Vérifier le manifeste, extraire dans un nouveau dossier et relancer tous les tests. Préparer le bundle avec `git bundle create riyadul-qiraat.bundle --all` puis `git bundle verify riyadul-qiraat.bundle`.

[Git](https://git-scm.com/docs) · [GitHub](https://docs.github.com/) · [Work et Codex](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex) · [Usage](https://help.openai.com/en/articles/20001516-managing-usage-with-gpt-6-astra-in-work-and-codex) · [Resets](https://help.openai.com/en/articles/20001498-how-resets-work-in-codex) · [Projets longs](https://developers.openai.com/blog/run-long-horizon-tasks-with-codex)
