"""Reproducible, offline review files for each of the 20 transmissions in juzʾ 1."""
from collections import defaultdict
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from riyadul_qiraat import __version__
from riyadul_qiraat.__main__ import atomic, tabular
from riyadul_qiraat.carnet import render
from riyadul_qiraat.core import build, number, query, read, require, validate
from scripts.verify_exports import Links


def first_juz(db):
    """Emit the same associations in three formats. No private QUL text is read."""
    require(not db.execute("SELECT 1 FROM quran_words WHERE original IS NOT NULL LIMIT 1").fetchone(),
            "Une base sans texte privé est requise")
    require(not db.execute("SELECT 1 FROM book_passages WHERE local_text IS NOT NULL LIMIT 1").fetchone(),
            "Texte éditorial privé interdit")
    require(db.execute("SELECT count(*) FROM quran_words WHERE surah=1 OR (surah=2 AND ayah<=141)").fetchone()[0] == 2522,
            "Index du premier juzʾ incomplet")
    reg = read("registry/readers.json")
    imams = {r["id"]: r["name_en"] for r in reg["readings"]}
    by_reader = defaultdict(list)
    for r in query(db, limit=None)["associations"]:
        if r["words"] and all(number(w)[:2] <= (2, 141) for w in r["words"]):
            by_reader[r["reader"]].append(r)
    require(set(by_reader) == {r["id"] for r in reg["narrations"]}, "Registre incohérent")
    files = {}
    manifest = {"version": __version__, "edition": "budur-1981", "range": ["1:1", "2:141"],
                "coverage": "partial", "scientifically_validated": False, "readers": []}
    intro = ["# Riyadul Qira’at · Les vingt transmissions du premier juzʾ",
             "Barrau et Aslam · Al-Budūr az-Zāhirah, édition de Beyrouth, 1981 · v"+__version__,
             "Décompressez l’archive. Ouvrez dans le dossier Carnets le fichier HTML du rapporteur voulu. "
             "Son sommaire mène aux fiches par verset. Les numéros des modalités sont ceux du carnet général.",
             "Chaque carnet contient les modalités indexées pour ce rapporteur entre 1:1 et 2:141. "
             "Les règles sans position lexicale et les remarques sans attribution restent dans le carnet général. "
             "Les notes communes peuvent citer d’autres lecteurs. L’absence de fiche ne prouve aucun accord. "
             "Ces synthèses requièrent une relecture scientifique humaine.",
             "Les dossiers CSV et JSONL reprennent les mêmes attributions bilingues, les opérations et les conditions. "
             "Le dernier nombre d’une clé QUL indique le rang du mot. Plusieurs clés sur une ligne forment une seule fiche. "
             "Pour une correction, conserver les identifiants de la modalité et du rapporteur.",
             "| N° | Transmission | Fiches | Modalités |", "| --- | --- | ---: | ---: |"]
    for i, reader in enumerate(reg["narrations"], 1):
        role = reader["id"]
        label = reader["name_en"] + " ʿan " + imams[reader["reading_id"]]
        base = f"{i:02}-{role}"
        rows = by_reader[role]
        ids = {x["variant_id"] for x in rows}
        passages = {x["passage_id"] for x in rows}
        require(len(ids) == len(rows), "Modalité dupliquée pour "+role)
        page = render(db, reader_id=role, through=(2, 141))
        links = Links()
        links.feed(page)
        links.close()
        require(links.anchors <= links.keys and passages <= links.keys and links.entries == len(passages),
                "Liens ou périmètre incohérents pour "+role)
        require(ids == {k for k in links.keys if ".v" in k}, "Sélection HTML incohérente pour "+role)
        files["Carnets/"+base+".html"] = page.encode("utf-8")
        files["JSONL/"+base+".jsonl"] = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True)+"\n"
                                                 for r in rows).encode("utf-8")
        data = [["repères QUL", "lemme", "transmission", "contexte", "arabe", "français", "page", "source",
                 "preuve", "opérations", "conditions JSON", "note commune", "à examiner", "fiche", "modalité",
                 "rapporteur", "renvoi", "validation humaine"]]
        for r in rows:
            data.append([" ".join(r["words"]), r["topic"], label, r["context"], r["ar"], r["fr"], r["page"],
                         r["source_url"], r["kind"], " ".join(r["ops"]), json.dumps(r["facets"], ensure_ascii=False),
                         r["note"], r["issue"], r["passage_id"], r["variant_id"], role, r["ref"], "en attente"])
        files["CSV/"+base+".csv"] = tabular(data).encode("utf-8-sig")
        manifest["readers"].append(dict(id=role, name=label, file_stem=base, passages=len(passages), variants=len(ids)))
        intro.append(f"| {i:02} | {label} | {len(passages)} | {len(ids)} |")
    manifest["associations"] = sum(len(v) for v in by_reader.values())
    files["LISEZ-MOI.md"] = ("\n\n".join(intro[:5])+"\n\n"+"\n".join(intro[5:])+"\n").encode("utf-8")
    files["manifest.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2)+"\n").encode("utf-8")
    files["SHA256SUMS.txt"] = "".join(hashlib.sha256(files[k]).hexdigest()+"  "+k+"\n"
                                       for k in sorted(files)).encode("utf-8")
    return files


def make_archive(files):
    date = tuple(map(int, read("sources/manifest.json")["date"].split("-")))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for name, content in sorted(files.items()):
            archive.writestr(zipfile.ZipInfo(name, (*date, 0, 0, 0)), content, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(out) as archive:
        require(archive.testzip() is None, "Contrôle CRC")
    return out.getvalue()


if __name__ == "__main__":
    db = build()
    try:
        validate(db)
        files = first_juz(db)
        archive = make_archive(files)
        name = f"Riyadul-Qiraat-Juz-01-20-transmissions-v{__version__}.zip"
        atomic(ROOT/"exports"/name, archive)
        print(name, len(files), json.loads(files["manifest.json"])["associations"], hashlib.sha256(archive).hexdigest())
    finally:
        db.close()
