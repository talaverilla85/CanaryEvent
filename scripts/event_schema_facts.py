"""Bounded daily enrichment of optional Event markup, without changing event IDs.

Only exact source/session matches can contribute structured facts. Source pages
with no evidence or a blocked access never yield guessed facts; reviewed
seasonal facts remain tied to exact public card identities. The SQLite cache is
exported in each approved card's payload, so no additional endpoint is needed.
"""
from __future__ import annotations
import datetime as dt
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
import event_enrichment as en
import official_culture_calendars as stage
import cabildo_public as cabildo

ROOT = Path(__file__).resolve().parents[1]
REVIEWED = ROOT / "data" / "event_schema_facts.json"
IDENTITY_FIELDS = ("id", "title", "start", "venue", "source_url")
MAX_FETCHES = 6
COOLDOWN_DAYS = 3
MAX_AGE_DAYS = 7
STAGE_HOSTS = {
    "teatroperezgaldos.es": (stage.THEATRE_NAME, "Teatro Pérez Galdós", stage.THEATRE_URL),
    "auditorioalfredokraus.es": (stage.KRAUS_NAME, "Auditorio Alfredo Kraus", stage.KRAUS_URL),
}
# Cabildo's aggregator advertises itself as organizer even for third-party
# plays. Never propagate that generic template value as an actual organizer.
PUBLISHER_HOSTS = {"www.eventosgrancanaria.com", "eventosgrancanaria.com"}
EXTRA_HOSTS = {"wptpv.museoelder.es", "www.museoelder.es"}
TICKET_HOSTS = {"entradas.elteatroguiniguada.com", "teatroperezgaldos.janto.es",
                "auditorioalfredokraus.janto.es", "www.tureservaonline.es"}

def identity(event):
    return {k: event.get(k) for k in IDENTITY_FIELDS}

def reviewed_items(path=REVIEWED):
    try:
        return {x["id"]: x for x in json.loads(Path(path).read_text(encoding="utf-8"))["items"]
                if isinstance(x, dict) and isinstance(x.get("id"), int)}
    except (OSError, KeyError, TypeError, ValueError):
        return {}

def same_identity(event, proof):
    return bool(proof and identity(event) == identity(proof))

def official_url(value, *, origin=None, ticket=False):
    try:
        url = urlsplit(str(value or ""))
        hosts = en.SOURCE_HOSTS | EXTRA_HOSTS | (TICKET_HOSTS if ticket else set())
        if (url.scheme != "https" or not url.hostname or url.username or url.password
                or url.port not in (None, 443) or url.fragment or len(url.geturl())>900
                or (url.hostname not in hosts and url.hostname != origin)):
            return ""
        return url.geturl()
    except (TypeError, ValueError):
        return ""

def names(raw, allowed, host):
    out=[]
    for item in (raw if isinstance(raw, list) else [raw])[:20]:
        if not isinstance(item, dict):
            continue
        kind=str(item.get("@type", "")).split("/")[-1]
        name=item.get("name")
        if kind not in allowed or not isinstance(name, str) or not 2<=len(name.strip())<=180 or re.search(r"[<>\x00-\x1f]",name):
            continue
        name=" ".join(name.split())
        if not name or any(x["name"]==name for x in out):
            continue
        entity={"@type":kind,"name":name}
        url=official_url(item.get("url"),origin=host)
        if url:entity["url"]=url
        out.append(entity)
    return out

def amount(value):
    if isinstance(value,bool):return None
    try:
        if not re.fullmatch(r"\d{1,5}(?:[.,]\d{1,2})?",str(value)):return None
        a=float(str(value).replace(",","."))
        return a if 0<=a<=10000 else None
    except (TypeError,ValueError):return None

def exact_schema(event,soup,url):
    """Match literal normalized title, full local session clock, and location."""
    matches=[]
    for node in en.schema_nodes(soup):
        if en.norm(node.get("name"))!=en.norm(event.get("title")) or not en.same_event(event,node):
            continue
        if en.canary_start(node.get("startDate"))!=en.canary_start(event.get("start")):
            continue
        place=node.get("location")
        if not isinstance(place,dict) or not place.get("name") or en.norm(place["name"])!=en.norm(event.get("venue")):
            continue
        matches.append(node)
    if len(matches)!=1:return {}
    node=matches[0]
    state=str(node.get("eventStatus") or "").split("/")[-1]
    if state and state not in ("EventScheduled","EventRescheduled"):
        return {}
    host=urlsplit(url).hostname
    data={}
    end=en.canary_start(node.get("endDate"))
    if end and end>en.canary_start(event.get("start")):
        data["end"]=end
    elif en.DATE.fullmatch(str(node.get("endDate") or "")):
        try:
            if dt.date.fromisoformat(node["endDate"])>=dt.date.fromisoformat(event["start"][:10]):
                data["end"]=node["endDate"]
        except ValueError:pass
    if host not in PUBLISHER_HOSTS:
        organizer=names(node.get("organizer"),{"Organization","Person"},host)
        if organizer:data["organizer"]=organizer
    performers=names(node.get("performer"),{"Person","PerformingGroup"},host)
    if performers:data["performer"]=performers
    offers=node.get("offers")
    offers=offers if isinstance(offers,list) else [offers] if isinstance(offers,dict) else []
    # Every explicitly reported offer must have an unambiguous EUR amount.
    normalized=[]
    for offer in offers:
        if not isinstance(offer,dict) or str(offer.get("priceCurrency") or "").upper()!="EUR":break
        price=amount(offer.get("price"))
        if price is None:break
        normalized.append((price,official_url(offer.get("url"),origin=host,ticket=True)))
    if normalized and len(normalized)==len(offers):
        price,ticket=min(normalized,key=lambda x:x[0])
        if not ((node.get("isAccessibleForFree") is True and price>0) or (node.get("isAccessibleForFree") is False and price==0)):
            data["price"]=price
            data["price_label"]="Entrada gratuita" if price==0 else ("Desde " if len({x[0] for x in normalized})>1 else "")+f"{price:g}".replace(".",",")+" €"
            if ticket:data["ticket_url"]=ticket
    elif not offers and node.get("isAccessibleForFree") is True:
        data.update(price=0,price_label="Entrada gratuita")
    return data

def stage_facts(event,soup,url):
    """First-party venue programme: explicit session and labelled duration."""
    host=urlsplit(url).hostname
    known=STAGE_HOSTS.get(host)
    if not known or event.get("source_name")!=known[0] or event.get("venue")!=known[1]:
        return {}
    if not stage.expected_url(url,known[2],r"/evento/[a-z0-9-]+"):
        return {}
    title=stage.formatted(soup.select_one("h2.page-header-event__title"))
    if stage.norm(title)!=stage.norm(event.get("title")) or not title:
        return {}
    try:when=dt.datetime.fromisoformat(event["start"])
    except (TypeError,ValueError):return {}
    times=stage.theatre_sessions(soup,when.date()).get(when.date(),set())
    if when.strftime("%H:%M") not in times:return {}
    data={"organizer":{"@type":"Organization","name":known[1],"url":known[2]},"sessions":sorted(times)}
    # Dedicated labelled header fact, never nearby doors-opening time.
    for el in soup.find_all(["h2","h3","h4","dt","p","span","div"],limit=1200):
        if en.norm(el.get_text(" ",strip=True))!="duracion":continue
        sibling=el.find_next_sibling()
        label=" ".join(sibling.get_text(" ",strip=True).split()) if sibling else ""
        m=re.fullmatch(r"(\d{1,3})\s*minutos?(?:\s+aproximadamente)?(?:,?\s*(?:sin|con)\s+(?:descanso|pausa))?\.?|(?:([1-9])\s*horas?)(?:\s+y\s+(\d{1,2})\s*min(?:utos?)?\.?)?(?:,?\s*(?:sin|con)\s+(?:descanso|pausa))?\.?",label,re.I)
        if m:
            minutes=int(m[1]) if m[1] else int(m[2])*60+int(m[3] or 0)
            if 1<=minutes<=600:
                data.update(end=(when+dt.timedelta(minutes=minutes)).isoformat(timespec="seconds"),end_estimated=True)
                break
    for a in soup.select(".event-shows__item a[href]"):
        target=official_url(a.get("href"),origin=host,ticket=True)
        if target and "comprar entrada" in en.norm(a.get_text(" ",strip=True)):
            # Use official detail landing with visible purchase option; never
            # guess price/stock or crawl blocked booking services.
            data["ticket_url"]=url
            break
    return data

def candidate_urls(event):
    original=[event.get("organizer_url"),event.get("source_url")]
    return list(dict.fromkeys(u for value in original if (u:=official_url(value))
        and urlsplit(u).path not in ("","/") and not urlsplit(u).path.endswith(".pdf")))[:2]

def eligible(event):
    return (isinstance(event.get("id"),int) and event["id"]>0
        and event.get("accuracy")=="venue" and bool(en.DATE_TIME.fullmatch(str(event.get("start") or "")))
        and (en.seo_ready(event) or event.get("source_name") in {x[0] for x in STAGE_HOSTS.values()}))

def collect(conn,events,now,fetch_html,max_requests=MAX_FETCHES,reviewed_path=REVIEWED):
    """Attach facts only; no modification to core event rows or publication."""
    conn.execute("""CREATE TABLE IF NOT EXISTS event_schema_fact_cache(
        event_id INTEGER PRIMARY KEY,identity TEXT NOT NULL,checked_at TEXT NOT NULL,
        verified_at TEXT NOT NULL,facts TEXT NOT NULL)""")
    current=dt.datetime.fromisoformat(str(now))
    reviewed=reviewed_items(reviewed_path)
    old={x[0]:x[1:] for x in conn.execute(
        "SELECT event_id,identity,checked_at,verified_at,facts FROM event_schema_fact_cache")}
    fetch_cache={}
    report={"reviewed":0,"requests":0,"matched":0,"cached":0,"failed":0}
    for event in events:
        # The exact municipal corroboration already ran during this sync.
        if (event.get("source_url")==cabildo.JACKSON_URL and event.get("title")==cabildo.JACKSON_TITLE
                and event.get("start")=="2026-12-06T21:00:00" and event.get("venue")==cabildo.JACKSON_VENUE
                and event.get("organizer_url")==cabildo.JACKSON_ARTICLE):
            event["schema_facts"]={**identity(event),"evidence_url":cabildo.JACKSON_ARTICLE,
                "organizer":{"@type":"Organization","name":"Ayuntamiento de San Bartolomé de Tirajana","url":"https://www.maspalomas.com/"},
                "performer":{"@type":"PerformingGroup","name":"The Jacksons"},
                "price":0,"price_label":"Entrada gratuita hasta completar aforo"}
            report["reviewed"]+=1
            continue
        manual=reviewed.get(event.get("id"))
        if same_identity(event,manual):report["reviewed"]+=1;continue
        if not eligible(event):continue
        ident=json.dumps(identity(event),ensure_ascii=False,sort_keys=True)
        row=old.get(event["id"])
        saved={}
        if row and row[0]==ident:
            try:
                fresh=bool(row[2] and current-dt.datetime.fromisoformat(row[2])<=dt.timedelta(days=MAX_AGE_DAYS))
                if fresh:saved=json.loads(row[3])
                due=current-dt.datetime.fromisoformat(row[1])>=dt.timedelta(days=COOLDOWN_DAYS)
                if not due:
                    if saved:event["schema_facts"]=saved;report["cached"]+=1
                    continue
            except (TypeError,ValueError):saved={}
        found={};evidence="";success=False;attempted=False
        for url in candidate_urls(event):
            if url not in fetch_cache:
                if report["requests"]>=max_requests:continue
                report["requests"]+=1
                try:fetch_cache[url]=fetch_html(url)
                except Exception:fetch_cache[url]=None
            attempted=True
            soup=fetch_cache[url]
            if soup is None:continue
            success=True
            found=exact_schema(event,soup,url) or stage_facts(event,soup,url)
            if found:
                evidence=url;break
        if found:
            proof={**identity(event),"evidence_url":evidence,**found}
            event["schema_facts"]=proof
            report["matched"]+=1
        elif not success and saved:
            proof=saved;event["schema_facts"]=saved;report["cached"]+=1
        else:proof={}
        if attempted:
            if not success:report["failed"]+=1
            verification=str(now) if found else row[2] if proof and row else ""
            conn.execute("""INSERT INTO event_schema_fact_cache VALUES(?,?,?,?,?)
                ON CONFLICT(event_id) DO UPDATE SET identity=excluded.identity,checked_at=excluded.checked_at,
                verified_at=excluded.verified_at,facts=excluded.facts""",
                (event["id"],ident,str(now),verification,json.dumps(proof,ensure_ascii=False)))
    conn.commit()
    return report
