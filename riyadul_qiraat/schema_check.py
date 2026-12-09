"""Vérification locale du sous-ensemble de passage.schema.json, sans réseau.

Ce module ne remplace pas un validateur JSON Schema général. Il accepte les
objets, chaînes, entiers et listes du pilote, les énumérations de chaînes,
les motifs ASCII ancrés et l'unicité des listes de chaînes. Tout nouveau
mot-clé de validation nécessite un contrôle explicite avant utilisation.
Les propriétés additionnelles restent autorisées par le schéma. Les références,
l'ordre des clés QUL et le sens des attributions sont contrôlés ailleurs.
"""
import json
from functools import cache
from pathlib import Path
import re


_PATH = Path(__file__).resolve().parents[1] / "schemas" / "passage.schema.json"
_KEYS = {
    "object": {"properties", "required"},
    "array": {"items", "minItems", "maxItems", "uniqueItems"},
    "string": {"minLength", "pattern"},
    "integer": {"minimum", "maximum"},
    None: set(),  # Les énumérations du pilote n'ont pas de type explicite.
}


def _check_subset(rule, path="$"):
    kind = rule.get("type")
    if kind not in _KEYS:
        raise ValueError(f"{path} : type de schéma inconnu {kind!r}")
    extra = rule.keys() - _KEYS[kind] - {"type", "enum", "title", "$schema"}
    if extra:
        raise ValueError(f"{path} : mots-clés non pris en charge {sorted(extra)}")
    if "enum" in rule and not all(isinstance(s, str) for s in rule["enum"]):
        raise ValueError(f"{path} : seules les énumérations de chaînes sont prises en charge")
    if "pattern" in rule:
        pattern = rule["pattern"]
        if not (pattern.isascii() and pattern.startswith("^") and pattern.endswith("$")):
            raise ValueError(f"{path} : motif ASCII ancré requis")
        re.compile(pattern)
    if rule.get("uniqueItems") and rule.get("items", {}).get("type") != "string":
        raise ValueError(f"{path} : unicité limitée aux chaînes")
    for key, child in rule.get("properties", {}).items():
        _check_subset(child, f"{path}.{key}")
    if "items" in rule:
        _check_subset(rule["items"], path + "[]")


@cache
def _schema():
    rule = json.loads(_PATH.read_text(encoding="utf-8"))
    _check_subset(rule)
    return rule


def _validate(value, rule, path):
    def check(ok, reason):
        if not ok:
            raise ValueError(f"{path} : {reason}")

    if "enum" in rule:
        check(value in rule["enum"], "valeur hors énumération")
    kind = rule.get("type")
    if kind == "object":
        check(isinstance(value, dict), "objet attendu")
        for key in rule.get("required", ()):
            check(key in value, f"champ obligatoire absent ({key})")
        for key, child in rule.get("properties", {}).items():
            if key in value:
                _validate(value[key], child, f"{path}.{key}")
    elif kind == "array":
        check(isinstance(value, list), "liste attendue")
        check(len(value) >= rule.get("minItems", 0), "liste trop courte")
        if "maxItems" in rule:
            check(len(value) <= rule["maxItems"], "liste trop longue")
        if "items" in rule:
            for index, item in enumerate(value):
                _validate(item, rule["items"], f"{path}[{index}]")
        if rule.get("uniqueItems"):
            check(len(set(value)) == len(value), "doublon dans la liste")
    elif kind == "string":
        check(isinstance(value, str), "chaîne attendue")
        check(len(value) >= rule.get("minLength", 0), "chaîne trop courte")
        if "pattern" in rule:
            check(re.fullmatch(rule["pattern"], value, re.ASCII), "format invalide")
    elif kind == "integer":
        # JSON Schema accepte 1.0, mais true n'est jamais un entier JSON.
        check(type(value) is int or (type(value) is float and value.is_integer()),
              "entier attendu")
        if "minimum" in rule:
            check(value >= rule["minimum"], "inférieur au minimum")
        if "maximum" in rule:
            check(value <= rule["maximum"], "supérieur au maximum")


def validate_record(record):
    """Lève ValueError avec le chemin du premier écart, sans modifier la fiche."""
    identifier = record.get("id") if isinstance(record, dict) else None
    _validate(record, _schema(), f"{identifier} $" if isinstance(identifier, str) else "$")
