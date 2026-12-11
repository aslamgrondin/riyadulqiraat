"""Local paths reported by al-Qadi. No extrapolation across unrelated passages."""
from collections import defaultdict
from itertools import product
import json

from . import qul


def populate(db, put, dump):
    choices = defaultdict(list)
    for row in db.execute("""SELECT reader, passage_id, variant_id, page, facets FROM associations
        WHERE passage_id LIKE 'b8%' OR passage_id='b9d-nara-wasl'
            OR passage_id IN ('b10c-alan-badal','b10c-qalu-alan','b11c-dunya-badal','b13a-badal-lin','b13c-dunya-badal',
                              'b14b-badal-dhat-ya','b14c-qul-waqf')
            OR (passage_id='b14a-musalla' AND context='waqf')
        ORDER BY CAST(substr(variant_id,instr(variant_id,'.v')+2) AS INTEGER)"""):
        reader, pid, vid, page, facets = row
        ops = [r[0] for r in db.execute("SELECT op FROM variant_operations WHERE variant_id=? ORDER BY rank", (vid,))]
        choices[reader, pid].append((vid, page, json.loads(facets), ops))

    sequence = 0

    def add(scope, reader, *members):
        nonlocal sequence
        sequence += 1
        identifier = "combo-" + str(sequence)
        put("local_combinations", identifier, scope, reader, dump(list(dict.fromkeys(m[1] for m in members))))
        for rank, (vid, *_rest) in enumerate(members):
            put("combination_members", identifier, rank, vid)

    scope = "2:31:12-13_to_15"
    for reader in ("qalun-an-nafi", "warsh-an-nafi", "bazzi-an-ibn-kathir", "qunbul-an-ibn-kathir",
                   "ibn-wardan-an-abu-jafar", "ibn-jammaz-an-abu-jafar", "ruways-an-yaqub",
                   "susi-an-abu-amr", "duri-an-abu-amr"):
        for link, end in product(choices[reader,"b8a-haulai-in"], choices[reader,"b8a-sadiqin"]):
            duration = end[2]["length"]
            if reader == "qalun-an-nafi":
                if link[2]["method"] != "main_text" or duration not in link[2]["arid_choices"]:
                    continue
                for mim in choices[reader,"b8a-kuntum"]:
                    mode = "sukun" if "sukun.mim" in mim[3] else mim[3][0]
                    if mode in link[2]["mim_choices"]:
                        add(scope, reader, mim, link, end)
            elif reader == "warsh-an-nafi":
                for a, b in product(choices[reader,"b8a-adam"], choices[reader,"b8a-anbiuni-badal"]):
                    if a[2]["length"] != b[2]["length"] or a[2]["length"] not in end[2]["allowed_badal"]:
                        continue
                    if all(duration in item[2]["allowed_arid"] for item in (a, b)):
                        add(scope, reader, a, b, link, end)
            else:
                add(scope, reader, link, end)
    for reader in ("khalaf-an-hamza","khallad-an-hamza","hisham-an-ibn-amir"):
        for stop in choices[reader,"b8a-haulai-waqf"]:
            add("2:31:12_waqf", reader, stop)
    for pid, scope in (("b8b-liadam-aba","2:34:5+9"),("b8b-talaqqa-badal","2:37:1+2")):
        for pair in choices["warsh-an-nafi",pid]:
            add(scope, "warsh-an-nafi", pair)

    for pair in choices["susi-an-abu-amr","b9d-nara-wasl"]:
        add("2:55:8+9", "susi-an-abu-amr", pair)

    # Keep a fresh start distinct from the treatment of the preceding waw.
    reader = "warsh-an-nafi"
    for option in choices[reader, "b10c-alan-badal"]:
        if option[2]["entry"] == "joined":
            for join in choices[reader, "b10c-qalu-alan"]:
                add("2:71:17+18_wasl", reader, join, option)
        else:
            add("2:71:18_ibtida", reader, option)

    # Each pair is atomic. The two vowels and three lengths do not form six paths.
    for scope, pid in (("2:86:5+6", "b11c-dunya-badal"),
                       ("2:106:4+18", "b13a-badal-lin"),
                       ("2:114:24+28", "b13c-dunya-badal")):
        for pair in choices[reader, pid]:
            add(scope, reader, pair)

    for option in choices[reader, "b14a-musalla"]:
        add("2:125:11_waqf", reader, option)
    for option in choices[reader, "b14b-badal-dhat-ya"]:
        add("2:136:2+16+17+18+20+21", reader, option)
    for transmission in ("khalaf-an-hamza", "khallad-an-hamza"):
        for option in choices[transmission, "b14c-qul-waqf"]:
            add("2:140:13+14_waqf", transmission, option)


def combinations(db, reader=None, scope=None):
    rows = db.execute("""SELECT c.id,c.scope,c.reader,c.pages,m.variant_id
        FROM local_combinations c JOIN combination_members m ON c.id=m.combination_id
        WHERE (? IS NULL OR c.reader=?) AND (? IS NULL OR c.scope=?)
        ORDER BY c.rowid,m.rank""", (reader, reader, scope, scope))
    paths = {}
    for key, name, role, pages, variant in rows:
        rec = paths.setdefault(key,dict(scope=name, reader=role, variants=[], pages=json.loads(pages)))
        rec["variants"].append(variant)
    return list(paths.values())


def reminders(db, details, word, reader, selected, category, passage, boundary, context, search, incompatible):
    result = {"general_mentions": [], "unattributed_passages": []}
    if incompatible:
        return result

    def matches(p):
        return ((not word or word in p["words"]) and (not passage or passage == p["id"])
                and (not category or p["category"] == category or p["category"].startswith(category+"."))
                and (not boundary or p.get("boundary") == boundary)
                and (not context or context == p.get("notice_context") or
                     (p.get("notice_context") == "both" and context in ("wasl","waqf")))
                and (not search or qul.search_key(search,2) in
                     qul.search_key(" ".join([p["topic"], p["locator"], p.get("note","")]),2)))

    if not reader:
        for p in details.values():
            if not p["variants"] and matches(p):
                result["unattributed_passages"].append(dict(p,source_url=p.get("source_url") or
                    "https://quranpedia.app/books/b57/"+p["section"]+".html"))
    if not boundary:
        for pid, data in db.execute("SELECT passage_id,detail FROM general_mentions ORDER BY rowid"):
            entry = json.loads(data)
            if matches(details[pid]) and (not reader or set(selected).intersection(entry["members"])):
                result["general_mentions"].append(entry)
    return result
