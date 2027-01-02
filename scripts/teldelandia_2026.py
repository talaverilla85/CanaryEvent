"""Reviewed official Teldelandia 2026–27 programme, bounded to this season.

Keep the manual PDF evidence separate from general AI-derived PDF candidates:
no fabricated session times, venues, admission or dates. The programme and
specific later organizer announcements were independently checked. Retain
existing event IDs and source evidence; withhold only exact known duplicates.
"""
from pathlib import Path
import datetime as dt
import hashlib
import json
import re
import unicodedata

import venue_quality

SOURCE = "Ayuntamiento de Telde · Teldelandia 2026"
DATA = Path(__file__).resolve().parents[1] / "data/teldelandia_2026.json"


def norm(value):
    value = unicodedata.normalize("NFKD", str(value or "").casefold())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in value if not unicodedata.combining(c))).strip()


def matches(old, row):
    titles = {norm(row["title"]), *(norm(a) for a in row["aliases"])}
    if norm(old["title"]) not in titles or old["start"][:10] != row["start"][:10]:
        return False
    if "T" in old["start"] and "T" in row["start"] and old["start"][11:16] != row["start"][11:16]:
        return False
    return (norm(old["venue"]) == norm(row["venue"])
            or not venue_quality.named_venue(old)
            or (row["preferred_id"] == 1311 and norm(old["venue"]) == "zona comercial de san gregorio"))


def synchronize(conn, now, today, *, upsert, fetch_pdf=None):
    today = dt.date.fromisoformat(today) if isinstance(today, str) else today
    result = dict(source=SOURCE, checked_at=now, found=0, added=0, changed=0,
                  error="", excluded_ids=[], pending_schedule=0)
    if not dt.date(2026, 11, 27) <= today <= dt.date(2027, 1, 11):
        return result
    doc = json.loads(DATA.read_text(encoding="utf-8"))
    if fetch_pdf is not None:
        try:
            content = fetch_pdf(doc["pdf"])
        except Exception as exc:
            # The already reviewed official edition remains valid evidence;
            # report the unavailable refresh instead of silently claiming it.
            result["error"] = "No se pudo comprobar el PDF oficial: " + type(exc).__name__
        else:
            if hashlib.sha256(content).hexdigest() != doc["pdf_sha256"]:
                result["error"] = "El PDF oficial ha cambiado; revisar la nueva edición antes de importar"
                return result
    current_day = today.isoformat()
    result["pending_schedule"] = sum((p.get("end") or p["start"])[:10] >= current_day for p in doc["pending"])
    excluded = set()
    seen_titles = set()
    for row in doc["rows"]:
        if (row["end"] or row["start"])[:10] < current_day:
            continue
        result["found"] += 1
        olds = [dict(old) for old in conn.execute(
            "SELECT * FROM events WHERE municipality=? AND substr(start,1,10)=?",
            ("Telde", row["start"][:10]))]
        exact = [old for old in olds if matches(old, row)]
        approved = [old for old in exact if old["status"] == "approved"]
        # Never reinstate a rejected/cancelled candidate using an old brochure.
        if not approved and exact:
            continue
        evidence = row["source_url"]
        details = row["details"] + (" Fuente: programa Teldelandia 2026, pág. " + str(row["page"]) + ".")
        if approved:
            old = min(approved, key=lambda a: (a["id"] != row["preferred_id"],
                                               not venue_quality.named_venue(a), a["id"]))
            # A separately verified same-day end time may be more precise.
            start = row["start"] if "T" in row["start"] else (
                old["start"] if row["end"] is None and "T" in old["start"] else row["start"])
            updates = {"start": start, "end": row["end"] or old["end"],
                       "venue": row["venue"],
                       "details": details,
                       "organizer_url": evidence if evidence != doc["source"] else
                           (old["organizer_url"] or evidence)}
            if row["free"] is not None:
                updates.update(free=row["free"], price=row["price"])
            if (row["image_url"] or not old["image_url"] or
                    old["image_url"] == "https://teldecultura.org/wp-content/uploads/2026/11/WhatsApp-Image-2026-11-24-at-14.02.47.jpeg"):
                updates.update(image_url=row["image_url"] or doc["poster"],
                               image_alt=("Cartel oficial de " + row["title"] if row["image_url"] else
                                          "Imagen del programa oficial Teldelandia 2026"),
                               image_origin=evidence if row["image_url"] else doc["source"], image_status="official_remote")
            if any(old[key] != value for key, value in updates.items()):
                conn.execute("UPDATE events SET " + ",".join('"' + k + '"=?' for k in updates) +
                             ",updated_at=?,last_seen=? WHERE id=?",
                             (*updates.values(), now, now, old["id"]))
                result["changed"] += 1
            else:
                conn.execute("UPDATE events SET last_seen=? WHERE id=?", (now, old["id"]))
            excluded.update(other["id"] for other in approved if other["id"] != old["id"])
        else:
            event = {k: row[k] for k in ("title", "start", "end", "venue", "category", "free", "price")}
            event.update(municipality="Telde", details=details, source_name=SOURCE, source_url=evidence,
                         status="approved", organizer_url=evidence, image_url=row["image_url"] or doc["poster"],
                         image_alt=("Cartel oficial de " + row["title"] if row["image_url"] else
                                    "Imagen del programa oficial Teldelandia 2026"),
                         image_origin=evidence, image_status="official_remote")
            outcome = upsert(conn, event)
            if outcome in ("added", "changed"):
                result[outcome] += 1
        seen_titles.add(norm(row["title"]))
    # The circuit and Cabildo stale copies place Vocal Siete at the same theatre/day
    # as Christmas & Soul. The theatre/ticket programme confirms 12 December.
    # Preserve the source record for audit; never suppress unrelated shows.
    if current_day <= "2026-12-18" and ("vs radio vocal siete" in seen_titles or current_day > "2026-12-12"):
        for r in conn.execute("""SELECT id,title,start,venue FROM events WHERE municipality='Telde'
            AND status='approved' AND source_url IN (?,?) AND start LIKE '2026-12-18%'""",
            ("https://artesescenicasgrancanaria.com/evento-889-vs-radio-vocal.html",
             "https://www.eventosgrancanaria.com/event/E-20261218-0012/vs-radio-vocal-siete")):
            if norm(r["title"]) == "vs radio vocal siete" and norm(r["venue"]) == "teatro municipal juan ramon jimenez":
                excluded.add(r["id"])
    result["excluded_ids"] = sorted(excluded)
    return result
