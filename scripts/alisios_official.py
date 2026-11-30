"""Official Alisios WordPress calendar: dated events and original remote images.

The visible /cat/novedades/ page may be cached, while WordPress REST posts
contain recent official announcements. Read only the public, robots-permitted
REST endpoint. Extract specific scheduled activities from the official body;
never infer a season's opening date from weekly hours or market promotions.
Image URLs remain on vivealisios.com (no download/upload to Drive).

As of 30 Nov 2026 the full Christmas article supplies precise December
concerts and 2–5 January Three Kings sessions. It lists generic weekly
hours for Santa's house, the train and workshops without a definite season
start/end, and a market without hours: these are intentionally not invented.
"""
from __future__ import annotations

import datetime as dt
import html
import re
import unicodedata
from requests.exceptions import HTTPError
from urllib.parse import urlsplit
from bs4 import BeautifulSoup

NAME = "Centro Comercial Alisios · Programación oficial"
VENUE = "Centro Comercial Alisios"
MUNICIPALITY = "Las Palmas de Gran Canaria"
BASE = "https://www.vivealisios.com"
POSTS_URL = (
    BASE + "/wp-json/wp/v2/posts?"
    "categories=105&per_page=35&orderby=date&order=desc"
    "&_fields=id,date,modified,status,link,title,content,categories,featured_media"
)
WEEKDAYS = {
    "lunes": 0, "martes": 1, "miercoles": 2, "jueves": 3,
    "viernes": 4, "sabado": 5, "domingo": 6
}
MONTHS = {"diciembre": 12, "enero": 1}
WEEKDAY_RE = r"(?:lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo)"
CLOCK_RE = r"([01]?\d|2[0-3]):([0-5]\d)"
SINGLE_CONCERT = re.compile(
    r"(?P<name>[^:]{6,120}):\s*"
    r"(?P<weekday>" + WEEKDAY_RE + r")\s+(?P<day>\d{1,2})\s+"
    r"de\s+(?P<month>diciembre|enero)\s+a\s+las\s+"
    r"(?P<hour>\d{1,2}:\d{2})\s*h?\b", re.I
)
TUBA = re.compile(
    r"(?P<day>\d{1,2})\s+de\s+(?P<month>diciembre|enero)\s+de\s+"
    r"(?P<start>\d{1,2}:\d{2})\s*h?\s+a\s+"
    r"(?P<end>\d{1,2}:\d{2})\s*h?", re.I
)
SLOTS = re.compile(
    r"(?P<start>\d{1,2}:\d{2})\s*h?\s+a\s+"
    r"(?P<end>\d{1,2}:\d{2})\s*h?", re.I
)
REYES_DAYS = re.compile(
    r"(?P<weekday>" + WEEKDAY_RE + r")\s+(?P<day>\d{1,2})\b", re.I
)
BAD_POST = re.compile(r"\b(?:hacked by|greetz:|casino bonus|cryptocurrency giveaway)\b", re.I)


def normalized(value):
    text = unicodedata.normalize("NFD", str(value or "")).casefold()
    return "".join(ch for ch in text if not unicodedata.combining(ch))


def plain(value):
    return " ".join(BeautifulSoup(html.unescape(str(value or "")), "html.parser")
                    .get_text(" ", strip=True).split())


def safe_url(value, *, image=False):
    """Fixed official host and predictable public paths, never proxy arbitrary URLs."""
    try:
        p = urlsplit(str(value or ""))
        if p.scheme != "https" or p.hostname != "www.vivealisios.com" or (
                p.username or p.password or p.port or p.query or p.fragment):
            return ""
        if image:
            if (not p.path.startswith("/wp-content/uploads/") or
                    not re.search(r"\.(?:jpg|jpeg|png|webp)$", p.path, re.I)):
                return ""
        elif (p.path.startswith("/wp-json/") or p.path == "/" or
              not p.path.endswith("/")):
            return ""
        return p.geturl()
    except ValueError:
        return ""


def official_image(soup):
    """A real photo inside the article, not the site logo or unrelated media."""
    for tag in soup.select("img[src]"):
        image = safe_url(tag.get("src"), image=True)
        if image:
            return image
    return ""


def post_years(date_str):
    """Anchor month/year to the publication date, never to today's date."""
    try:
        published = dt.date.fromisoformat(str(date_str)[:10])
    except ValueError:
        return None
    if published.month >= 9:
        return published.year, published.year + 1
    if published.month <= 2:
        return published.year - 1, published.year
    return published.year, published.year + 1


def verified_day(day, month, expected_weekday, december_year, january_year):
    month_num = MONTHS.get(normalized(month))
    if not month_num:
        return None
    try:
        actual = dt.date(december_year if month_num == 12 else january_year,
                         month_num, int(day))
    except ValueError:
        return None
    if expected_weekday is not None:
        weekday = WEEKDAYS.get(normalized(expected_weekday))
        if weekday is None or actual.weekday() != weekday:
            return None
    return actual


def verified_clock(value):
    if not re.fullmatch(r"\d{1,2}:\d{2}", str(value or "")):
        return ""
    hour, minute = map(int, value.split(":"))
    return f"{hour:02d}:{minute:02d}" if hour < 24 and minute < 60 else ""


def extract_posts(posts, today):
    """Return only exact future occurrences explicitly supported by official text.

    Articles that mention merely 'December' or recurring weekdays without a
    verified programme start/end produce no invented daily events.
    """
    if not isinstance(posts, list) or len(posts) > 100:
        raise ValueError("Invalid WordPress posts payload")
    if isinstance(today, str):
        today = dt.date.fromisoformat(today)
    if not isinstance(today, dt.date):
        raise ValueError("Invalid current date")
    out = []
    for post in posts:
        if not isinstance(post, dict) or post.get("status", "publish") != "publish":
            continue
        if not isinstance(post.get("id"), int) or post["id"] <= 0 or (
                105 not in post.get("categories", []) and
                107 not in post.get("categories", [])):
            continue
        source_url = safe_url(post.get("link"))
        years = post_years(post.get("date", ""))
        if not source_url or not years:
            continue
        published = dt.date.fromisoformat(str(post["date"])[:10])
        if published > today + dt.timedelta(days=1) or (
                today - published).days > 150:
            continue
        rendered = (post.get("content") or {}).get("rendered", "")
        if not isinstance(rendered, str) or not 50 <= len(rendered) <= 150_000:
            continue
        title = plain((post.get("title") or {}).get("rendered", ""))
        if BAD_POST.search(title + " " + plain(rendered)[:300]):
            continue
        soup = BeautifulSoup(rendered, "html.parser")
        picture = official_image(soup)
        dec_year, jan_year = years
        section = ""
        seen = set()

        def add(title_value, day, start_time, end_time, category, explicit_hours):
            if (not day or day < today or day > today + dt.timedelta(days=180)
                    or not start_time or (end_time and end_time <= start_time)):
                return
            key = (day, title_value)
            if key in seen:
                return
            seen.add(key)
            day_text = f"{day.day} de {'diciembre' if day.month == 12 else 'enero'} de {day.year}"
            schedule = ("Horario anunciado: " + explicit_hours + ". ") if explicit_hours else (
                f"Hora anunciada: {start_time} h. ")
            details = (
                f"{title_value}, anunciado en el programa oficial de Navidad del "
                f"Centro Comercial Alisios en Tamaraceite, Las Palmas de Gran Canaria. "
                f"Fecha confirmada: {day_text}. " + schedule +
                "La organización publica esta actividad y sus horarios en la noticia "
                "original. Comprueba los requisitos de acceso y posibles cambios "
                "de la programación en la fuente oficial antes de acudir."
            )
            out.append({
                "title": f"{title_value} · Navidad en Alisios",
                "start": day.isoformat() + "T" + start_time + ":00",
                "end": (day.isoformat() + "T" + end_time + ":00") if end_time else None,
                "municipality": MUNICIPALITY, "venue": VENUE,
                "category": category, "free": None, "price": "",
                "details": details, "source_name": NAME, "source_url": source_url,
                "organizer_url": BASE + "/", "status": "approved",
                "image_url": picture,
                "image_origin": source_url if picture else "",
                "image_status": "official_remote" if picture else "",
                "image_alt": f"Imagen oficial de Navidad del Centro Comercial Alisios" if picture else ""
            })

        # The WordPress post includes semantic <p> headings and separate <li>
        # slots. Parsing its actual nodes preserves the association between
        # each event and its own session(s), instead of guessing from a teaser.
        for node in soup.select("p, li"):
            text = " ".join(node.get_text(" ", strip=True).split())
            if not text:
                continue
            folded = normalized(text)
            if node.name == "p":
                section = ("coros" if "coros de colegios" in folded
                           else "tuba" if "concierto de tuba christmas" in folded
                           else "reyes" if ("reyes magos" in folded and
                                           "visita" in folded)
                           else "")
                continue
            if section == "coros":
                m = SINGLE_CONCERT.search(text)
                if not m:
                    continue
                day = verified_day(m["day"], m["month"], m["weekday"],
                                   dec_year, jan_year)
                clock = verified_clock(m["hour"])
                name = plain(m["name"]).strip(":- ")
                if not name or not re.search(r"concierto|coro", normalized(name)):
                    continue
                add(name, day, clock, None, "musica", "")
            elif section == "tuba":
                m = TUBA.search(text)
                if not m:
                    continue
                day = verified_day(m["day"], m["month"], None, dec_year, jan_year)
                start, end = verified_clock(m["start"]), verified_clock(m["end"])
                add("Concierto Tuba Christmas", day, start, end, "musica",
                    f"{start}–{end}" if start and end else "")
            elif section == "reyes":
                if "de enero" not in folded:
                    continue
                heading, sep, hours = text.partition(":")
                if not sep or not re.search(r"de enero", normalized(heading)):
                    continue
                slots = [(verified_clock(m["start"]), verified_clock(m["end"]))
                         for m in SLOTS.finditer(hours)]
                if not slots or any(not a or not b or b <= a for a, b in slots):
                    continue
                if len(slots) > 3 or any(slots[i][1] > slots[i+1][0]
                                         for i in range(len(slots)-1)):
                    continue
                hours_label = ", ".join(f"{a}–{b}" for a,b in slots)
                for d in REYES_DAYS.finditer(heading):
                    day = verified_day(d["day"], "enero", d["weekday"],
                                       dec_year, jan_year)
                    add("Visita de los Reyes Magos", day, slots[0][0],
                        slots[-1][1], "familia", hours_label)
    return sorted(out, key=lambda e: (e["start"], e["title"]))



# Approved 2026–27 programme verified directly from the organiser's article
# on 30 November 2026. A hosted GitHub Actions runner receives HTTP 403 for
# REST even though the same endpoint responds 200 elsewhere. Do NOT bypass
# their source restrictions. This small, audited seasonal snapshot preserves
# seven dated activities until the 2027 season ends. The ordinary live REST
# extractor stays enabled and wins whenever its official feed is accessible.
VERIFIED_2026_SOURCE = "https://www.vivealisios.com/la-magia-esta-en-el-aire/"
VERIFIED_2026_POST_DATE = "2026-11-25T13:57:01"
VERIFIED_2026_IMAGE = (
    "https://www.vivealisios.com/wp-content/uploads/2026/11/"
    "campananavidad900x600.jpg"
)
VERIFIED_2026_HTML = """<div>
 <img src="https://www.vivealisios.com/wp-content/uploads/2026/11/campananavidad900x600.jpg">
 <p>Coros de colegios:🎶</p>
 <ul><li>Concierto del colegio Hispano Inglés: martes 15 de diciembre a las 18:00h</li>
     <li>Coro del Liceo Francés: miércoles 16 de diciembre a las 19:00h</li></ul>
 <p>Concierto de Tuba Christmas:🎼</p>
 <ul><li>29 de diciembre de 13:00h a 14:00h</li></ul>
 <p>Visita de sus majestades, los Reyes Magos de Oriente:</p>
 <ul><li>Sábado 2, domingo 3 y lunes 4 de enero: de 11:30h a 14:00h y de 16:30h a 20:30h</li>
     <li>Martes 5 de enero: de 11:30h a 14:00h</li></ul>
</div>"""


def verified_2026_snapshot(today):
    """Season-limited, source-audited fallback; no invented future programmes."""
    if isinstance(today, str):
        today = dt.date.fromisoformat(today)
    if not (dt.date(2026, 11, 25) <= today <= dt.date(2027, 1, 5)):
        return []
    return extract_posts([{
        "id": 24203, "date": VERIFIED_2026_POST_DATE,
        "status": "publish", "categories": [105, 107],
        "link": VERIFIED_2026_SOURCE,
        "title": {"rendered": "La Magia Está en el Aire"},
        "content": {"rendered": VERIFIED_2026_HTML}
    }], today)


def official_403(error):
    """Only recognize an actual HTTP 403 response from the official feed."""
    return isinstance(error, HTTPError) and (
        getattr(getattr(error, "response", None), "status_code", None) == 403)

def synchronize(conn, now, today, upsert, fetch_json):
    """Prefer live official REST; use only the verified 2026 snapshot on HTTP 403."""
    found = added = changed = checked = 0
    error = ""
    mode = "live_api"
    try:
        try:
            posts = fetch_json(POSTS_URL)
            if not isinstance(posts, list) or not posts:
                raise RuntimeError("The official WordPress API returned no articles")
            checked = len(posts)
            entries = extract_posts(posts, today)
        except Exception as exc:
            if not official_403(exc):
                raise
            # This is not a request from a different IP, a mirrored URL or a
            # different User-Agent. Honor the 403. Only publish original facts
            # previously reviewed from this specific dated 2026 source.
            entries = verified_2026_snapshot(today)
            mode = "verified_2026_snapshot"
            error = "HTTP 403 on official REST feed; fixed 2026–27 programme used, not live extraction"
        # Preserve consistent SQLite state even if an individual upsert fails.
        conn.execute("SAVEPOINT alisios_import")
        try:
            for row in entries:
                outcome = upsert(conn, row)
                found += 1
                added += int(outcome == "added")
                changed += int(outcome == "changed")
        except Exception:
            conn.execute("ROLLBACK TO SAVEPOINT alisios_import")
            found = added = changed = 0
            raise
        finally:
            conn.execute("RELEASE SAVEPOINT alisios_import")
    except Exception as exc:
        error = type(exc).__name__ + ": " + str(exc)[:180]
    conn.execute("""INSERT INTO source_log(source,checked_at,found,added,changed,error)
        VALUES(?,?,?,?,?,?) ON CONFLICT(source) DO UPDATE SET
        checked_at=excluded.checked_at,found=excluded.found,
        added=excluded.added,changed=excluded.changed,error=excluded.error""",
        (NAME, str(now), found, added, changed, error))
    conn.commit()
    return {"source": NAME, "checked_at": str(now), "found": found,
            "added": added, "changed": changed, "error": error,
            "mode": mode, "articles_checked": checked, "official_url": POSTS_URL}
