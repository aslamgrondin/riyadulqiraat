"""Reproducible, offline review files for all 20 transmissions over a verse range."""
import argparse
from collections import defaultdict
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from riyadul_qiraat import __version__
from riyadul_qiraat.__main__ import atomic, tabular
from riyadul_qiraat.carnet import FIRST_JUZ, check_interval, in_interval, render, verse_label
from riyadul_qiraat.core import build, number, query, read, require, validate
from scripts.verify_exports import Links


def first_juz(db):
    return selection(db)


def selection(db, start=FIRST_JUZ[0], end=FIRST_JUZ[1]):
    """Emit the same associations in three formats. No private QUL text is read."""
    require(not db.execute("SELECT 1 FROM quran_words WHERE original IS NOT NULL LIMIT 1").fetchone(),
            "Une base sans texte privé est requise")
    require(not db.execute("SELECT 1 FROM book_passages WHERE local_text IS NOT NULL LIMIT 1").fetchone(),
            "Texte éditorial privé interdit")
    check_interval(db, start, end)
    left, right = verse_label(start), verse_label(end)
    scope = "du premier juzʾ" if (start, end) == FIRST_JUZ else f"de {left} à {right}"
    reg = read("registry/readers.json")
    imams = {r["id"]: r["name_en"] for r in reg["readings"]}
    by_reader = defaultdict(list)
    for r in query(db, limit=None)["associations"]:
        if in_interval(r["words"], start, end):
            by_reader[r["reader"]].append(r)
    roles = {r["id"] for r in reg["narrations"]}
    require(len(roles) == 20 and set(by_reader) <= roles, "Registre incohérent")
    require(len(by_reader) == len(roles), f"Plage non exportable de {left} à {right}. "
            f"L’archive exige au moins une fiche par transmission ({len(by_reader)}/20 dans cette plage).")
    files = {}
    manifest = {"version": __version__, "edition": "budur-1981", "range": [left, right],
                "coverage": "partial", "scientifically_validated": False, "readers": []}
    intro = [f"# Riyadul Qira’at · Les vingt transmissions {scope}",
             "Barrau et Aslam · Al-Budūr az-Zāhirah, édition de Beyrouth, 1981 · v"+__version__,
             "Décompressez l’archive. Ouvrez dans le dossier Carnets le fichier HTML du rapporteur voulu. "
             "Son sommaire mène aux fiches par verset. Les numéros des modalités sont ceux du carnet général.",
             f"Chaque carnet contient les modalités indexées pour ce rapporteur entre {left} et {right}. "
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
        page = render(db, reader_id=role, start=start, through=end)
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


def verse(value):
    if not re.fullmatch(r"[1-9][0-9]{0,2}:[1-9][0-9]{0,2}", value):
        raise argparse.ArgumentTypeError("Utilisez le format sourate:verset, par exemple 2:142")
    return number(value)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Exporter les vingt transmissions du premier juzʾ ou d’une plage de versets.")
    parser.add_argument("--start", type=verse, metavar="S:V", help="Premier verset inclus")
    parser.add_argument("--end", type=verse, metavar="S:V", help="Dernier verset inclus")
    args = parser.parse_args(argv)
    if (args.start is None) != (args.end is None):
        parser.error("Indiquez --start et --end ensemble ou omettez les deux pour le premier juzʾ")
    start, end = FIRST_JUZ if args.start is None else (args.start, args.end)
    db = build()
    try:
        validate(db)
        try:
            files = selection(db, start, end)
        except ValueError as exc:
            parser.error(str(exc))
        archive = make_archive(files)
        scope = "Juz-01" if (start, end) == FIRST_JUZ else f"{start[0]}-{start[1]}-a-{end[0]}-{end[1]}"
        name = f"Riyadul-Qiraat-{scope}-20-transmissions-v{__version__}.zip"
        atomic(ROOT/"exports"/name, archive)
        print(name, len(files), json.loads(files["manifest.json"])["associations"], hashlib.sha256(archive).hexdigest())
    finally:
        db.close()


if __name__ == "__main__":
    main()
