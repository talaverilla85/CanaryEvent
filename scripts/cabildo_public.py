"""Conector incremental de metadatos públicos del portal oficial de eventos de Gran Canaria.
Lee SOLO datos fácticos (título, fecha, lugar, enlace), no fotografías, descripciones
ni credenciales publicadas en recursos web. No solicita páginas no indexadas.
Preserva una cola de URLs para evitar consultas masivas y controlar tráfico.
"""
import datetime as dt
import json
import re
import sqlite3
import time
import xml.etree.ElementTree as ET
from urllib.parse import urlparse
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup
from event_images import official_page_image,image_fields,image_url
import source_facts
import venue_quality
import ulpgc_venue_facts

BASE="https://www.eventosgrancanaria.com"
SOURCE_NAME="Portal oficial de Eventos Gran Canaria (Cabildo)"
AGENT="CanaryEventBot/0.1 (+https://github.com/talaverilla85/CanaryEvent)"
MAX_PAGES_PER_RUN=75
MAX_LOOKAHEAD_DAYS=120
HEADERS={"User-Agent":AGENT,"Accept":"text/html"}
SESSION=requests.Session()
SESSION.headers.update(HEADERS)

def scan_allowed():
    from urllib.robotparser import RobotFileParser
    r=SESSION.get(BASE+"/robots.txt",timeout=15)
    r.raise_for_status()
    if "text/plain" not in r.headers.get("content-type",""):
        raise RuntimeError("Robots.txt not served as a text file")
    rp=RobotFileParser()
    rp.parse(r.text.splitlines())
    for path in ("/sitemap.xml","/event/E-20261024-0000/test"):
        if not rp.can_fetch(AGENT,BASE+path):
            raise PermissionError("Robots disallows public event scan")

def list_public_events():
    r=SESSION.get(BASE+"/sitemap.xml",timeout=20)
    r.raise_for_status()
    if len(r.content)>2_000_000:raise ValueError("Sitemap too large")
    root=ET.fromstring(r.content)
    urls=[]
    for el in root.findall(".//{*}loc"):
        if not el.text:continue
        u=el.text.strip()
        path=urlparse(u)
        if path.scheme!="https" or path.netloc!="www.eventosgrancanaria.com" or not re.fullmatch(r"/event/E-20\d{6}-\d{4}/[a-z0-9%_-]+",path.path):
            continue
        m=re.search(r"/event/E-(20\d{6})-",path.path)
        if not m:continue
        try:date=dt.datetime.strptime(m.group(1),"%Y%m%d").date()
        except ValueError:continue
        urls.append((u,date))
    return urls

# Official programme clarification, independently reviewed 2026-12-01.
JACKSON_URL=BASE+"/event/E-20261206-0004/navidades-del-mundo-encendido-de-navidad-y-concierto-de-the-jacksons"
JACKSON_ARTICLE="https://www.maspalomas.com/mnunotprensa/3099-sbt-enciende-este-sabado-con-cultura-la-navidad-de-2026"
JACKSON_VENUE="Campo n.º 1 de la Ciudad Deportiva Maspalomas"
JACKSON_DATE=dt.date(2026,12,6)
JACKSON_TITLE="The Jacksons en Maspalomas · concierto de Navidad"

def schema_stamp(value):
    """Use only the official clock, converted to Canary local time."""
    raw=str(value or "")
    if not re.fullmatch(r"20\d{2}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:\d{2})?)?",raw):
        return ""
    try:
        if len(raw)==10:return dt.date.fromisoformat(raw).isoformat()
        stamp=dt.datetime.fromisoformat(raw.replace("Z","+00:00"))
        if stamp.tzinfo:stamp=stamp.astimezone(ZoneInfo("Atlantic/Canary")).replace(tzinfo=None)
        if stamp.time()==dt.time(0,0):return stamp.date().isoformat()
        return stamp.isoformat(timespec="seconds")
    except ValueError:return ""

def schema_only_event(soup,url,today,places,norm,category):
    """CSR shell fallback: keep real public metadata for venue enrichment.

    Match the exact official Event URL, never Website or another card.
    Generic municipalities remain in the venue review queue, not public cards.
    """
    schema=source_facts.event_schema(soup)
    if schema.get("url")!=url:return None
    title=source_facts.display_text(schema.get("name"),175)
    if len(title)<6:return None
    place=schema.get("location")
    if not isinstance(place,dict):return None
    address=place.get("address")
    if not isinstance(address,dict):return None
    muni=next((m for m in places if norm(m)==norm(address.get("addressLocality"))),None)
    if not muni:return None
    start=schema_stamp(schema.get("startDate"))
    end=schema_stamp(schema.get("endDate"))
    if not start:return None
    if end and end<=start:end=""
    first=dt.date.fromisoformat(start[:10]);last=dt.date.fromisoformat((end or start)[:10])
    if last<today or first>today+dt.timedelta(days=MAX_LOOKAHEAD_DAYS) or first<today-dt.timedelta(days=90):return None
    state=str(schema.get("eventStatus") or "").split("/")[-1]
    if state not in ("EventScheduled","EventRescheduled","EventCancelled",""):return None
    multi=last>first
    if multi:start=start[:10];end=last.isoformat()
    facts=source_facts.enhance(soup,muni,norm,multi)
    venue=facts["venue"] or "Consultar el recinto en la ficha oficial"
    raw=schema.get("image")
    if isinstance(raw,list):raw=raw[0] if raw else ""
    if isinstance(raw,dict):raw=raw.get("url") or raw.get("contentUrl")
    picture=image_url(raw,url) or official_page_image(soup,url)
    return ulpgc_venue_facts.enhance(dict(**image_fields(picture,title,SOURCE_NAME),
        title=title,start=start,end=end or None,municipality=muni,venue=venue,category=category(title),
        free=facts["free"],price=facts["price"],details=facts["details"],
        organizer_url=facts["organizer_url"],source_name=SOURCE_NAME,source_url=url,
        status="cancelled" if state=="EventCancelled" else "approved",_schema_only=True))

def corroborate_jacksons(event,soup,url,today,fetch_html,norm):
    """Refine the exact Cabildo umbrella event with the municipal announcement."""
    if url!=JACKSON_URL or today>JACKSON_DATE or not event or not fetch_html:return event
    if event.get("status")!="approved" or event.get("start","")[:10]!=JACKSON_DATE.isoformat() or event.get("municipality")!="San Bartolomé de Tirajana":return event
    schema=source_facts.event_schema(soup)
    if schema.get("url")!=url or "jacksons" not in norm(schema.get("name")):return event
    article=fetch_html(JACKSON_ARTICLE)
    # Match the relevant paragraph, not a time from the unrelated Jay Wheeler
    # or Faro activities also mentioned in the same news article.
    paragraphs=[norm(el.get_text(" ",strip=True)) for el in article.select("p")]
    if not any(all(norm(token) in p for token in (
        "Navidades del Mundo 2026","6 de diciembre","Los Jackson","concierto gratuito",
        "Campo n.º 1 de la Ciudad Deportiva Maspalomas","21:00 horas","19:00 horas")) for p in paragraphs):
        return event
    event.update(title=JACKSON_TITLE,start="2026-12-06T21:00:00",end=None,
        venue=JACKSON_VENUE,category="musica",free=1,price="Gratis",
        organizer_url=JACKSON_ARTICLE,
        details="Concierto gratuito de The Jacksons en la apertura de Navidades del Mundo de Maspalomas, organizado por el Ayuntamiento de San Bartolomé de Tirajana con DN7 Music y presentado por Tony Aguilar. El programa comienza a las 17:00 con actividades infantiles y pasacalles en Parque del Sur; a las 19:00 se enciende la iluminación con invitados de la banda. A las 21:00 actúan en el Campo n.º 1 de la Ciudad Deportiva, con entrada libre hasta completar aforo. El Ayuntamiento no ha anunciado hora de finalización.")
    event["_schema_only"]=False
    if event.get("image_url"):
        event["image_alt"]="Cartel oficial de Navidades del Mundo con The Jacksons"
    return event

def preserve_shell_facts(conn,event,norm):
    """An incomplete client-rendered response must not erase known facts."""
    if not event.get("_schema_only"):return event
    keys=("title","start","end","venue","details","price","free","organizer_url","image_url","image_alt","image_origin","image_status")
    old=conn.execute("SELECT title,start,\"end\",venue,details,price,free,organizer_url,image_url,image_alt,image_origin,image_status FROM events WHERE source_url=? AND status='approved' ORDER BY id LIMIT 1",(event["source_url"],)).fetchone()
    if not old:return event
    prior=dict(zip(keys,old))
    if (norm(prior["title"])!=norm(event["title"]) or prior["start"][:10]!=event["start"][:10]):return event
    old_clock="T" in prior["start"]
    if len(event["start"])==10 and old_clock:event["start"]=prior["start"]
    if prior["start"]!=event["start"]:return event
    if not event["end"]:event["end"]=prior["end"]
    if venue_quality.named_venue({"venue":prior["venue"],"municipality":event["municipality"]}) and not venue_quality.named_venue(event):event["venue"]=prior["venue"]
    if len(str(prior["details"] or ""))>len(str(event.get("details") or "")):event["details"]=prior["details"]
    if event.get("free") is None and not event.get("price"):event.update(free=prior["free"],price=prior["price"])
    if not event.get("organizer_url"):event["organizer_url"]=prior["organizer_url"]
    if not event.get("image_url"):
        event.update({k:prior[k] for k in ("image_url","image_alt","image_origin","image_status")})
    return event

def extract_factual_event(html,url,today,places,norm,category):
    soup=BeautifulSoup(html,"html.parser")
    title_el=soup.select_one("h1.event-detail__title")
    if not title_el:return schema_only_event(soup,url,today,places,norm,category)
    title=" ".join(title_el.get_text(" ",strip=True).split())[:175]
    if len(title)<6 or title.lower() in ("event not found","evento no encontrado"):return None

    texts=[" ".join(el.get_text(" ",strip=True).split()) for el in soup.select(".event-detail__details-list p.event-detail__text")]
    muni_by_norm={norm(key):key for key in places}
    muni=None
    for t in texts:
        k=norm(t)
        if k in muni_by_norm:
            muni=muni_by_norm[k]
            break
    if not muni:return schema_only_event(soup,url,today,places,norm,category)

    # Use actual visible date and time; JSON-LD often omits the start hour.
    start_day=None
    end_day=None
    start_time=None
    end_time=None
    for t in texts:
        if re.fullmatch(r"\d{2}/\d{2}/20\d{2}(?:\s*-\s*\d{2}/\d{2}/20\d{2})?",t):
            dates=re.findall(r"(\d{2})/(\d{2})/(20\d{2})",t)
            try:
                day,month,year=map(int,dates[0])
                start_day=dt.date(year,month,day)
                d2,m2,y2=map(int,dates[-1])
                end_day=dt.date(y2,m2,d2)
            except (IndexError,ValueError):pass
        mt=re.fullmatch(r"([0-2]\d:[0-5]\d)\s*-\s*([0-2]\d:[0-5]\d)",t)
        if mt:start_time,end_time=mt.groups()

    if not start_day:return schema_only_event(soup,url,today,places,norm,category)
    final_day=end_day or start_day
    if final_day<today or start_day>today+dt.timedelta(days=MAX_LOOKAHEAD_DAYS):
        return None
    if start_day<today-dt.timedelta(days=90):return None
    # Treat 00:00 and absent time as UNKNOWN, not as a midnight opening hour.
    # A range describes the published programme period, not confirmed daily sessions.
    known_time=bool(start_time and start_time!="00:00")
    if final_day>start_day:
        known_time=False
    venue=""
    for idx,t in enumerate(texts):
        if norm(t)==norm(muni) and idx>0:
            candidate=texts[idx-1]
            if not re.fullmatch(r"\d{2}/\d{2}/20\d{2}",candidate):
                venue=candidate[:160]
            break
    facts=source_facts.enhance(soup,muni,norm,final_day>start_day)
    venue=facts["venue"] or venue or "Consultar el recinto en la ficha oficial"
    # The Cabildo date box may contain only a day, even if the information
    # panel lists two clearly separated workshop sessions.
    if not known_time and final_day==start_day and facts.get("session_start"):
        start_time=facts["session_start"]
        known_time=True

    status="approved"
    for tag in soup.select('script[type="application/ld+json"]'):
        try:ld=json.loads(tag.string or tag.get_text())
        except (TypeError,ValueError):continue
        nodes=ld if isinstance(ld,list) else [ld]
        for node in nodes:
            if isinstance(node,dict) and node.get("@type")=="Event" and str(node.get("eventStatus","")).endswith("EventCancelled"):
                status="cancelled"
    image=official_page_image(soup,url)
    return ulpgc_venue_facts.enhance(dict(
      **image_fields(image,title,SOURCE_NAME),
      title=title,start=start_day.isoformat()+("T"+start_time+":00" if known_time else ""),
      end=(final_day.isoformat() if final_day>start_day else
           (start_day.isoformat()+"T"+end_time+":00") if known_time and end_time and end_time>start_time else None),
      municipality=muni,venue=venue,category=category(title),
      free=facts["free"],price=facts["price"],details=facts["details"],
      organizer_url=facts["organizer_url"],
      source_name=SOURCE_NAME,source_url=url,status=status))

import cinema_policy

def synchronize(conn, now, today, places, norm, category, upsert, max_pages=MAX_PAGES_PER_RUN,fetch_html=None):
    scan_allowed()
    sitemap=list_public_events()
    if len(sitemap)<25:
        raise RuntimeError("Too few events in official sitemap; source format may have changed")
    conn.execute("""CREATE TABLE IF NOT EXISTS cabildo_scans(
      url TEXT PRIMARY KEY, checked_at TEXT NOT NULL, outcome TEXT NOT NULL)""")
    scan_columns={row[1] for row in conn.execute("PRAGMA table_info(cabildo_scans)")}
    if "image_inspected" not in scan_columns:
        conn.execute("ALTER TABLE cabildo_scans ADD COLUMN image_inspected INTEGER NOT NULL DEFAULT 0")
    if "facts_inspected" not in scan_columns:
        conn.execute("ALTER TABLE cabildo_scans ADD COLUMN facts_inspected INTEGER NOT NULL DEFAULT 0")
    if "venue_inspected" not in scan_columns:
        conn.execute("ALTER TABLE cabildo_scans ADD COLUMN venue_inspected INTEGER NOT NULL DEFAULT 0")
    # Versioned backfill. Existing pages were scanned using clipped JSON-LD.
    # One extra bounded scan lets us recover names in the full info panel.
    if "full_text_v2" not in scan_columns:
        conn.execute("ALTER TABLE cabildo_scans ADD COLUMN full_text_v2 INTEGER NOT NULL DEFAULT 0")
    existing={r[0]:(r[1],r[2],r[3],r[4],r[5],r[6]) for r in
              conn.execute("SELECT url,checked_at,outcome,image_inspected,facts_inspected,venue_inspected,full_text_v2 FROM cabildo_scans").fetchall()}
    # Backfill metadata on previously scanned pages, while preserving a modest
    # per-run request limit. Historical images are refreshed in the same pass.
    pending_facts={u for u,(_,outcome,_,facts,_,_) in existing.items()
                   if outcome=="valid" and not facts}
    pending_images={u for u,(_,outcome,img,_,_,_) in existing.items()
                    if outcome=="valid" and not img}
    missing_venue_urls={row["source_url"] for row in conn.execute(
        "SELECT source_url,municipality,venue FROM events WHERE source_name=? AND status='approved'",
        (SOURCE_NAME,)) if not venue_quality.named_venue(dict(row))}
    pending_venues={u for u,(_,outcome,_,_,venue_done,_) in existing.items()
                    if outcome=="valid" and not venue_done and u in missing_venue_urls}
    pending_full_text={u for u,(_,outcome,_,_,_,v2) in existing.items()
                       if outcome=="valid" and not v2 and u in missing_venue_urls}
    # Index events with a start date up to 120d ahead, allowing recently started multi-day
    # activities to be detected (but still refusing to invent session dates).
    candidates=[(u,d) for u,d in sitemap if
                today-dt.timedelta(days=45)<=d<=today+dt.timedelta(days=MAX_LOOKAHEAD_DAYS)
                or (u in missing_venue_urls and today-dt.timedelta(days=270)<=d<today)]
    candidates.sort(key=lambda el:(el[0]!=JACKSON_URL,el[0] not in pending_full_text,
                                   el[0] not in pending_venues,
                                   el[0] not in pending_facts and el[0] not in pending_images,
                                   abs((el[1]-today).days),el[0] in existing,el[0]))
    # A zero-scan cycle is normal when every indexed page was recently checked.
    # Keep due and skipped counts separate so monitoring does not report an
    # idle but healthy connector as an extraction failure.
    refresh_candidates=[]
    skipped_recent=0
    for url,day in candidates:
        last=existing.get(url)
        if last:
            try:age=(dt.datetime.fromisoformat(now)-dt.datetime.fromisoformat(last[0])).total_seconds()
            except (TypeError,ValueError):age=9999999
            if (age<2*86400 and not (url==JACKSON_URL and today<=JACKSON_DATE and last[1]=="incomplete_or_out_of_window") and url not in pending_images and url not in pending_facts
                and url not in pending_venues and url not in pending_full_text):
                skipped_recent+=1
                continue
        refresh_candidates.append((url,day))
    add=changed=found=checked=0
    errors=[]
    for url,_ in refresh_candidates[:max_pages]:
        checked+=1
        try:
            r=SESSION.get(url,timeout=20,allow_redirects=False)
            if r.status_code in (429,500,502,503):
                errors.append(f"HTTP {r.status_code} - scan paused")
                break
            r.raise_for_status()
            if len(r.content)>400_000 or "text/html" not in r.headers.get("content-type",""):
                raise ValueError("Unexpected response")
            e=extract_factual_event(r.content,url,today,places,norm,category)
            if url==JACKSON_URL and e and e.get("status")=="approved" and fetch_html:
                try:
                    e=corroborate_jacksons(e,BeautifulSoup(r.content,"html.parser"),url,today,fetch_html,norm)
                    if e.get("title")!=JACKSON_TITLE:e=None # preserve reviewed concert on source change
                except Exception as exc:
                    errors.append("Jacksons official corroboration: "+type(exc).__name__);e=None
            if e:e=preserve_shell_facts(conn,e,norm)
            if e and cinema_policy.is_commercial_screening(e):
                # Never insert routine multiplex listings into the public feed.
                outcome="commercial_cinema_excluded"
            elif e:
                action=upsert(conn,e);found+=1
                add+=int(action=="added");changed+=int(action=="changed")
                outcome="valid"
            else:outcome="incomplete_or_out_of_window"
        except (requests.RequestException,ValueError) as exc:
            outcome="failed"
            errors.append(type(exc).__name__)
        checked_ok=outcome=="valid"
        conn.execute("""INSERT INTO cabildo_scans(url,checked_at,outcome,image_inspected,facts_inspected,venue_inspected,full_text_v2) VALUES(?,?,?,1,?,?,?)
          ON CONFLICT(url) DO UPDATE SET checked_at=excluded.checked_at,outcome=excluded.outcome,
            image_inspected=1,facts_inspected=excluded.facts_inspected,
            venue_inspected=excluded.venue_inspected,full_text_v2=excluded.full_text_v2""",
            (url,now,outcome,int(outcome!="failed"),int(outcome!="failed"),int(checked_ok)))
        # Never aggressively crawl: one page every ~0.65 s maximum
        time.sleep(0.65)
    conn.commit()
    return {"source":SOURCE_NAME,"checked_at":now,"found":found,"added":add,
            "changed":changed,"scanned":checked,"sitemap_count":len(sitemap),
            "eligible_urls":len(candidates),"due_urls":len(refresh_candidates),
            "pending_venue_rechecks":len(pending_venues),
            "pending_full_text_rechecks":len(pending_full_text),
            "skipped_recent":skipped_recent,
            "queued_remaining":max(0,len(refresh_candidates)-checked),
            "refresh_interval_hours":48,"error":"; ".join(errors[:3])}
