"""Four authoritative Gran Canaria cultural calendars (no generic aggregators).

Rechecked on each run.  We read only event facts and source URLs:
- Teatro Perez Galdos: explicit dated performances from its own detail pages
- Auditorio Alfredo Kraus: concerts and specific musical/family showtimes
- LPA Cultura municipal calendar: event-specific listings with actual venue
- Sociedad Filarmonica: dated concerts and the named hall

No inferred recurrence, vague sites, generic programme pages, or cinema
multiplex schedules. A changed page is skipped rather than guessed.
"""
from __future__ import annotations
import datetime as dt
import hashlib
import re
import unicodedata
from urllib.parse import urljoin,urlsplit
from urllib.robotparser import RobotFileParser
import requests
from bs4 import BeautifulSoup
import venue_quality
import lpa_districts

THEATRE_URL="https://teatroperezgaldos.es/"
THEATRE_NAME="Teatro Pérez Galdós · programación oficial"
KRAUS_URL="https://auditorioalfredokraus.es/"
KRAUS_NAME="Auditorio Alfredo Kraus · programación oficial"
LPA_URL="https://lpacultura.com/programs/actividades-culturales-2026"
LPA_NAME="LPA Cultura · agenda municipal oficial"
LPA_INDEX="https://lpacultura.com/programs"
LPA_PROGRAM_PATH=r"/programs/[a-z0-9-]+"
LPA_PDF_PATH=r"/storage/notices/Navidad/20\d{2}/[^/]+\.pdf"
LPA_HOSTS={"lpacultura.com","www.lpacultura.com"}
PHILHARMONIC_URL="https://sociedadfilarmonicalpgc.com/programacion/conciertos"
PHILHARMONIC_NAME="Sociedad Filarmónica de Las Palmas · conciertos"
MUNI="Las Palmas de Gran Canaria"
AGENT="CanaryEventBot/0.1 (+https://github.com/talaverilla85/CanaryEvent)"
HEADERS={"User-Agent":AGENT,"Accept":"text/html"}
MAX_BYTES=1_300_000
MAX_DETAIL_PAGES=22
MON={"ENE":1,"FEB":2,"MAR":3,"ABR":4,"MAY":5,"JUN":6,
     "JUL":7,"AGO":8,"SEP":9,"OCT":10,"NOV":11,"DIC":12}
FULL_MON={"enero":1,"febrero":2,"marzo":3,"abril":4,"mayo":5,"junio":6,
          "julio":7,"agosto":8,"septiembre":9,"octubre":10,"noviembre":11,"diciembre":12}
THEATRE_DATE=re.compile(r"\b(?:[LMXJVSD])\s*(\d{1,2})\s+([A-Z]{3})\s+(20\d{2})\b")
FIL_DATE=re.compile(r"^(\d{1,2}) de ([a-záéíóú]+) (20\d{2})\s*-\s*(\d{2}:\d{2})h\.?$",re.I)
LPA_DATE=re.compile(r"^(?P<weekday>[A-Za-zÁÉÍÓÚáéíóú]{3})\.?\s*(?P<day>\d{1,2}),\s*(?P<month>[A-Za-zÁÉÍÓÚáéíóú]{3})\.?(?:\s*(?:de|,)\s*(?P<start>\d{2}:\d{2})\s*-\s*(?P<end>\d{2}:\d{2}))?$",re.I)
LPA_MONTHS={**MON, "JAN":1,"APR":4,"AUG":8,"DEC":12}
LPA_WEEKDAYS={"lun":0,"mon":0,"mar":1,"tue":1,"mie":2,"wed":2,"jue":3,"thu":3,"vie":4,"fri":4,"sab":5,"sat":5,"dom":6,"sun":6}
CLOCK=re.compile(r"(?:[01]\d|2[0-3]):[0-5]\d")

def norm(value):
    value=unicodedata.normalize("NFKD",str(value or "").casefold())
    return " ".join("".join(c for c in value if not unicodedata.combining(c)).split())

def expected_url(url,base,path_pattern):
    try:
        parsed=urlsplit(url)
        origin=urlsplit(base)
        return bool(parsed.scheme=="https" and parsed.hostname==origin.hostname
            and parsed.port in (None,443) and not parsed.username and not parsed.password
            and not parsed.query and not parsed.fragment and
            re.fullmatch(path_pattern,parsed.path))
    except (ValueError,TypeError):
        return False

def in_window(day,today):
    return today<=day<=today+dt.timedelta(days=180)

def formatted(entry):
    return " ".join(entry.get_text(" ",strip=True).split()) if entry else ""

def new_record(*,title,day,time="",venue,source,source_url,category,
               details="",free=None,price="",end=None):
    return dict(title=title[:180],
        start=day.isoformat()+("T"+time+":00" if time else ""),
        end=end,municipality=MUNI,venue=venue[:160],category=category,
        free=free,price=price,details=details[:320],source_name=source,
        source_url=source_url,status="approved")

class Reader:
    def __init__(self,session=None):
        self.session=session or requests.Session()
        self.robots={}
        self.checked=[]
    def _read(self,url,base,path_regex,*,pdf=False):
        if not expected_url(url,base,path_regex):
            raise ValueError("Unexpected URL or domain in culture connector")
        parsed=urlsplit(url)
        host=parsed.hostname
        if host not in self.robots:
            robots=self.session.get(f"https://{host}/robots.txt",headers=HEADERS,
                                    timeout=12,allow_redirects=False)
            if robots.status_code not in (200,404,410):
                raise RuntimeError("Culture source robots unavailable")
            robot=RobotFileParser()
            if robots.status_code==200:robot.parse(robots.text.splitlines())
            else:robot.allow_all=True
            self.robots[host]=robot
        if not self.robots[host].can_fetch(AGENT,url):
            raise PermissionError("Culture source disallowed by robots")
        reply=self.session.get(url,headers=HEADERS,timeout=22,allow_redirects=False)
        if reply.status_code!=200:
            raise RuntimeError("Culture page not available")
        mime=reply.headers.get("content-type", "").lower()
        if pdf:
            if len(reply.content)>8_000_000 or "pdf" not in mime or not reply.content.startswith(b"%PDF-"):
                raise ValueError("Invalid or oversized culture PDF")
        elif len(reply.content)>MAX_BYTES or "html" not in mime:
            raise ValueError("Oversized or non-HTML culture page")
        self.checked.append(url)
        return reply.content
    def html(self,url,base,path_regex):
        return BeautifulSoup(self._read(url,base,path_regex),"html.parser")
    def pdf(self,url,base,path_regex):
        return self._read(url,base,path_regex,pdf=True)

def theatre_day(text):
    match=THEATRE_DATE.search(norm(text).upper())
    if not match:return None
    try:return dt.date(int(match.group(3)),MON[match.group(2)],int(match.group(1)))
    except (KeyError,ValueError):return None

def theatre_sessions(soup,today):
    by_day={}
    for item in soup.select(".event-shows__item"):
        date=theatre_day(formatted(item.select_one("p.event-shows__date")))
        time=formatted(item.select_one("p.event-shows__time"))
        if not date or not in_window(date,today) or not CLOCK.fullmatch(time):
            continue
        by_day.setdefault(date,set()).add(time)
    return by_day

def extract_stage(reader,today,categorize,*,site,name,venue):
    soup=reader.html(site,site,r"/")
    rows=[]
    stats={"checked_pages":0,"skipped":0,"errored":[]}
    seen=set()
    for card in soup.select("article.event-card")[:MAX_DETAIL_PAGES]:
        link=card.select_one("a[href^='/evento/']")
        title=formatted(card.select_one("h2.event-card__title"))
        card_day=theatre_day(formatted(card.select_one("time.event-card__date")))
        if not link or len(title)<5 or not card_day or card_day>today+dt.timedelta(days=180):
            stats["skipped"]+=1
            continue
        url=urljoin(site,link.get("href",""))
        if url in seen or not expected_url(url,site,r"/evento/[a-z0-9-]+"):
            continue
        seen.add(url)
        try:
            detail=reader.html(url,site,r"/evento/[a-z0-9-]+")
            stats["checked_pages"]+=1
            confirmed=formatted(detail.select_one("h2.page-header-event__title"))
            if norm(title)!=norm(confirmed):
                raise ValueError("Title does not match official event detail")
            sessions=theatre_sessions(detail,today)
            if not sessions:
                stats["skipped"]+=1
                continue
            subtitle=formatted(detail.select_one(".page-header-event__description"))
            for date,times in sorted(sessions.items()):
                if not in_window(date,today):continue
                sorted_times=sorted(times)
                # One row per event/day (database key is title + day). If
                # multiple shows, explicitly mention all printed showtimes.
                schedule=("Funciones: "+", ".join(sorted_times)+"."
                          if len(sorted_times)>1 else "")
                kind=("musica" if any(t in norm(title+" "+subtitle)
                      for t in ("concierto","musica","musical","opera"))
                      else "familia" if any(t in norm(title+" "+subtitle)
                      for t in ("familia","infantil","ninos")) else "cultura")
                rows.append(new_record(title=title,day=date,time=sorted_times[0],
                    venue=venue,source=name,source_url=url,
                    category=kind,details=(schedule+" Programación oficial de "+venue+".").strip()))
        except (ValueError,PermissionError,RuntimeError,requests.RequestException) as err:
            stats["errored"].append({"event_url":url,"error_type":type(err).__name__,"reason":str(err)[:95]})
    if not rows:raise RuntimeError("No dated official auditorium sessions found")
    return rows,stats

def extract_theatre(reader,today,categorize):
    return extract_stage(reader,today,categorize,site=THEATRE_URL,
                         name=THEATRE_NAME,venue="Teatro Pérez Galdós")

def extract_kraus(reader,today,categorize):
    return extract_stage(reader,today,categorize,site=KRAUS_URL,
                         name=KRAUS_NAME,venue="Auditorio Alfredo Kraus")

def extract_philharmonic(soup,today):
    rows=[]
    for card in soup.select("a.card-article[href*='/programacion/conciertos/']"):
        u=urljoin(PHILHARMONIC_URL,card.get("href",""))
        if not expected_url(u,PHILHARMONIC_URL,
                            r"/programacion/conciertos/[a-z0-9-]+"):
            continue
        title=formatted(card.select_one("h2.card-article__title"))
        date_raw=formatted(card.select_one("time.card-article__date"))
        venue=formatted(card.select_one(".card-article__location"))
        match=FIL_DATE.fullmatch(date_raw)
        if not match or len(title)<7 or not venue_quality.named_venue(
              {"venue":venue,"municipality":MUNI}):
            continue
        month=FULL_MON.get(norm(match.group(2)))
        if not month:continue
        try:day=dt.date(int(match.group(3)),month,int(match.group(1)))
        except ValueError:continue
        if not in_window(day,today):continue
        rows.append(new_record(title=title,day=day,time=match.group(4),
              venue=venue,source=PHILHARMONIC_NAME,source_url=u,
              category="musica",
              details="Concierto de la Sociedad Filarmónica de Las Palmas de Gran Canaria."))
    return rows

def lpa_safe_url(url,path):
    try:
        host=urlsplit(url).hostname
        return host in LPA_HOSTS and expected_url(url,"https://"+host,path)
    except (TypeError,ValueError):
        return False


def lpa_program_bounds(soup):
    """Use explicit programme dates, not the current year for January."""
    found={}
    for tag in soup.select("span.font-semibold"):
        label=norm(formatted(tag)).rstrip(":")
        key={"fecha inicio":"start","start date":"start","fecha fin":"end","end date":"end"}.get(label)
        if not key: continue
        m=re.search(r"\b(\d{2})-(\d{2})-(20\d{2})\b",formatted(tag.parent))
        if m:
            try: found[key]=dt.date(int(m[3]),int(m[2]),int(m[1]))
            except ValueError: pass
    if "start" in found and "end" in found and found["start"]<=found["end"]:
        return found["start"],found["end"]
    return None


def extract_lpa(soup,today,categorize,*,bounds=None):
    rows=[]
    # The legacy helper remains usable for a single-year fixture. Production
    # always supplies the explicit page bounds; dates never roll over by guess.
    start,end=bounds or lpa_program_bounds(soup) or (dt.date(today.year,1,1),dt.date(today.year,12,31))
    for card in soup.select("div.show-event"):
        link=card.select_one(".name a[href]")
        if not link:continue
        url=link.get("href","")
        if not lpa_safe_url(url,r"/events/[a-z0-9-]+"):
            continue
        title=formatted(link)
        schedule=formatted(card.select_one(".mt-2 .pl-2"))
        match=LPA_DATE.fullmatch(schedule)
        location_boxes=[formatted(e) for e in card.select(".mt-1 .pl-2")]
        if len(title)<6 or not match or not location_boxes:continue
        venue=location_boxes[0][:160]
        if any(x in norm(venue) for x in (
           "recorrido","varias ubicaciones","diversos espacios","itinerante")):
            continue
        if not venue_quality.named_venue({"venue":venue,"municipality":MUNI}):continue
        month=LPA_MONTHS.get(norm(match["month"]).upper())
        weekday=LPA_WEEKDAYS.get(norm(match["weekday"]))
        if not month or weekday is None:continue
        candidates=[]
        for year in range(start.year,min(end.year,start.year+2)+1):
            try:day=dt.date(year,month,int(match["day"]))
            except ValueError:continue
            if start<=day<=end and day.weekday()==weekday and in_window(day,today):candidates.append(day)
        if len(candidates)!=1:continue
        day=candidates[0]
        a,b=match["start"],match["end"]
        if a and (not CLOCK.fullmatch(a) or not CLOCK.fullmatch(b) or b<=a):continue
        pricing=location_boxes[1].strip().strip(".") if len(location_boxes)>1 else ""
        free=1 if norm(pricing) in ("gratuito","gratis","entrada libre","free") else None
        price="Gratis" if free==1 else pricing if re.fullmatch(r"\d{1,4}(?:[,.]\d\d)?\s*€",pricing) else ""
        category_text=norm(" ".join(formatted(e) for e in card.select(".p-2 .rounded-lg")))
        kind=("musica" if any(t in category_text for t in ("musica","folclore","music")) else "familia"
              if any(t in category_text for t in ("infantil","familiar","family")) else "cultura"
              if any(t in category_text for t in ("teatro","cine","danza","multidisciplinar","theatre")) else categorize(title))
        age=""
        for v in location_boxes[1:]+[formatted(card)]:
            m=re.search(r"Personas entre (\d{1,2}) y (\d{1,2}) años",v,re.I)
            if m: age=f" Dirigido a personas de {m[1]} a {m[2]} años.";break
        details=f"{title}. Actividad del Ayuntamiento de Las Palmas de Gran Canaria en {venue}."+age
        if a: details+=f" Horario: {a}–{b} h."
        details+=" Consulta en la ficha oficial los requisitos de acceso, disponibilidad y posibles cambios."
        row=new_record(title=title,day=day,time=a or "",venue=venue,source=LPA_NAME,source_url=url,category=kind,
            price=price,free=free,details=details,end=day.isoformat()+"T"+b+":00" if b else None)
        img=card.select_one("img[src]")
        image=str(img.get("src","")).strip() if img else ""
        if lpa_safe_url(image,r"/storage/events/[a-zA-Z0-9._-]+\.(?:jpg|jpeg|png|webp)"):
            row.update(image_url=image,image_status="official_remote",image_alt="Imagen oficial de "+title,image_origin=url)
        rows.append(row)
    return rows


def collect_lpa(reader,today,categorize):
    """Discover active official programmes and safely monitor district PDFs."""
    rows=[]; errors=[]; seen=set(); checked=0; districts=[]; pdf_seen=set()
    index=reader.html(LPA_INDEX,LPA_INDEX,r"/programs")
    links=[]
    for a in index.select("a[href]"):
        url=a.get("href","")
        if lpa_safe_url(url,LPA_PROGRAM_PATH) and urlsplit(url).path not in seen:
            seen.add(urlsplit(url).path); links.append(url)
    if not links: raise ValueError("No official LPA programmes found")
    # Bound the daily scan; the index lists the current programmes first.
    for url in links[:12]:
        try:
            page=reader.html(url,url,LPA_PROGRAM_PATH); checked+=1
            bounds=lpa_program_bounds(page)
            if not bounds: raise ValueError("No explicit programme dates")
            if bounds[1]<today or bounds[0]>today+dt.timedelta(days=180):continue
            rows.extend(extract_lpa(page,today,categorize,bounds=bounds))
            for a in page.select("a[href]"):
                pdf=a.get("href","")
                if "distrit" not in norm(formatted(a)) or not lpa_safe_url(pdf,LPA_PDF_PATH) or pdf in pdf_seen:continue
                pdf_seen.add(pdf)
                # A www alias or renamed download is not necessarily a new edition.
                # The audited SHA, rather than URL spelling, establishes identity.
                try:
                    blob=reader.pdf(pdf,pdf,LPA_PDF_PATH)
                    if hashlib.sha256(blob).hexdigest()!=lpa_districts.PDF_SHA256:
                        errors.append({"url":pdf,"reason":"El PDF cambió: requiere revisión"});continue
                    if not districts:
                        districts.extend(lpa_districts.verified_rows(today))
                except (ValueError,RuntimeError,PermissionError,requests.RequestException) as exc:
                    errors.append({"url":pdf,"reason":"PDF revisado no accesible: "+type(exc).__name__})
                    # No retry or bypass. The audited original remains dated and
                    # expires normally; do not silently claim a live recheck.
                    if pdf==lpa_districts.PDF_URL and not districts:
                        districts.extend(lpa_districts.verified_rows(today))
        except (ValueError,RuntimeError,PermissionError,requests.RequestException) as exc:
            errors.append({"url":url,"reason":type(exc).__name__+": "+str(exc)[:100]})
    # The inauguration card lists the start of the programme, not the concert.
    # The individual official detail provides the exact artist's time.
    for row in list(rows):
        if urlsplit(row["source_url"]).path != "/events/acto-de-inauguracion-de-la-ciudad-de-la-navidad":
            continue
        try:
            detail=reader.html(row["source_url"],row["source_url"],r"/events/[a-z0-9-]+")
            checked+=1
            for li in detail.select("li"):
                match=re.fullmatch(r"(\d{2}:\d{2})h?\s*[-–]\s*Maldita EGB",formatted(li),re.I)
                if not match or not CLOCK.fullmatch(match[1]):continue
                if row["start"][:10]!="2026-12-04":continue
                concert=new_record(title="Concierto de Maldita EGB",day=dt.date.fromisoformat(row["start"][:10]),
                    time=match[1],venue=row["venue"],source=LPA_NAME,source_url=row["source_url"],category="musica",
                    free=row["free"],price=row["price"],details="Concierto de Maldita EGB dentro de la inauguración de la Ciudad de la Navidad. La programación oficial anuncia el concierto a las "+match[1]+" h; después, DJ Pablo Álamo a las 22:30 h.")
                if row.get("image_url"):
                    concert.update(image_url=row["image_url"],image_status="official_remote",image_alt="Cartel oficial de la inauguración de la Ciudad de la Navidad",image_origin=row["source_url"])
                rows.append(concert)
                break
            else:
                errors.append({"url":row["source_url"],"reason":"Horario del concierto de inauguración no encontrado"})
        except (ValueError,RuntimeError,PermissionError,requests.RequestException) as exc:
            errors.append({"url":row["source_url"],"reason":"Detalle de inauguración: "+type(exc).__name__})
    unique={}
    for row in rows:
        key=(urlsplit(row["source_url"]).path,row["start"],norm(row["title"]))
        unique[key]=row
    rows=list(unique.values())+districts
    return rows,{"name":LPA_NAME,"found":len(rows),"detail_pages":checked,"errors":errors[:10],
                 "error":"; ".join(x["reason"] for x in errors[:3])[:250]}

def collect(today,*,reader=None,categorize=None):
    reader=reader or Reader()
    categorize=categorize or (lambda title:"cultura")
    sources=[]
    outputs=[]
    try:
        records,stats=collect_lpa(reader,today,categorize)
        outputs.extend(records);sources.append(stats)
    except (ValueError,RuntimeError,PermissionError,requests.RequestException) as error:
        sources.append({"name":LPA_NAME,"found":0,"error":type(error).__name__+": "+str(error)[:150]})
    for name,url,path,extractor in (
        (PHILHARMONIC_NAME,PHILHARMONIC_URL,r"/programacion/conciertos",lambda soup:extract_philharmonic(soup,today)),
    ):
        try:
            source=reader.html(url,url,path)
            records=extractor(source)
            if not records:raise ValueError("Source returned no individually dated events")
            outputs.extend(records)
            sources.append({"name":name,"found":len(records),"error":""})
        except (ValueError,RuntimeError,PermissionError,requests.RequestException) as error:
            sources.append({"name":name,"found":0,"error":type(error).__name__})
    try:
        records,extra=extract_theatre(reader,today,categorize)
        outputs.extend(records)
        sources.append({"name":THEATRE_NAME,"found":len(records),
                        "detail_pages":extra["checked_pages"],
                        "skipped":extra["skipped"],
                        "errors":extra["errored"][:6],
                        "error":""})
    except (ValueError,RuntimeError,PermissionError,requests.RequestException) as error:
        sources.append({"name":THEATRE_NAME,"found":0,"error":type(error).__name__})
    try:
        records,extra=extract_kraus(reader,today,categorize)
        outputs.extend(records)
        sources.append({"name":KRAUS_NAME,"found":len(records),
                        "detail_pages":extra["checked_pages"],
                        "skipped":extra["skipped"],
                        "errors":extra["errored"][:6],
                        "error":""})
    except (ValueError,RuntimeError,PermissionError,requests.RequestException) as error:
        sources.append({"name":KRAUS_NAME,"found":0,"error":type(error).__name__})
    return outputs,sources
