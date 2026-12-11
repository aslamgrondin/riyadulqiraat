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
                              'b14b-badal-dhat-ya','b14c-qul-waqf','b16b-abaahum-shayan')
            OR (passage_id='b14a-musalla' AND context='waqf')
            OR passage_id IN ('b17a-badal-dhat','b17b-badal-dhat-lin','b17c-qalun-six',
                              'b17d-qurba','b17d-yatama','b17d-untha','b17d-bil-untha',
                              'b17a-basa-finale','b17d-shahr-ramadan')
            OR passage_id IN ('b18b-dhikra','b18b-badal-dhikra','b18d-dunya-200','b18d-dunya-201',
                              'b18e-akhira-badal-200','b18e-akhira-badal-201')
            OR (passage_id IN ('b17c-dai','b17c-daan') AND context IN ('wasl','both'))
            OR (passage_id IN ('b17a-basa-mediane','b17e-ayyam-ukhar') AND context IN ('waqf','both'))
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
    for pair in choices[reader, "b16b-abaahum-shayan"]:
        add("2:170:17+20", reader, pair)

    # A summary selects one realization at each linked word, never a free product.
    def unique(matches, pid):
        if len(matches) != 1:
            raise ValueError(f"{pid}: expected one matching local reading, got {len(matches)}")
        return matches[0]

    for scope, pid, targets in (
        ("2:177:12+15+18+19+24+25+34_wasl", "b17a-badal-dhat", ("b17d-qurba", "b17d-yatama")),
        ("2:178:3+13+14+20_wasl", "b17b-badal-dhat-lin", ("b17d-untha", "b17d-bil-untha")),
    ):
        for summary in choices[reader, pid]:
            method = summary[2]["dhat_ya"]
            linked = [unique([x for x in choices[reader, target] if method in x[3]], target)
                      for target in targets]
            add(scope, reader, summary, *linked)

    qalun = "qalun-an-nafi"
    for summary in choices[qalun, "b17c-qalun-six"]:
        mode = summary[2]["ya"]
        linked = [unique([x for x in choices[qalun, pid] if x[2].get("choice") == mode], pid)
                  for pid in ("b17c-dai", "b17c-daan")]
        add("2:186:9+10+11+16+17_wasl", qalun, summary, *linked)

    for transmission in ("khalaf-an-hamza", "khallad-an-hamza"):
        for previous in ("isolated", "no_sakt", "sakt"):
            if previous == "sakt" and transmission != "khalaf-an-hamza":
                continue
            scope = "2:184:13_waqf_" + ("" if previous == "isolated" else "after_") + previous
            for stop in choices[transmission, "b17e-ayyam-ukhar"]:
                allowed = stop[2]["previous"]
                if previous in allowed or (previous == "sakt" and "sakt_if_khalaf" in allowed):
                    add(scope, transmission, stop)

    for transmission in ("hisham-an-ibn-amir", "khalaf-an-hamza", "khallad-an-hamza"):
        for stop in choices[transmission, "b17a-basa-finale"]:
            medial = unique(choices[transmission, "b17a-basa-mediane"], "b17a-basa-mediane")
            add("2:177:42_waqf", transmission, stop, medial)

    # Rawm is shared. These are four school memberships for three realizations.
    susi = "susi-an-abu-amr"
    for school in (1, 2):
        for option in choices[susi, "b17d-shahr-ramadan"]:
            if school in option[2]["schools"]:
                add(f"2:185:1-2_wasl_school_{school}", susi, option)


    # Keep these links local. No free product of the two sequences in 2:200.
    warsh = "warsh-an-nafi"
    for pair in choices[warsh, "b18b-badal-dhikra"]:
        ra = unique([x for x in choices[warsh, "b18b-dhikra"]
                     if x[0] == pair[2]["ra_variant"] and x[2]["ra"] == pair[2]["ra"]
                     and pair[2]["badal_harakat"] in x[2]["allowed_badal"]], "b18b-dhikra")
        add("2:200:7+10", warsh, pair, ra)
    for verse, scope in ((200, "2:200:18+22"), (201, "2:201:7+10")):
        pid = f"b18d-dunya-{verse}"
        for badal in choices[warsh, f"b18e-akhira-badal-{verse}"]:
            for method in badal[2]["allowed_when_linked"]:
                dunya = unique([x for x in choices[warsh, pid] if method in x[3]], pid)
                add(scope, warsh, dunya, badal)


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
