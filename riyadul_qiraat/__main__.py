from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import os
import platform
import shutil
import sqlite3
import sys
import tempfile
import zipfile
from pathlib import Path
from . import __version__, qul
from .carnet import render
from .context import combinations
from .compare import compare, DEFAULT_READER
from .core import ROOT, build, digest, dump, lines, query, read, require, validate


def atomic(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
        tmp.write(content if isinstance(content,bytes) else content.encode("utf-8"))
        name=tmp.name
    os.replace(name,path)


def tabular(data):
    out=io.StringIO(newline="")
    writer=csv.writer(out)
    for row in data:
        writer.writerow([("'"+v if isinstance(v,str) and v.lstrip().startswith(("=","+","-","@")) else v) for v in row])
    return out.getvalue()


def exports(db, fmt="all"):
    result={}
    if fmt in ("html", "all"):
        result["Carnet-de-relecture.html"]=render(db)
    if fmt in ("sqlite","all"):
        result["riyadul.sqlite"]=db.serialize()
    if fmt in ("sql","all"):
        result["riyadul.sql"]="\n".join(db.iterdump())+"\n"
    if fmt in ("json","jsonl","all"):
        records=[json.loads(r[0]) for r in db.execute("SELECT raw_record FROM book_passages ORDER BY id")]
        if fmt in ("jsonl","all"):
            result["passages.jsonl"]="".join(dump(p)+"\n" for p in records)
        if fmt in ("json","all"):
            words={r[0]:[] for r in db.execute("SELECT location FROM quran_words ORDER BY surah,ayah,position")}
            for p in records:
                for w in p["words"]:
                    words[w].append(p["id"])
            result["word_locations.json"]=dump(words)
            result["general_mentions.json"]=dump([json.loads(r[0]) for r in db.execute("SELECT detail FROM general_mentions ORDER BY rowid")])
            result["combinations.json"]=dump(combinations(db))
            result["passages.json"]=dump({p["id"]:p for p in records})
            result["readers.json"]=dump(read("registry/readers.json"))
            for k in ("reader","category"):
                idx={}
                for row in db.execute("SELECT DISTINCT "+k+",variant_id FROM associations ORDER BY 1,2"):
                    idx.setdefault(row[0],[]).append(row[1])
                result[k+"_index.json"]=dump(idx)
            for s in sorted({int(k.split(":")[0]) for k in words}):
                subset={k:v for k,v in words.items() if k.startswith(str(s)+":")}
                selected={p for ps in subset.values() for p in ps}
                result[f"surahs/{s:03}.json"]=dump({"coverage":"partial","word_locations":subset,
                    "passages":{p["id"]:p for p in records if p["id"] in selected}})
            result["boundaries.json"]=dump([p for p in records if p["kind"]=="surah_boundary"])
            result["attributions.json"]=dump([dict(r) for r in db.execute("SELECT * FROM variant_attributions ORDER BY 1,2")])
    if fmt in ("csv","all"):
        for t in ("book_passages","narrations","reading_variants","anchor_members","variant_operations","variant_attributions","mentions","passage_references","reading_constraints","general_mentions","local_combinations","combination_members"):
            cur=db.execute("SELECT * FROM "+t+" ORDER BY 1,2")
            result["csv/"+t+".csv"]=tabular([[x[0] for x in cur.description], *cur.fetchall()])
        review=[["passage_id","locations","variant_id","reader","fr","page","proof","issue","proposal","decision"]]
        for x in query(db, limit=None)["associations"]:
            review.append([x["passage_id"]," ".join(x["words"]),x["variant_id"],x["reader"],x["fr"],x["page"],x["facets"].get("correction",{}).get("parallel_url",x["source_url"]),x["issue"],"",""])
        result["review.csv"]=tabular(review)
    return {k:v.encode("utf-8") if isinstance(v,str) else v for k,v in result.items()}


def git_revision():
    import subprocess
    if not (ROOT/".git").exists():
        if (ROOT/"BUILD.json").exists():
            return read("BUILD.json").get("commit")
        return None
    try:
        if subprocess.check_output(["git","status","--porcelain","--untracked-files=no"],cwd=ROOT):
            return None
        return subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    except (OSError,subprocess.CalledProcessError):
        return None


def public_package(db, stats):
    # The allowlist is fixed when preparing the snapshot. No recursive copy of the workspace.
    require(not db.execute("SELECT 1 FROM quran_words WHERE original IS NOT NULL LIMIT 1").fetchone(),"Texte privé interdit")
    require(not db.execute("SELECT 1 FROM book_passages WHERE local_text IS NOT NULL LIMIT 1").fetchone(),"Texte source privé interdit")
    allow=read("sources/release-files.json")
    out={}
    for rel in allow:
        require(not (ROOT/rel).is_symlink() and ".." not in Path(rel).parts and not Path(rel).is_absolute(),rel)
        path=(ROOT / rel).resolve()
        require(path.is_relative_to(ROOT) and not path.is_relative_to((ROOT/"sources/private").resolve()),rel)
        require(not path.is_symlink() and path.is_file() and not rel.startswith((".git/","data/staging/","exports/")),rel)
        out[rel]=path.read_bytes()
    out["sources/release-files.json"]=(ROOT/"sources/release-files.json").read_bytes()
    out.update({"exports/public-safe/"+k:v for k,v in exports(db).items()})
    released=read("sources/manifest.json")["date"]
    out["BUILD.json"]=dump({"profile":"public-safe","version":__version__,"stats":stats,"edition":"budur-1981",
                            "license":"pending","scientific_validation":False,"qul_asset_sha256":read("sources/qul.json")["sha256"],
                            "schema_version":read("state/project.json")["schema_version"],"date":released,
                            "commit":git_revision()}).encode()
    out["SHA256SUMS.txt"]="".join(hashlib.sha256(out[k]).hexdigest()+"  "+k+"\n" for k in sorted(out)).encode()
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w") as archive:
        for k,data in sorted(out.items()):
            info=zipfile.ZipInfo(k,(*map(int,released.split("-")),0,0,0))
            archive.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(buf) as archive:
        require(archive.testzip() is None,"CRC ZIP")
    return buf.getvalue()


def main():
    parser=argparse.ArgumentParser(prog="python -m riyadul_qiraat")
    parser.add_argument("command",choices=["compare","combinations","doctor","import-qul","validate","build-db","query","status","export","package","resume","import-review"])
    parser.add_argument("--source",type=Path)
    parser.add_argument("--against",default=DEFAULT_READER)
    parser.add_argument("--profile",choices=["public-safe","local-full"],default="public-safe")
    parser.add_argument("--format",choices=["all","json","jsonl","sqlite","csv","sql","html"],default="all")
    parser.add_argument("--mode",choices=["mentions","references","all"],default="all")
    for key in ("word","reader","category","passage","context","book","edition","search","boundary","evidence","scope"):
        parser.add_argument("--"+key)
    for key in ("op","any-op","exclude","facet"):
        parser.add_argument("--"+key,action="append",default=[])
    parser.add_argument("--limit",type=int,default=200)
    parser.add_argument("--offset",type=int,default=0)
    parser.add_argument("--dry-run",action="store_true")
    args=parser.parse_args()
    cmd=args.command
    if cmd=="doctor":
        return {"python":platform.python_version(),"sqlite":sqlite3.sqlite_version,"git":bool(shutil.which("git")),
                "utf8":sys.getfilesystemencoding(),"qul_imported":(qul.PRIVATE/"current.json").exists(),
                "database_serialization":hasattr(sqlite3.Connection,"serialize")}
    if cmd=="import-qul":
        require(args.source,"--source requis")
        return qul.import_qul(args.source,dry_run=args.dry_run)
    private=args.profile=="local-full"
    require(not (cmd=="package" and private),"Aucun ZIP de données privées")
    db=build(private)
    if cmd=="compare":
        require(not any((args.op, args.any_op, args.exclude, args.facet, args.evidence, args.search,
                         args.scope, args.book, args.edition, args.boundary, args.offset, args.limit != 200)),
                "Les comparaisons portent sur les modalités complètes d’un mot, sans pagination")
        return compare(db, word=args.word, reader=args.reader, against=args.against, context=args.context,
                       passage=args.passage, category=args.category, mode=args.mode)
    if cmd=="combinations":
        return combinations(db,args.reader,args.scope)
    if cmd=="query":
        facets={}
        for expr in args.facet:
            k,v=expr.split("=",1)
            try:
                facets[k]=json.loads(v)
            except json.JSONDecodeError:
                facets[k]=v
        require(args.limit>0 and args.offset>=0,"Pagination invalide")
        return query(db,word=args.word,reader=args.reader,passage=args.passage,category=args.category,
                     context=args.context,boundary=list(map(int,args.boundary.split(","))) if args.boundary else None,
                     all_ops=args.op,any_ops=args.any_op,exclude=args.exclude,facets=facets,search=args.search,source=args.evidence,
                     mode=args.mode,book=args.book,edition=args.edition,limit=args.limit,offset=args.offset)
    stats=validate(db)
    if cmd=="validate":
        return stats
    if cmd in ("status","resume"):
        batches=lines("state/batches.jsonl")
        stale=[b["batch_id"] for b in batches if b.get("output_sha256") and
               digest(ROOT/b["output_file"])!=b["output_sha256"]]
        stale_inputs=[k for k,h in read("sources/manifest.json")["sha256"].items() if digest(ROOT/k)!=h]
        return {"stats":stats,"project":read("state/project.json"),"stale":stale,"changed_inputs":stale_inputs,
            "batches":[(b["batch_id"],b["status"]) for b in batches],"issues":lines("state/issues.jsonl"),
            "next":"Contrôler les écarts avant reprise." if stale or stale_inputs else (ROOT/"state/RESUME.md").read_text(encoding="utf-8")}
    if cmd=="import-review":
        require(args.source,"--source requis")
        reviews=[]
        with args.source.open(encoding="utf-8-sig",newline="") as src:
            for r in csv.DictReader(src):
                if not (r["proposal"] or r["decision"]):
                    continue
                require(db.execute("SELECT 1 FROM associations WHERE variant_id=? AND reader=? AND passage_id=?",
                                  (r["variant_id"],r["reader"],r["passage_id"])).fetchone(),"Cible de correction inconnue")
                reviews.append({"status":"pending","source_sha256":digest(args.source),"row":r})
        if not args.dry_run and reviews:
            atomic(ROOT/"sources/private/review"/(digest(args.source)+".jsonl"),"".join(dump(r)+"\n" for r in reviews))
        return {"proposals":len(reviews),"applied":0,"dry_run":args.dry_run}
    dest=ROOT/("sources/private/exports" if private else "exports/public-safe")
    if cmd=="package":
        dest=ROOT/"exports"
        assets={"riyadul-qiraat-v"+__version__+"-public.zip":public_package(db,stats)}
    else:
        assets=exports(db,"sqlite" if cmd=="build-db" else args.format)
    if not args.dry_run:
        for name,content in assets.items():
            atomic(dest/name,content)
    return {"files":{name:hashlib.sha256(content).hexdigest() for name,content in assets.items()},"dry_run":args.dry_run}


if __name__=="__main__":
    try:
        if hasattr(sys.stdout,"reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        print(json.dumps(main(),ensure_ascii=False,indent=2))
    except (OSError,ValueError,TypeError,KeyError,sqlite3.Error,zipfile.BadZipFile) as exc:
        print("Erreur :",exc,file=sys.stderr)
        sys.exit(2)
