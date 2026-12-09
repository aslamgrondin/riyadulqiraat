"""Import privé d'un export JSON QUL identifié. Aucun accès réseau."""
from __future__ import annotations

import hashlib
import io
import json
import os
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import re
import tempfile
import unicodedata
import zipfile


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "sources" / "qul.json"
PRIVATE = ROOT / "sources" / "private" / "qul"
MAX_BYTES = 64 * 1024 * 1024
LOCATION = re.compile(r"[1-9][0-9]{0,2}:[1-9][0-9]{0,2}:[1-9][0-9]{0,2}")
INDEX_VERSION = "ar-search-1"


def search_key(text, level=1):
    """Deux projections de recherche, sans altérer la chaîne source."""
    if level not in (0, 1, 2):
        raise ValueError("Niveau de recherche hors limites.")
    if not level:
        return text
    # Niveau 1 conserve les hamzas et la petite alif, même décomposées.
    keep = "\u0653\u0654\u0655\u0670"
    value = "".join(c for c in unicodedata.normalize("NFC", text)
                    if c != "\u0640" and (c in keep or not unicodedata.category(c).startswith("M")))
    if level == 2:
        value = value.translate(str.maketrans("أإآٱؤئ", "ااااوي", keep))
    return value


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Clé JSON dupliquée dans l'export QUL.")
        result[key] = value
    return result


def _manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"), object_pairs_hook=_unique)


def _unpack(raw):
    """Ne jamais extraire une entrée sur disque ni lui emprunter un chemin."""
    if not raw.startswith(b"PK"):
        return raw
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            members = [x for x in archive.infolist() if not x.is_dir()]
            if len(members) != 1 or not members[0].filename.lower().endswith(".json"):
                raise ValueError("Le ZIP doit contenir exactement un fichier JSON.")
            member = members[0]
            if member.file_size > MAX_BYTES or member.flag_bits & 1:
                raise ValueError("Archive chiffrée ou taille non admise.")
            return archive.read(member)
    except (zipfile.BadZipFile, NotImplementedError) as err:
        raise ValueError("Archive QUL invalide ou non prise en charge.") from err


def _parse(payload):
    """Adaptateur de l'exporteur QUL ExportQuranWordScript, JSON par location."""
    data = json.loads(payload.decode("utf-8-sig"), object_pairs_hook=_unique)
    if not isinstance(data, dict) or not data:
        raise ValueError("Un objet JSON non vide, indexé par emplacement, est requis.")
    rows, seen = [], set()
    for location, record in data.items():
        if not LOCATION.fullmatch(location) or not isinstance(record, dict):
            raise ValueError("Clé d'emplacement ou structure QUL invalide.")
        parts = tuple(map(int, location.split(":")))
        if parts[0] > 114 or record.get("location") != location:
            raise ValueError(f"Localisation incohérente en {location}.")
        for field, expected in zip(("surah", "ayah", "word"), parts):
            if str(record.get(field)) != str(expected):
                raise ValueError(f"Composante {field} incohérente en {location}.")
        wid = record.get("id")
        if type(wid) is not int or wid < 1 or wid in seen:
            raise ValueError(f"Identifiant QUL invalide ou répété en {location}.")
        seen.add(wid)
        text = record.get("text")
        if not isinstance(text, str) or not text.strip() or "\ufffd" in text or "\x00" in text:
            raise ValueError(f"Texte manquant ou altéré en {location}.")
        text.encode("utf-8", "strict")
        # Aucune suppression, même pour les marqueurs non identifiés.
        token = text.strip().removeprefix("\u06dd").strip()
        if token.isdecimal():
            if int(token) != parts[1]:
                raise ValueError(f"Numéro de fin de verset incohérent en {location}.")
            kind = "marker"
        elif any(unicodedata.category(c).startswith("L") and
                 "ARABIC" in unicodedata.name(c, "") for c in text):
            kind = "word"
        else:
            kind = "unknown"
        rows.append((parts, location, text, kind))
    rows.sort()
    return rows


def _check(rows, manifest):
    """Valide la continuité sur les identifiants effectivement fournis."""
    last_s = last_a = last_w = 0
    count, ayahs = Counter(), 0
    needed = set(manifest["verified_locations"])
    last_kind = None
    for (s, a, w), key, _, kind in rows:
        if s != last_s:
            if s != last_s + 1:
                raise ValueError(f"Discontinuité de sourate avant {key}.")
            last_a = 0
        if a != last_a:
            if a != last_a + 1:
                raise ValueError(f"Discontinuité de verset avant {key}.")
            ayahs += 1
            last_w = 0
        if w != last_w + 1 or (last_w and last_kind == "marker"):
            raise ValueError(f"Position discontinue ou marqueur mal placé avant {key}.")
        if kind == "marker" and w == 1:
            raise ValueError(f"Verset sans contenu en {key}.")
        if kind == "word":
            needed.discard(key)
        count[kind] += 1
        last_s, last_a, last_w, last_kind = s, a, w, kind
    if last_s != 114:
        raise ValueError(f"Corpus incomplet, {last_s} sourates ordonnées sur 114.")
    if needed:
        raise ValueError(f"{len(needed)} clés lexicales témoins absentes ou non lexicales.")
    return {"surahs": last_s, "ayahs": ayahs, "locations": len(rows),
            "words": count["word"], "markers": count["marker"], "unknown": count["unknown"]}


def _load(source):
    path = Path(source)
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("Le fichier QUL dépasse la limite de cet adaptateur.")
    raw = path.read_bytes()
    manifest = _manifest()
    # MD5 sert ici uniquement à comparer le fichier au catalogue de l'éditeur.
    digest = hashlib.md5(raw, usedforsecurity=False).hexdigest()
    if digest != manifest["md5"]:
        raise ValueError("MD5 différent du catalogue QUL. Utiliser le téléchargement JSON "
                         "original sans le décompresser, ou vérifier sa nouvelle édition.")
    sha = hashlib.sha256(raw).hexdigest()
    if manifest.get("sha256") and manifest["sha256"] != sha:
        raise ValueError("L'empreinte SHA-256 diffère du manifeste de référence.")
    payload = _unpack(raw)
    rows = _parse(payload)
    report = _check(rows, manifest)
    report.update(resource_id=manifest["resource_id"], md5=digest, sha256=sha,
                  json_sha256=hashlib.sha256(payload).hexdigest(),
                  byte_count=len(raw), resource_updated_on=manifest["resource_updated_on"],
                  download_url=manifest["download_url"], index_version=INDEX_VERSION)
    return raw, rows, report


def _write(path, content):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(content)
        tmp.flush()
        os.fsync(tmp.fileno())
    try:
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def import_qul(source, *, dry_run=False, private_dir=None):
    """Vérifie tout avant activation. Le pointeur est la dernière écriture."""
    raw, _, report = _load(source)
    if dry_run:
        return {**report, "dry_run": True}
    directory = Path(private_dir) if private_dir is not None else PRIVATE
    directory.mkdir(parents=True, exist_ok=True)
    asset = directory / (report["sha256"] + ".raw")
    if asset.exists():
        if asset.read_bytes() != raw:
            raise ValueError("Fichier brut existant altéré, import suspendu.")
    else:
        _write(asset, raw)
    report["imported_at"] = datetime.now(timezone.utc).isoformat()
    _write(directory / "current.json", (json.dumps(report, indent=2) + "\n").encode())
    return report


def iter_installed(private_dir=None):
    """Fournit (location, texte Unicode exact, type), en ordre coranique."""
    directory = Path(private_dir) if private_dir is not None else PRIVATE
    pointer = directory / "current.json"
    if not pointer.exists():
        return
    receipt = json.loads(pointer.read_text(encoding="utf-8"), object_pairs_hook=_unique)
    sha = receipt.get("sha256") if isinstance(receipt, dict) else None
    if not isinstance(sha, str) or not re.fullmatch(r"[a-f0-9]{64}", sha):
        raise ValueError("Empreinte du fichier QUL local invalide.")
    _, rows, report = _load(directory / (sha + ".raw"))
    if report["sha256"] != sha or report["json_sha256"] != receipt.get("json_sha256"):
        raise ValueError("Le contenu QUL a changé depuis l'import.")
    for _, key, text, kind in rows:
        yield key, text, kind
