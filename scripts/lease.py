"""Exclusive, expiring offline lease for staging only. No scientific promotion."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import secrets
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from riyadul_qiraat.core import lines, dump, require, read, digest

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=("claim","checkpoint","release","inspect"))
    parser.add_argument("batch")
    parser.add_argument("--token")
    parser.add_argument("--cursor")
    parser.add_argument("--hours",type=int,default=2)
    args=parser.parse_args()
    require(re.fullmatch(r"budur-\d{4}",args.batch),"ID invalide")
    require(1<=args.hours<=12,"Durée invalide")
    folder=ROOT/"data/staging"
    folder.mkdir(exist_ok=True,parents=True)
    state=folder/(args.batch+".lease.json")
    lock=folder/(args.batch+".lock")
    try:
        fd=os.open(lock,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    except FileExistsError:
        sys.exit("Verrou actif. Vérifier le propriétaire avant toute intervention.")
    try:
        os.close(fd)
        batches={x["batch_id"]:x for x in lines("state/batches.jsonl")}
        batch=batches[args.batch]
        previous=read(state) if state.exists() else {}
        now=datetime.now(timezone.utc)
        valid=bool(previous.get("token")) and datetime.fromisoformat(previous["expires"])>now
        if args.action=="inspect":
            print(dump({"active":valid,"cursor":previous.get("cursor"),"batch":batch}))
            return
        if args.action=="claim":
            require(not valid,"Bail déjà actif")
            require(batch["status"] in ("pending","needs_revision","claimed","extracting"),"Lot non éligible")
            require(all(batches[x]["status"]=="integrated" for x in batch["dependencies"]),"Dépendances à intégrer")
            require(all(digest(ROOT/p)==sha for p,sha in read("sources/manifest.json")["sha256"].items()),"Entrées modifiées")
            previous.update(token=secrets.token_hex(16),attempts=previous.get("attempts",0)+1)
        else:
            require(valid and secrets.compare_digest(previous["token"],args.token or ""),"Bail invalide")
        if args.cursor:
            previous["cursor"]=args.cursor
        previous["expires"]=(now+timedelta(hours=args.hours)).isoformat()
        if args.action=="release":
            previous["token"]=None
        work=folder/(args.batch+".jsonl")
        previous["staging_sha256"]=digest(work) if work.exists() else None
        with tempfile.NamedTemporaryFile(dir=folder,delete=False) as tmp:
            tmp.write(dump(previous).encode())
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(tmp.name,state)
        with (folder/(args.batch+".events.jsonl")).open("a",encoding="utf-8") as log:
            log.write(dump({"action":args.action,"at":now.isoformat(),"cursor":previous.get("cursor"),"sha256":previous["staging_sha256"]})+"\n")
        print(dump(previous))
    finally:
        lock.unlink(missing_ok=True)

if __name__=="__main__":
    main()
