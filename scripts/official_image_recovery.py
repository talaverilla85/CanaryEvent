"""Recover exact-event official artwork when the normal connector has none.

No search thumbnails, guessed image filenames, copied files or programme-wide
photos. Network work is bounded and fail-closed; an unavailable image is never
a reason to drop a valid event.
"""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from datetime import date
import random
import re
import unicodedata
from urllib.parse import urlsplit, urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup
from event_images import image_fields

AGENT = "CanaryEventBot/0.1 (+https://github.com/talaverilla85/CanaryEvent)"
STAGES = {"auditorioalfredokraus.es": "1", "teatroperezgaldos.es": "2"}
API = "api.auditorioteatrolaspalmasgc.es"
THUMB = r"/storage/\d+/conversions/[A-Za-z0-9_-]+-thumb\.(?:jpg|jpeg|png|webp)"
PHIL = "sociedadfilarmonicalpgc.com"
SANTA = "eventos.santabrigida.es"
LPA = ("lpacultura.com", "www.lpacultura.com")
GENERIC = ("logo", "placeholder", "favicon", "img-share", "default", "sin-imagen")


def norm(value):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize(
        "NFKD", str(value or "").casefold()).encode("ascii", "ignore").decode()).split())


def safe(url, host, pattern, query=False):
    try:
        p = urlsplit(url)
        return bool(p.scheme == "https" and p.hostname == host and
                    p.port in (None, 443) and not p.username and not p.password
                    and not p.fragment and (query or not p.query)
                    and re.fullmatch(pattern, p.path, re.I)
                    and not any(word in p.path.lower() for word in GENERIC))
    except (TypeError, ValueError):
        return False


def source_kind(url):
    try:
        h = urlsplit(url).hostname
    except (TypeError, ValueError):
        return ""
    if h in STAGES and safe(url, h, r"/evento/[a-z0-9-]+"):
        return "stage"
    if h == PHIL and safe(url, h, r"/programacion/conciertos/[a-z0-9-]+"):
        return "philharmonic"
    if h == SANTA and safe(url, h, r"/eventos/[a-z0-9-]+/"):
        return "santa"
    if h in LPA and safe(url, h, r"/events/\d+-[a-z0-9-]+"):
        return "lpa"
    if h == "teatrocuyas.com" and safe(url, h, r"/espectaculo/[a-z0-9-]+/"):
        return "cuyas"
    if h == "salainsulardeteatro.com" and safe(url, h, r"/evento-\d+-[a-z0-9-]+\.html"):
        return "sit"
    return ""


def stage_image(event, data):
    url = event["source_url"]
    if (data.get("published") is not True or data.get("public_url") != url or
        norm(data.get("title")) != norm(event["title"]) or
        event["start"][:10] not in {x.get("start_date") for x in data.get("shows", [])}):
        return ""
    media = data.get("main_image") or {}
    raw = media.get("urlThumb", "")
    if media.get("active") is False or not safe(raw, API, THUMB):
        return ""
    return "https://" + urlsplit(url).hostname + "/_ipx/f_webp/" + raw


def matches_title(soup, title):
    expected = norm(title)
    if not expected:
        return False
    values = [x.get_text(" ", strip=True) for x in soup.select("h1, h2, title")[:15]]
    values += [x.get("content", "") for x in soup.select('meta[property="og:title"]')]
    return any(norm(v) == expected or norm(v).startswith(expected + " ") for v in values)


def article_image(event, soup):
    url = event["source_url"]
    kind = source_kind(url)
    if not matches_title(soup, event["title"]):
        return ""
    if kind == "santa":
        values = [x.get("src", "") for x in soup.select("img.wp-post-image")]
        host, path = SANTA, r"/wp-content/uploads/\d{4}/\d{2}/[^/]+\.(?:jpe?g|png|webp)"
    elif kind == "philharmonic":
        values = [x.get("content", "") for x in soup.select('meta[name="twitter:image"]')]
        host, path = "api.sociedadfilarmonicalpgc.com", THUMB
    elif kind == "lpa":
        values = [x.get("content", "") for x in soup.select('meta[property="og:image"]')]
        host, path = "lpacultura.com", r"/storage/events/[a-f0-9]+\.(?:jpe?g|png|webp)"
    elif kind == "cuyas":
        values = [x.get("content", "") for x in soup.select('meta[property="og:image"]')]
        host, path = "teatrocuyas.com", r"/wp-content/uploads/\d{4}/\d{2}/[^/]+\.(?:jpe?g|png|webp)"
    elif kind == "sit":
        # The source supplies an event-specific ID in both the detail link and
        # the real artwork filename. Do not construct/guess an artwork URL.
        match = re.match(r"/evento-(\d+)-", urlsplit(url).path)
        if not match:
            return ""
        host, path = "salainsulardeteatro.com", r"/plot/event_" + match.group(1) + r"-\d+\.(?:jpe?g|png|webp)"
        values = [x.get("src", "") for x in soup.select("img[src]")]
    else:
        return ""
    candidates = {urljoin(url, v) for v in values if v and safe(urljoin(url, v), host, path, query=(kind=="sit"))}
    return next(iter(candidates)) if len(candidates) == 1 else ""


@lru_cache(maxsize=24)
def robots(host):
    try:
        r = requests.get("https://" + host + "/robots.txt", headers={"User-Agent": AGENT},
                         timeout=8, allow_redirects=False)
        robot = RobotFileParser()
        if r.status_code == 200:
            robot.parse(r.text.splitlines())
        elif r.status_code in (404, 410):
            robot.allow_all = True
        else:
            return None
        return robot
    except requests.RequestException:
        return None


def read(url, accept, mime, max_bytes=4_000_000):
    policy = robots(urlsplit(url).hostname)
    if not policy or not policy.can_fetch(AGENT, url):
        return None
    with requests.get(url, headers={"User-Agent": AGENT, "Accept": accept},
                      timeout=(5, 10), allow_redirects=False, stream=True) as r:
        if r.status_code != 200 or mime not in r.headers.get("content-type", "").lower():
            return None
        parts, size = [], 0
        for part in r.iter_content(65536):
            size += len(part)
            if size > max_bytes:
                return None
            parts.append(part)
        return b"".join(parts)


def reachable_image(url):
    policy = robots(urlsplit(url).hostname)
    if not policy or not policy.can_fetch(AGENT, url):
        return False
    # Request response headers only; no image files are retained or rehosted.
    with requests.get(url, headers={"User-Agent": AGENT, "Accept": "image/*"},
                      timeout=(5, 10), allow_redirects=False, stream=True) as r:
        return r.status_code == 200 and r.headers.get("content-type", "").lower().startswith("image/")


def recover_one(event):
    try:
        kind = source_kind(event["source_url"])
        if kind == "stage":
            import json
            url = event["source_url"]
            p = urlsplit(url)
            endpoint = "https://" + API + "/api/events/" + p.path.split("/")[-1] + "?site=" + STAGES[p.hostname]
            raw = read(endpoint, "application/json", "json")
            data = json.loads(raw).get("data", {}) if raw else {}
            image = stage_image(event, data)
        else:
            raw = read(event["source_url"], "text/html", "html")
            image = article_image(event, BeautifulSoup(raw, "html.parser")) if raw else ""
        return image if image and reachable_image(image) else ""
    except (requests.RequestException, ValueError, TypeError, KeyError, AttributeError):
        return ""


# Known original publisher/CDN hosts only. Never request arbitrary catalogue URLs.
AUDIT_HOSTS = frozenset({
    "auditorioalfredokraus.es", "teatroperezgaldos.es", "salainsulardeteatro.com",
    "teatrocuyas.com", "eventos.santabrigida.es", "lpacultura.com",
    "api.sociedadfilarmonicalpgc.com", "www.arucas.org", "www.telde.es",
    "teldecultura.org", "ingenio.es", "www.ingenio.es", "eventos.aguimes.es",
    "www.eventosgrancanaria.com", "www.tureservaonline.es", "cdn.prod.website-files.com",
    "www.centroscomerciales.elcorteingles.es", "cclasarenas.com", "www.vivealisios.com",
    "nyxellpro.s3.amazonaws.com", "teror.es", "tejeda.eu", "www.galdar.es"
})


def image_status(url):
    try:
        p = urlsplit(url)
        if p.scheme != "https" or p.hostname not in AUDIT_HOSTS or p.username or p.password or p.port not in (None, 443):
            return "not_checked"
        policy = robots(p.hostname)
        if not policy or not policy.can_fetch(AGENT, url):
            return "not_checked"
        with requests.get(url, headers={"User-Agent": AGENT, "Accept": "image/*"},
                          timeout=(4, 6), allow_redirects=False, stream=True) as r:
            if r.status_code in (404, 410):
                return "not_found"
            if r.status_code != 200:
                return "deferred"
            mime = r.headers.get("content-type", "").lower()
            if mime.startswith("image/"):
                return "ok"
            # Cabildo and Arucas sometimes omit the image MIME type; inspect
            # only the first bytes to distinguish a real raster from HTML.
            if not mime or "octet-stream" in mime:
                chunk = next(r.iter_content(64), b"")
                if chunk.startswith((b"\\xff\\xd8\\xff", b"\\x89PNG\\r\\n\\x1a\\n", b"GIF87a", b"GIF89a")) or (chunk[:4]==b"RIFF" and chunk[8:12]==b"WEBP"):
                    return "ok"
            return "deferred"
    except (requests.RequestException, ValueError, TypeError):
        return "deferred"


def audit_existing(events, max_urls=32, check=image_status, fetch=recover_one):
    """Rotate a bounded sample; repair only confirmed 404/410 with exact new art."""
    hosts = {}
    groups = {}
    for e in events:
        u = e.get("image_url") or ""
        if e.get("image_status") != "official_remote" or not u:
            continue
        try:
            host = urlsplit(u).hostname
        except ValueError:
            continue
        if host not in AUDIT_HOSTS:
            continue
        if u not in groups:
            hosts.setdefault(host, []).append(u)
        groups.setdefault(u, []).append(e)
    rng = random.Random(date.today().isoformat())
    for urls in hosts.values():
        rng.shuffle(urls)
    # First cover each publisher, then round-robin remaining sample slots.
    sample = []
    while len(sample) < max_urls and any(hosts.values()):
        for urls in hosts.values():
            if urls and len(sample) < max_urls:
                sample.append(urls.pop())
    report = {"sampled": len(sample), "ok": 0, "not_found": 0, "deferred": 0,
              "not_checked": 0, "repaired": 0, "missing_by_source": {}}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for url, status in zip(sample, pool.map(check, sample)):
            report[status] = report.get(status, 0) + 1
            if status != "not_found":
                continue
            for event in groups[url]:
                name = event["source_name"]
                report["missing_by_source"][name] = report["missing_by_source"].get(name, 0) + 1
                if source_kind(event.get("source_url", "")):
                    image = fetch(event)
                    if image and image != url:
                        event.update(image_fields(image, event["title"], name))
                        report["repaired"] += 1
    return report


def apply(events, max_pages=36, fetch=recover_one):
    # Reuse a verified image for multiple sessions only when exact title and
    # original source URL match; preserve existing artwork and publish all events.
    groups = {}
    for e in events:
        if not e.get("image_url") and source_kind(e.get("source_url", "")):
            key = (e["source_url"], norm(e["title"]))
            groups.setdefault(key, []).append(e)
    work = list(groups.values())[:max_pages]
    repaired = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        for group, image in zip(work, pool.map(lambda group: fetch(group[0]), work)):
            if not image:
                continue
            for event in group:
                event.update(image_fields(image, event["title"], event["source_name"]))
                repaired += 1
    return {"checked_pages": len(work), "recovered": repaired,
            "without_official_image": sum(not e.get("image_url") for e in events),
            "total": len(events)}
