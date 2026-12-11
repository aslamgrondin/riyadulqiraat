from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sqlite3

from . import qul
from .context import combinations, populate, reminders
from .schema_check import validate_record

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "data/canonical"


def dump(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"), object_pairs_hook=qul._unique)


def lines(path):
    return [json.loads(s, object_pairs_hook=qul._unique) for s in (ROOT / path).read_text(encoding="utf-8").splitlines() if s]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def number(key):
    return tuple(map(int, key.split(":")))


def require(ok, label):
    if not ok:
        raise ValueError(label)


def resolve():
    reg = read("registry/readers.json")
    groups = read("registry/reader_groups.json")["groups"]
    roles = [n["id"] for n in reg["narrations"]]
    require(len(roles) == len(set(roles)) == 20 and len(reg["readings"]) == 10, "Registre de lecteurs")
    ids = {x:[x] for x in roles}
    for imam in reg["readings"]:
        children = [n["id"] for n in reg["narrations"] if n["reading_id"] == imam["id"]]
        require(len(children) == 2, imam["id"])
        ids[imam["id"]] = children
    for g in groups:
        ids[g["id"]] = [n for i in g["reading_ids"] for n in ids[i]]
    ids["all"] = roles
    return reg, groups, ids


def build(private=False):
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript((ROOT / "schemas/schema.sql").read_text(encoding="utf-8"))

    def put(table, *values):
        # Table names below are constants. Values always use bindings.
        db.execute("INSERT INTO "+table+" VALUES ("+",".join("?" for _ in values)+")", values)

    reg, groups, ids = resolve()
    for person in reg["persons"]:
        put("persons", person["id"], person["name_ar"], dump(person))
    for i in reg["readings"]:
        put("readings", i["id"], i["person_id"], i["name_ar"])
    for n in reg["narrations"]:
        put("narrations", n["id"], n["person_id"], n["reading_id"], n["name_ar"])
    for path in reg["transmission_paths"]:
        put("transmission_paths", path["id"], path["narration_id"], dump(path))
    for g in groups:
        put("reader_groups", g["id"], g["name_ar"], g["locator"])
        for i in g["reading_ids"]:
            put("group_members", g["id"], i)
    for symbol in read("registry/reader_symbols.json")["symbols"]:
        require(symbol["role_id"] in ids, "Symbole inconnu")
        put("reader_symbols", symbol["scheme"], symbol["role_id"], symbol["symbol"])
    meta = read("sources/budur.json")
    put("books", meta["book_id"], meta["title_ar"], meta["author_ar"])
    put("book_editions", meta["edition_id"], meta["book_id"], dump(meta))
    for c in read("registry/book_conventions/budur-al-qadi.json")["conventions"]:
        put("book_conventions", c["id"], meta["edition_id"], dump(c))
    pilot = read("sources/qul.json")["verified_locations"]
    require(len(pilot) == len(set(pilot)), "Doublon QUL")
    source = list(qul.iter_installed()) if private else []
    if source:
        put("import_runs", "qul", dump(read("sources/private/qul/current.json")))
    for w, text, kind in source or [(w, None, "word") for w in pilot]:
        require(qul.LOCATION.fullmatch(w), w)
        put("quran_words", w, *number(w), text, kind, qul.search_key(text, 2) if text else None)
    records = [p for f in sorted(CANONICAL.glob("budur-*.jsonl")) for p in lines(f)]
    for p in records:
        validate_record(p)
    by_id = {p["id"]:p for p in records}
    require(len(by_id) == len(records) > 0, "Identifiants de passage")
    cat = set()
    for p in records:
        pid = p["id"]
        require(p["locator"] and p["topic"] and p["section"].startswith("s"), pid)
        url=p.get("source_url") or "https://quranpedia.app/books/b57/"+p["section"]+".html"
        put("book_passages", pid, meta["edition_id"], p["section"], p["page"], p["topic"], p["locator"],
            url, None, dump(p))
        for role in p.get("mentioned_roles") or p.get("named_scope",[]):
            info=dict(passage_id=pid, words=p["words"], role=role, members=ids[role], topic=p["topic"],
                category=p["category"], notice_context=p.get("notice_context"), page=p["page"], locator=p["locator"],
                source_url=url, note=p.get("note"), issue=p.get("issue"))
            put("general_mentions",pid,role,dump(info))
        parent = None
        for part in p["category"].split("."):
            name = part if not parent else parent+"."+part
            if name not in cat:
                put("categories", name, parent)
                cat.add(name)
            parent = name
        put("assertions", pid, pid, p["category"], "shatibiyya-durra", "unresolved" if p.get("issue") else "extracted")
        put("quran_anchors", pid, p["kind"], dump(p["boundary"]) if p.get("boundary") else None)
        words = p["words"]
        require(words == sorted(set(words), key=number), pid+" ordre")
        require(words or p["kind"] in {"surah_boundary","global","unresolved"}, pid+" ancrage")
        for idx,w in enumerate(words):
            require(w in pilot, pid+" emplacement non attesté")
            put("anchor_members", pid, idx, w)
        if p.get("issue"):
            put("issues", pid, p["issue"])
        mentioned = {r for v in p["variants"] for _,role in v["mentions"] if role != "rest" for r in ids[role]}
        complement = [r for r in ids["all"] if r not in mentioned]
        local = {}
        for j,v in enumerate(p["variants"],1):
            vid = f"{pid}.v{j}"
            facets = v.get("facets",{})
            require(v["ops"] and v["mentions"] and v["ar"] and v["fr"],vid)
            put("reading_variants", vid, pid, v["ar"], v["fr"], v["context"], dump(facets))
            for rank,op in enumerate(v["ops"]):
                put("variant_operations", vid, rank, op)
            if "waqf_target" in facets:
                put("reading_constraints", vid, facets["waqf_target"], dump(facets))
            for raw,role in v["mentions"]:
                members = complement if role=="rest" else ids[role]
                require(raw and members and (role!="rest" or mentioned), vid+" complément")
                override=facets.get("evidence_kind")
                require(not override or (override=="explicit_named" and p.get("ref_kind")=="comparison"),"Dérogation de preuve invalide")
                if "correction" in facets:
                    erratum = facets["correction"]
                    require(isinstance(erratum,dict) and type(erratum.get("item")) is int and erratum["item"] > 0
                            and erratum.get("parallel_url") == "https://quranpedia.app/books/b57/s35.html"
                            and erratum.get("authorial") is False and erratum.get("main_page") == p["page"]
                            and erratum.get("corrected") in v["ops"] and erratum.get("reported") not in v["ops"]
                            and not (override or facets.get("derived")), "Référence de correction invalide")
                    override = "editorial_correction"
                kind = (override if override else "general_rule_application" if facets.get("derived") else
                    "resolved_cross_reference" if p.get("ref") else p.get("derivation") or
                    ("contextual_complement" if role=="rest" else
                     "collective" if role=="all" or any(g["id"]==role for g in groups) else "explicit_named"))
                k = raw, role, kind
                if k not in local:
                    mid = f"{pid}.m{len(local)+1}"
                    local[k] = mid
                    put("mentions", mid, pid, raw, role, kind, None)
                    for r in members:
                        put("mention_resolutions", mid, r)
                for r in members:
                    put("variant_attributions", vid, r, local[k])
    for p in records:
        seen, current = set(), p
        while current.get("ref"):
            seen.add(current["id"])
            require(current["ref"] in by_id and current["ref"] not in seen, "Cycle/renvoi absent")
            current = by_id[current["ref"]]
        if p.get("ref"):
            put("passage_references", p["id"], p["ref"])
    populate(db, put, dump)
    for issue in lines("state/issues.jsonl"):
        if issue["id"] not in by_id:
            put("issues", issue["id"], issue["detail"])
    db.execute("""INSERT INTO coverage SELECT location,
        CASE WHEN touched THEN 'partial' ELSE 'not_processed' END,
        CASE WHEN touched THEN 'indexed' ELSE 'unknown' END,'not_exhaustive'
        FROM (SELECT w.location,EXISTS(SELECT 1 FROM anchor_members a WHERE a.location=w.location) touched FROM quran_words w)""")
    require(not db.execute("PRAGMA foreign_key_check").fetchall(), "Clé étrangère")
    require(db.execute("PRAGMA integrity_check").fetchone()[0]=="ok","Intégrité SQLite")
    db.commit()
    return db


def _lookup(db):
    details = {r[0]:json.loads(r[1]) for r in db.execute('SELECT id,raw_record FROM book_passages')}
    symbols = {r['role_id']:dict(r) for r in db.execute('SELECT * FROM reader_symbols')}
    return details, symbols, resolve()[2]


def query(db, *, word=None, reader=None, passage=None, category=None, boundary=None, context=None,
          mode="all", all_ops=(), any_ops=(), exclude=(), facets=None, search=None, source=None,
          book=None, edition=None, limit=10000, offset=0, _cache=None):
    details,symbols,roles = _cache or _lookup(db)
    bind, where = [], []
    def add(expr,*values):
        where.append(expr)
        bind.extend(values)
    if word:
        require(qul.LOCATION.fullmatch(word), "Clé invalide")
        add("EXISTS (SELECT 1 FROM anchor_members w WHERE w.anchor_id=x.passage_id AND w.location=?)", word)
    if reader:
        selected = roles[reader]
        add("reader IN ("+",".join("?" for _ in selected)+")", *selected)
    if category:
        add("(category=? OR substr(category,1,length(?)+1)=?||'.')", category, category, category)
    if passage:
        add("passage_id=?", passage)
    if boundary:
        add("EXISTS (SELECT 1 FROM quran_anchors b WHERE b.id=x.passage_id AND b.boundary=?)", dump(boundary))
    if context:
        add("(context=? OR (context='both' AND ? IN ('wasl','waqf')))",context,context)
    if mode=="mentions":
        add("kind NOT IN ('resolved_cross_reference','editorial_correction')")
    if mode!="all":
        add("kind!='general_rule_application'")
    if source:
        add("kind=?",source)
    if book:
        add("?='budur-al-qadi'",book)
    if edition:
        add("?='budur-1981'",edition)
    base="EXISTS(SELECT 1 FROM variant_operations o WHERE o.variant_id=x.variant_id AND o.op=?)"
    for op in all_ops:
        add(base,op)
    for op in exclude:
        add("NOT "+base,op)
    if any_ops:
        add("("+" OR ".join([base]*len(any_ops))+")",*any_ops)
    rows=[]
    sql = "SELECT * FROM associations x" + (" WHERE "+" AND ".join(where) if where else "")
    for row in db.execute(sql,bind):
        d=dict(row)
        p=details[d["passage_id"]]
        if search and qul.search_key(search,2) not in qul.search_key(" ".join([p["topic"],d["ar"],d["fr"],p["locator"]]),2):
            continue
        d["facets"]=json.loads(d["facets"])
        if context=="waqf" and word and d["facets"].get("requires_join") and d["facets"].get("waqf_target")!=word:
            continue
        if any(d["facets"].get(k)!=v for k,v in (facets or {}).items()):
            continue
        d.update(words=p["words"],ref=p.get("ref"),note=p.get("note"),issue=p.get("issue"),
                 display=symbols.get(d["reader"]),ops=p["variants"][int(d["variant_id"].rsplit(".v",1)[1])-1]["ops"])
        rows.append(d)
    rows.sort(key=lambda d: (number(d["words"][0]) if d["words"] else (0,),d["passage_id"],int(d["variant_id"].rsplit(".v",1)[1]),d["reader"]))
    status=db.execute("SELECT coverage_status FROM coverage WHERE location=?",(word,)).fetchone() if word else None
    related=[r[0] for r in db.execute("SELECT DISTINCT assertion_id FROM reading_constraints c JOIN reading_variants v ON v.id=c.variant_id WHERE target=?",(word,))]
    notes=reminders(db,details,word,reader,selected if reader else [],category,passage,boundary,context,search,
                    source or all_ops or any_ops or exclude or facets or (book and book!="budur-al-qadi") or (edition and edition!="budur-1981"))
    return {**notes,"coverage_status":(status[0] if status else "outside_pilot") if word else "partial",
            "scientifically_validated":False,"related_constraints":related,"total":len(rows),"associations":rows[offset:] if limit is None else rows[offset:offset+limit]}


def validate(db):
    expected=read("tests/expected.json")
    for path in sorted((ROOT/"tests").glob("reference_*.json")):
        extra=read(path)
        expected.extend(extra.get("checks",[]))
        expected.extend(extra.get("probes",[]))
    cache=_lookup(db)
    for case in expected:
        data=query(db,_cache=cache,**{k:v for k,v in case.items() if k not in ("expected","test")})
        require([r["variant_id"] for r in data["associations"]]==case["expected"],case["test"])
    paths=[item for path in sorted((ROOT/"tests").glob("reference_*.json")) for item in read(path).get("paths",[])]
    for case in paths:
        require(len(combinations(db,case["reader"],case["scope"]))==case["count"],case["test"])
    result={name:db.execute("SELECT COUNT(*) FROM "+name).fetchone()[0] for name in
            ("readings","narrations","book_passages","quran_words","reading_variants","mentions","variant_attributions","passage_references","general_mentions","local_combinations")}
    result["annotated_locations"]=db.execute("SELECT count(DISTINCT location) FROM anchor_members").fetchone()[0]
    result["reference_comparisons"]=len(expected)+len(paths)
    result["scientifically_validated"]=False
    return result
