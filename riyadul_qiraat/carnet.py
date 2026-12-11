"""Static, offline reading copy. Never copy quran_words.original or local_text."""
from collections import defaultdict
from html import escape as h
import json

from .core import number, read, require
from . import __version__


STYLE = """
*{box-sizing:border-box}html{scroll-padding-top:18px;background:#f3f1e9;color:#203730}
body{margin:0 auto;width:min(94%,900px);font:16px/1.53 system-ui,Arial,sans-serif}
header{margin:32px 0 0;background:#113d36;color:#fffefa;padding:32px 5%;border-top:5px solid #bd9555}
header p{max-width:680px}h1,h2,.ar,[lang=ar]{font-family:Georgia,'Traditional Arabic','Times New Roman',serif}
h1{font-size:clamp(2rem,6vw,3.8rem);font-weight:500;line-height:1.04;margin:20px 0 12px}
h2{font-size:27px;font-weight:500;margin:0;color:#113d36}h3{margin:.5em 0;font-size:1.1em}
header .ar{color:#e2c491;font-size:32px;float:right;line-height:1.3}
small,.meta{font-size:13px;font-weight:600;letter-spacing:.025em}header small{color:#e4cfaa}
a{color:#146653;text-underline-offset:3px}nav,article{background:#fffefa;border:1px solid #dcded4;padding:22px 4%;margin:16px 0}
nav a{display:inline-block;padding:6px 10px 6px 0;margin-right:8px}article{scroll-margin:12px}
.hd,.row{display:flex;align-items:baseline;gap:12px;justify-content:space-between;flex-wrap:wrap}
.hd{color:#526a5c}.lbl{font-size:12px;letter-spacing:.065em;font-weight:700;text-transform:uppercase;color:#7e5926}
.topic{font-size:32px;line-height:1.65}article p{margin:7px 0 10px}.entry{border-top:1px solid #dee4dd;padding:12px 0}
.entry .ar{font-size:23px;color:#0f5146}.entry p{margin:4px 0 8px}.who,.note{font-size:14px;color:#43594e}
.who b{color:#21493f}.note,.issue{padding:10px 15px;background:#edf3ee;border-left:3px solid #508b78;margin:6px 0 12px}
.issue{background:#fff2dc;border-color:#ac6e22;color:#73471a}footer{font-size:13px;color:#596b62;margin:26px 0}
.end{font-size:13px;color:#587169;display:flex;gap:12px;justify-content:space-between;flex-wrap:wrap}
@media(max-width:560px){body{font-size:15px}header{margin-top:8px}header .ar{float:none;display:block;margin:6px 0}.entry .ar{width:100%}.topic{font-size:28px}.row{gap:4px}}
@media print{html,body{background:white;color:black;font-size:10pt;width:auto}header{background:white;color:#193e35;padding:5mm 0}
header .ar,header small{color:#745629}nav,.end a{display:none}article{margin:0 0 5mm;padding:4mm;break-inside:avoid}
.entry,.hd,.row{break-inside:avoid}a{text-decoration:none;color:inherit}.topic{font-size:20pt}.entry .ar{font-size:16pt}.who,.note{font-size:9pt}}
"""
CONTEXT = {"ibtida": "Début de lecture", "wasl": "Liaison", "waqf": "Arrêt", "both": "Liaison et arrêt", "transition": "Entre deux sourates"}
KIND = {"explicit_named":"Attribution nommée", "collective":"Groupe", "contextual_complement":"Autres lecteurs",
        "resolved_cross_reference":"Par renvoi", "general_rule_application":"Application d’une règle",
        "editorial_correction":"Correction du supplément", "implicit_context":"D’après le contexte"}
DEGREES = {"qasr":"qaṣr", "tawassut":"tawassuṭ", "ishba":"ishbāʿ"}


FIRST_JUZ = ((1, 1), (2, 141))


def verse_label(verse):
    return f"{verse[0]}:{verse[1]}"


def check_interval(db, start, end):
    """Only whole verses of the verified lexical index can delimit a reader copy."""
    for bound in (start, end):
        require(isinstance(bound, tuple) and len(bound) == 2 and
                all(type(i) is int and i > 0 for i in bound), "Borne invalide, indiquez une sourate et un verset")
    require(start <= end, "Le début de la plage dépasse sa fin")
    meta = read("sources/qul.json")
    limit = meta["lexical_coverage_through"]
    require(end <= number(limit), f"La couverture lexicale vérifiée s’arrête à {limit}")
    for bound in (start, end):
        require(verse_label(bound) in meta["location_sources"], f"Verset absent de l’index QUL · {verse_label(bound)}")
    expected = [(w, *pos) for w in meta["verified_locations"] if start <= (pos := number(w))[:2] <= end]
    sql = """SELECT location, surah, ayah, position FROM quran_words JOIN coverage USING(location)
             WHERE kind='word' AND (surah, ayah) BETWEEN (?, ?) AND (?, ?) ORDER BY surah, ayah, position"""
    actual = [tuple(row) for row in db.execute(sql, (*start, *end))]
    require(expected and actual == expected, "Index QUL incomplet ou incohérent pour la plage demandée")


def in_interval(words, start, end):
    """Keep the entire passage or exclude it, including joins across a boundary."""
    return bool(words) and all(start <= number(w)[:2] <= end for w in words)


def render(db, *, reader_id=None, through=None, start=None):
    """The general copy includes transitions. A reader copy selects anchored attributions only."""
    bounded = start is not None or through is not None
    if bounded:
        require(reader_id is not None, "Un périmètre individuel nécessite un rapporteur")
        if start is None:
            start = FIRST_JUZ[0]
        if through is None:
            through = number(read("sources/qul.json")["lexical_coverage_through"])
        check_interval(db, start, through)
    reg = read("registry/readers.json")
    imams = {r["id"]:r["name_en"] for r in reg["readings"]}
    readers = {r["id"]:r["name_en"]+" ʿan "+imams[r["reading_id"]] for r in reg["narrations"]}
    order = {k:i for i,k in enumerate(readers)}
    if reader_id is not None and reader_id not in readers:
        raise ValueError("Rapporteur inconnu")
    groups = defaultdict(lambda: defaultdict(list))
    for variant, kind, reader in db.execute("SELECT variant_id, kind, reader FROM associations ORDER BY variant_id, kind, reader"):
        if reader_id is None or reader_id == reader:
            groups[variant][kind].append(reader)
    records = [json.loads(t[0]) for t in db.execute("SELECT raw_record FROM book_passages")]
    if reader_id is not None:
        records = [t for t in records if t["words"] and
                   (not bounded or in_interval(t["words"], start, through)) and
                   any(t["id"]+".v"+str(j) in groups for j in range(1,len(t["variants"])+1))]
        if not records:
            raise ValueError("Aucune fiche pour cette sélection")
    records.sort(key=lambda t:(number(t["words"][0]) if t["words"] else (0,t["page"],0),t["page"],t["id"]))
    topics = {t["id"]:t["topic"] for t in records}
    sections = {}
    for t in records:
        key = ":".join(t["words"][0].split(":")[:2]) if t["words"] else "Transitions"
        sections.setdefault(key,[]).append(t)
    last = max((number(w) for r in records for w in r["words"]), default=(0,0))
    endpoint = f"{last[0]}:{last[1]}"
    heading = "Carnet de relecture"
    subtitle = f"Al-Fātiḥah et début d’al-Baqarah, jusqu’à {endpoint}. Chaque fiche renvoie à la page imprimée et à la section numérique de l’ouvrage de ʿAbd al-Fattāḥ al-Qāḍī."
    count = len(groups)
    if reader_id is not None:
        heading = readers[reader_id]
        scope = f"Jusqu’à {endpoint}"
        if (start, through) == FIRST_JUZ:
            scope = "Premier juzʾ · 1:1 à 2:141"
        elif bounded:
            scope = f"De {verse_label(start)} à {verse_label(through)}"
        subtitle = (scope+" · Seules les modalités rattachées à un mot et à cette transmission sont affichées. "
                    "La numérotation d’origine est conservée. Les notes communes peuvent citer d’autres lecteurs.")
        count = sum(t["id"]+".v"+str(j) in groups for t in records for j in range(1,len(t["variants"])+1))
    out = ['<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
           f'<title>Riyadul Qira’at · {h(heading)}</title><style>'+STYLE+'</style><body>',
           f'<header id="debut"><span class="ar" lang="ar" dir="rtl">رياض القراءات</span><small>AL-BUDŪR · 1981 &nbsp; / &nbsp; {h(__version__)}</small>',
           f'<h1>{h(heading)}</h1><p>{h(subtitle)}</p>',
           f'<small>{len(records)} FICHES &nbsp; · &nbsp; {count} MODALITÉS &nbsp; · &nbsp; RELECTURE HUMAINE EN ATTENTE</small></header>',
           '<nav><h2>Accéder aux fiches</h2><p>Le troisième nombre désigne le mot. Les passages avec plusieurs mots sont classés au premier repère. Seuls les versets ayant une fiche figurent dans ce sommaire.</p>']
    for i, key in enumerate(sections):
        out.append(f'<a href="#s{i}">{h(key)}</a>')
    out.append('<p>Les formulations sont des synthèses de travail. Une absence dans ce carnet ne permet pas de conclure à un accord. Les modalités liées se lisent avec leurs conditions. Pour une correction, relever l’identifiant en bas de fiche et le numéro de la modalité.</p></nav><main>')
    n = 0
    for i, (key, items) in enumerate(sections.items()):
        title = key if key=="Transitions" else ("Al-Fātiḥah" if key.startswith("1:") else "Al-Baqarah")+" · "+key
        out.append(f'<h3 id="s{i}">{h(title)}</h3>')
        for t in items:
            n += 1
            pid = t["id"]
            pos = " · ".join(t["words"]) or " → ".join(map(str,t.get("boundary",[]))) or "Règle générale"
            url = h(t.get("source_url") or "https://quranpedia.app/books/b57/"+t["section"]+".html")
            out.append(f'<article id="{h(pid)}"><div class="hd meta"><span>{n:03} &nbsp; / &nbsp; {h(pos)}</span><a href="{url}">Al-Budūr · p. {t["page"]}</a></div>')
            out.append(f'<h2 lang="ar" dir="rtl" class="topic">{h(t["topic"])}</h2><p>{h(t["locator"])}</p>')
            roles = t.get("named_scope") or t.get("mentioned_roles",[])
            if roles:
                names = " · ".join(readers.get(r,imams.get(r,r)) for r in roles)
                out.append('<p class="note"><b>Rappel sans détail local</b> · '+h(names)+'</p>')
            if t.get("issue"):
                out.append('<p class="issue"><b>À examiner</b> · '+h(t["issue"])+'</p>')
            for j, v in enumerate(t["variants"],1):
                vid = pid+".v"+str(j)
                if vid not in groups:
                    continue
                facets = v.get("facets",{})
                context = CONTEXT[v["context"]]+(" · khulf" if facets.get("khulf") else "")+(" · déduction" if facets.get("derived") else "")
                out.append(f'<div class="entry" id="{h(vid)}"><div class="row"><span class="lbl">{j:02} · {context}</span><bdi lang="ar" dir="rtl" class="ar">{h(v["ar"])}</bdi></div><p>{h(v["fr"])}</p>')
                if facets.get("entry") == "isolated":
                    out.append('<div class="who"><b>Mot pris isolément</b></div>')
                if facets.get("arid_basis",{}).get("derived"):
                    out.append('<div class="who"><b>Durées à l’arrêt</b> · déduction à partir de la p. 22</div>')
                if facets.get("requires_join") and facets.get("waqf_target"):
                    out.append('<div class="who"><b>Arrêt après liaison</b> · '+h(facets["waqf_target"])+'</div>')
                if facets.get("correction"):
                    ref_no = int(facets["correction"]["item"])
                    out.append(f'<p class="issue"><a href="https://quranpedia.app/books/b57/s35.html">Supplément · rectification n° {ref_no}</a> · Cette correction est distincte du texte d’al-Qāḍī.</p>')
                for kind, members in groups[vid].items():
                    names = ("Les vingt transmissions" if set(members)==set(readers) else
                             " · ".join(readers[r] for r in sorted(set(members),key=order.get)))
                    out.append(f'<div class="who"><b>{KIND[kind]}</b> &nbsp; {h(names)}</div>')
                for field, label in (("allowed_arid","ʿĀriḍ compatible"),("allowed_badal","Badal compatible")):
                    if facets.get(field):
                        degrees = facets[field]
                        values = " / ".join(str(DEGREES.get(v, v)) for v in degrees)
                        if all(isinstance(v, int) for v in degrees):
                            values += " temps"
                        out.append(f'<div class="who"><b>{label}</b> &nbsp; {h(values)}</div>')
                out.append('</div>')
            if t.get("note"):
                out.append('<p class="note">'+h(t["note"])+'</p>')
            if t.get("ref") and t["ref"] not in topics:
                out.append('<p>Renvoi au carnet général · '+h(t["ref"])+'</p>')
            elif t.get("ref"):
                ref = h(t["ref"])
                out.append(f'<p><a href="#{ref}">Voir la fiche liée · <bdi lang="ar" dir="rtl">{h(topics[t["ref"]])}</bdi> · {ref}</a></p>')
            out.append(f'<div class="end"><span>{h(pid)}</span><a href="#debut">Retour au sommaire ↑</a></div></article>')
    release_date = h(read("sources/manifest.json")["date"])
    out.append(f'</main><footer>Riyadul Qira’at · Projet co-conçu par Barrau et Aslam · {release_date}</footer></body></html>')
    return "\n".join(out)
