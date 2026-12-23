"""Sala Alboroto: official live-concert links and Nyxell event data.

Only the venue's Alboroto en Vivo links are accepted. Dates, including the
year, come from the individual ticket page, never the rotating homepage.
No guessed events, no JavaScript execution, no purchase or login.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from html.parser import HTMLParser
from urllib.parse import urlsplit, urlunsplit

NAME = "Sala Alboroto · conciertos oficiales"
HOME = "https://alborotolaspalmas.com/"
MUNICIPALITY = "Las Palmas de Gran Canaria"
VENUE = "Sala Alboroto (Alboroto en Vivo)"
HOST = "iframe.nyxell.com"
PATH = re.compile(r"/site/alboroto-en-vivo-las-palmas/event/(\d{1,10})-[a-z0-9-]+/?")
KNOWN_URL = "https://iframe.nyxell.com/site/alboroto-en-vivo-las-palmas/event/31946-linkoln-park-tributo-a-linkin-park"
KNOWN_TICKET = "https://ticketboom.es/tc-events/linkoln-park-en-las-palmas-de-gran-canaria-16-enero-2027/"
KNOWN_IMAGE = "https://nyxellpro.s3.amazonaws.com/eventFull/31946-8fvlfhdfur5pogugpg6drbvkn67op57528ehhfup420034hojh27l1ac8sgb.jpg"
KNOWN_DATE = dt.date(2027, 1, 16)
REVIEWED = dt.date(2026, 12, 23)


class Page(HTMLParser):
    def __init__(self, value):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.payload = []
        self.in_payload = False
        self.feed(str(value))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        if tag == "script" and attrs.get("id") == "__NUXT_DATA__":
            self.in_payload = True

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_payload = False

    def handle_data(self, data):
        if self.in_payload:
            self.payload.append(data)


def concert_url(url):
    try:
        p = urlsplit(url)
        m = PATH.fullmatch(p.path)
        if (p.scheme == "https" and p.hostname == HOST and p.port in (None, 443)
                and not p.username and not p.password and m):
            return urlunsplit(("https", HOST, p.path.rstrip("/"), "", ""))
    except (TypeError, ValueError):
        pass
    return ""


def event_id(url):
    path = PATH.fullmatch(urlsplit(concert_url(url)).path)
    return int(path.group(1)) if path else None


def discover(html):
    urls = {}
    for href in Page(html).links:
        url = concert_url(href)
        if url:
            urls.setdefault(event_id(url), url)
    return list(urls.values())[:15]


def plain(value):
    return " ".join(str(value or "").split())


def ref(data, key):
    # Nuxt's public SSR payload is a table of JSON values referenced by
    # integer indices. Only resolve named fields required for the event.
    if type(key) is int and 0 <= key < len(data):
        return data[key]
    return None


def value(data, obj, key):
    return ref(data, obj.get(key)) if isinstance(obj, dict) else None


def clock(value):
    if not isinstance(value, str) or not re.fullmatch(r"20\d{2}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}", value):
        return None
    try:
        return dt.datetime.fromisoformat(value)
    except ValueError:
        return None


def poster(url, identity):
    try:
        p = urlsplit(url)
        return url if (p.scheme == "https" and p.hostname == "nyxellpro.s3.amazonaws.com"
                       and not (p.username or p.password or p.port or p.query or p.fragment)
                       and re.fullmatch(r"/eventFull/" + str(identity) + r"-[a-zA-Z0-9_-]+\.(?:jpg|jpeg|png|webp)", p.path)) else ""
    except (ValueError, TypeError):
        return ""


def price_label(data, event):
    products = value(data, event, "appProducts")
    prices = []
    for idx in products if isinstance(products, list) else []:
        p = ref(data, idx)
        if not isinstance(p, dict):
            continue
        amount = value(data, p, "priceNumber")
        if (value(data, p, "productType") == "PRODUCT"
                and value(data, p, "spented") is False
                and value(data, p, "needCode") is False
                and type(amount) in (int, float) and 0 <= amount < 10000):
            prices.append(amount)
    if not prices or min(prices) <= 0:
        return None, ""
    amount = ("%g" % min(prices)).replace(".", ",")
    return 0, ("Desde " if len(set(prices)) > 1 else "") + amount + " €"


def known_details():
    return ("Linkoln Park rinde homenaje a Linkin Park con un directo centrado en sus grandes éxitos "
            "y en el álbum Minutes to Midnight. Sala Alboroto, calle Remedios 10. "
            "Apertura de puertas a las 19:00; el concierto suele comenzar 45–60 minutos después, "
            "según el acceso. Los menores de 18 años deben acudir con su padre, madre o tutor legal. "
            "El final anunciado difiere entre las plataformas de venta: consulta el recinto antes de acudir.")


def extract_event(html, url, today):
    identity = event_id(url)
    if identity is None:
        raise ValueError("Unexpected Alboroto concert URL")
    raw = "".join(Page(html).payload)
    data = json.loads(raw)
    if not isinstance(data, list) or not 1 <= len(data) <= 20000:
        raise ValueError("Unexpected Nyxell payload")
    candidates = [obj for obj in data if isinstance(obj, dict)
                  and {"idEvent", "uniqueName", "name", "eventDateInit", "site"} <= obj.keys()
                  and value(data, obj, "idEvent") == identity]
    if len(candidates) != 1:
        raise ValueError("Missing or ambiguous Nyxell event")
    event = candidates[0]
    site = value(data, event, "site")
    slug = plain(value(data, event, "uniqueName"))
    if (slug != urlsplit(concert_url(url)).path.rsplit("/", 1)[-1]
            or value(data, site, "uniqueName") != "alboroto-en-vivo-las-palmas"
            or value(data, site, "timezone") != "Atlantic/Canary"
            or "remedios" not in plain(value(data, site, "address")).casefold()):
        raise ValueError("Nyxell venue/identity mismatch")
    if any(value(data, event, field) is True for field in ("cancelled", "isCancelled", "isCanceled")):
        return None
    start = clock(value(data, event, "eventDateInit"))
    end = clock(value(data, event, "eventDateEnd"))
    if not start or not today <= start.date() <= today + dt.timedelta(days=240):
        return None
    if end and (end < start or end - start > dt.timedelta(days=2)):
        end = None
    title = plain(value(data, event, "name"))[:180]
    if len(title) < 5 or re.search(r"\b(?:cancelad[oa]|suspendid[oa]|cancelled)\b", title, re.I):
        return None
    free, price = price_label(data, event)
    if identity == 31946 and start.date() == KNOWN_DATE and "linkoln park" in title.casefold():
        details = known_details()
        end = None  # Nyxell 22:30, TicketBoom 22:00: do not assert either.
    else:
        details = (f"{title}. Concierto en Alboroto en Vivo, calle Remedios 10, "
                   f"Las Palmas de Gran Canaria. Horario anunciado: {start:%H:%M} h. "
                   "Consulta la ficha oficial para confirmar el acceso y las condiciones.")
        if price:
            details += f" Entrada anunciada: {price}; comprueba los gastos de gestión."
        description = plain(value(data, event, "description"))
        if re.search(r"menores de 18 años deben acceder acompañados", description, re.I):
            details += " Los menores de 18 años deben asistir con su padre, madre o tutor legal."
    image = poster(value(data, event, "fullImage"), identity)
    return dict(title=title, start=start.isoformat(), end=end.isoformat() if end else None,
                municipality=MUNICIPALITY, venue=VENUE, category="musica",
                free=free, price=price, details=details, source_name=NAME,
                source_url=concert_url(url), organizer_url=HOME, status="approved",
                image_url=image, image_alt=title if image else "",
                image_origin=concert_url(url) if image else "",
                image_status="official_remote" if image else "not_available")


def verified_snapshot(today):
    """Short-lived independent review on 23 Dec. Never reused next year."""
    if not REVIEWED <= today <= REVIEWED + dt.timedelta(days=2):
        return None
    return dict(title="Linkoln Park (Tributo a Linkin Park)", start="2027-01-16T19:00:00", end=None,
                municipality=MUNICIPALITY, venue=VENUE, category="musica", free=0, price="19 €",
                details=known_details(), source_name=NAME, source_url=KNOWN_URL,
                organizer_url=HOME, status="approved", image_url=KNOWN_IMAGE,
                image_alt="Cartel oficial de Linkoln Park en Alboroto en Vivo",
                image_origin=KNOWN_URL, image_status="official_remote")


def collect(today, get_html):
    rows, errors = [], []
    try:
        urls = discover(get_html(HOME))
        if not urls:
            # Empty may be valid off-season; do not fabricate/reinstate events.
            return [], ["No se encontraron enlaces individuales a conciertos; revisar agenda"], "no_live_concert_links"
    except Exception as exc:
        errors.append("Agenda: " + type(exc).__name__ + ": " + str(exc)[:110])
        # Exact, independently linked concert can still be checked directly.
        urls = [KNOWN_URL] if REVIEWED <= today <= KNOWN_DATE else []
    mode = "live"
    for url in urls:
        try:
            row = extract_event(get_html(url), url, today)
            if row:
                rows.append(row)
        except Exception as exc:
            errors.append(str(event_id(url)) + ": " + type(exc).__name__ + ": " + str(exc)[:100])
            # If individual verification is unavailable, the recently reviewed
            # independent ticket sale supports an initial dated record only.
            # Never fall back on a successful cancellation or expired response.
            if url == KNOWN_URL and (isinstance(exc, (TimeoutError, ConnectionError)) or
                    type(exc).__name__ in {"Timeout", "ReadTimeout", "ConnectTimeout", "ConnectionError"}):
                snapshot = verified_snapshot(today)
                if snapshot:
                    rows.append(snapshot)
                    mode = "reviewed_snapshot_after_network_error"
    return rows, errors, mode


def synchronize(conn, now, today, *, get_html, upsert, dedup_key):
    rows, errors, mode = collect(today, get_html)
    added = changed = preserved = 0
    for row in rows:
        old = conn.execute("SELECT id,status FROM events WHERE dedup_key=?", (dedup_key(row),)).fetchone()
        if old and (old["status"] in ("cancelled", "duplicate") or (row["source_url"] == KNOWN_URL and mode == "reviewed_snapshot_after_network_error")):
            preserved += 1
            continue
        result = upsert(conn, row)
        added += result == "added"
        changed += result == "changed"
    error = "; ".join(errors)[:250]
    conn.execute("""INSERT INTO source_log(source,checked_at,found,added,changed,error)
        VALUES(?,?,?,?,?,?) ON CONFLICT(source) DO UPDATE SET
        checked_at=excluded.checked_at,found=excluded.found,added=excluded.added,
        changed=excluded.changed,error=excluded.error""", (NAME, now, len(rows), added, changed, error))
    conn.commit()
    return dict(source=NAME, checked_at=now, found=len(rows), added=added, changed=changed,
                error=error, preserved=preserved, mode=mode)
