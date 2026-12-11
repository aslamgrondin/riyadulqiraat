"""Compare the ordered operations of two transmissions in one context."""
from .core import _lookup, query, require

DEFAULT_READER = "hafs-an-asim"


def compare(db, *, word, reader, context, against=DEFAULT_READER, mode="all", passage=None, category=None):
    """Keep distinct passages apart. Missing evidence cannot imply agreement."""
    cache = _lookup(db)
    require(word, "Préciser un mot QUL")
    require(context in ("wasl", "waqf", "ibtida"), "Préciser le contexte de lecture")
    require(mode in ("mentions", "references", "all"), "Mode inconnu")
    require(reader != against and all(x in cache[2]["all"] for x in (reader, against)),
            "Choisir deux transmissions précises et distinctes")
    data = query(db, word=word, context=context, mode=mode, passage=passage, category=category, _cache=cache)
    groups = {}
    for row in data["associations"]:
        part = groups.setdefault(row["passage_id"], {
            k: row[k] for k in ("passage_id", "topic", "words", "page", "category", "source_url")
        })
        for key, target in (("left", reader), ("right", against)):
            options = part.setdefault(key, [])
            if row["reader"] == target:
                options.append({k: row[k] for k in ("variant_id", "ops", "facets", "kind", "ar", "fr")})
    items = [groups[k] for k in sorted(groups)]
    for item in items:
        left, right = [{tuple(r["ops"]) for r in item[key]} for key in ("left", "right")]
        if not left or not right:
            status = "insufficient_evidence"
        elif left == right:
            status = "same_ops"
        elif left & right:
            status = "overlapping_ops"
        else:
            status = "different_ops"
        item["comparison"] = status
    return {"word": word, "context": context, "mode": mode, "reader": reader, "against": against,
            "coverage_status": data["coverage_status"], "scientifically_validated": False,
            "items": items, "comparison_basis": "ordered_operations_per_passage"}
