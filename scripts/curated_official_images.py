"""Apply carefully audited original media to the daily event export.

Each entry must match the same stable SQLite ID, original event title and
source URL. A new event never inherits someone else's image by matching
only an organizer or news index. Do not create stock images.
"""
from __future__ import annotations
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "data" / "official_event_images.json"

ALLOWED_IMAGE_HOSTS = frozenset({
    "auditorioalfredokraus.es", "teatroperezgaldos.es",
    "salainsulardeteatro.com", "teatrocuyas.com",
    "eventos.santabrigida.es", "lpacultura.com",
    "cdn.prod.website-files.com", "tejeda.eu", "valleseco.es",
    "santamariadeguia.es", "api.sociedadfilarmonicalpgc.com",
    "www.centroscomerciales.elcorteingles.es",
    "teror.es", "www.galdar.es", "www.maspalomas.com",
    "www.santaluciagc.com", "www.telde.es", "www.arucas.org", "lpabibliotecas.com",
    "www.eventosgrancanaria.com", "www.valsequillogc.es", "ingenio.es",
    "rociomolina.net", "www.labaldufateatre.com", "jesuscarmona.com"
})
DISALLOWED = ("og-image.jpg", "cache_favicon", "favicon",
              "placeholder", "sin-imagen", "img-share", "/logos/", "/icons/")


def validated(record):
    try:
        uri = urlsplit(str(record["image_url"]))
        if (uri.scheme != "https" or uri.hostname not in ALLOWED_IMAGE_HOSTS
                or uri.username or uri.password or len(record["image_url"]) > 700):
            return False
        if uri.hostname == "www.centroscomerciales.elcorteingles.es" and (
            not uri.path.startswith("/centroscomerciales/uploads/events/") or
            record.get("image_origin") != record.get("source_url") or
            not record["source_url"].startswith("https://www.centroscomerciales.elcorteingles.es/centroscomerciales/")):
            return False
        # Cross-source recoveries and municipal cover assets require a matching
        # first-party evidence page, not merely a trusted host.
        if uri.hostname == "www.eventosgrancanaria.com" and (
            not re.fullmatch(r"/controlpanel/files/gridfs/[0-9a-f]{24}", uri.path) or
            not str(record.get("image_origin", "")).startswith("https://www.eventosgrancanaria.com/event/")):
            return False
        reviewed_media = {
            "www.valsequillogc.es": ("/ayto3/wp-content/uploads/2026/12/", "https://www.valsequillogc.es/ayto3/"),
            "ingenio.es": ("/wp-content/uploads/2026/11/", "https://ingenio.es/wp-content/uploads/2026/11/"),
            "rociomolina.net": ("/wp-content/uploads/", "https://rociomolina.net/calentamiento/"),
            "www.labaldufateatre.com": ("/es/wp-content/uploads/sites/2/", "https://www.labaldufateatre.com/es/espectacles/fantasmas-de-guerra/"),
            "jesuscarmona.com": ("/wp-content/uploads/", "https://jesuscarmona.com/tentativo/"),
        }
        if uri.hostname in reviewed_media:
            prefix, origin = reviewed_media[uri.hostname]
            evidence = str(record.get("image_origin", ""))
            if not uri.path.startswith(prefix) or not evidence.startswith(origin) or uri.query or uri.fragment:
                return False
        if any(term in uri.path.lower() for term in DISALLOWED):
            return False
        if not str(record["source_url"]).startswith("https://"):
            return False
        return bool(str(record["title"]).strip() and isinstance(record["id"], int))
    except (KeyError, TypeError, ValueError):
        return False


def apply(events, path=AUDIT):
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        records = raw.get("items", [])
    except (OSError, json.JSONDecodeError):
        return 0
    media = {item["id"]: item for item in records if validated(item)}
    changed = 0
    for e in events:
        m = media.get(e["id"])
        if not m or e.get("image_url") or e["title"] != m["title"] or e["source_url"] != m["source_url"]:
            continue
        for key in ("image_url", "image_alt", "image_origin", "image_status"):
            e[key] = m[key]
        changed += 1
    return changed
