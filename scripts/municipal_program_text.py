"""Conservative, reproducible extraction for born-digital municipal programmes.

Only explicit date headings, labelled named venues and timed activity lines
are accepted. Unlike OCR/LLM text, this is the PDF's own native text.
Unrecognised layouts still go to independent visual review.
"""
import datetime as dt
import re
import telde_pdf_auto as telde
import telde_pdf_verified as gate

MONTH="|".join(telde.MONTHS)
DAY=re.compile(r"^(?:(?:lunes|martes|miércoles|miercoles|jueves|viernes|sábado|sabado|domingo)[ ,·:-]+)?"
               r"(\d{1,2})\s+de\s+("+MONTH+r")(?:\s+de\s+(20\d{2}))?\s*[:.]?$",re.I)
VENUE=re.compile(r"^(?:lugar|recinto|ubicación|ubicacion):\s*(.{9,145})$",re.I)
TIME=r"(?:[01]?\d|2[0-3])[:.][0-5]\d"
ROW=re.compile(r"^(?:[-•]\s*)?("+TIME+r")(?:\s*[-–—]\s*("+TIME+r"))?\s*(?:h(?:oras)?\.?)?(?:\s+|[:–—-]\s*)(.+)$",re.I)
TIMED=re.compile(r"(?<!\d)"+TIME+r"(?!\d)")
GENERIC=re.compile(r"^(?:actividades|programa|programación|horario|agenda|entrada libre|apertura|cierre|cerrado)(?:[.!:]|$)",re.I)

def parse(text,year,*,rollover=False):
    """Return records and coverage signals; no guessed dates, places or times."""
    day=venue=day_evidence=venue_evidence=None
    venue_is_global=False
    items=[]
    timed_lines=0
    ambiguous=0
    for raw in text.splitlines():
        line=" ".join(raw.split())
        if not line:
            continue
        match=VENUE.fullmatch(line)
        if match:
            name=match.group(1).strip()
            venue=name if gate.safe_venue(name) else None
            venue_evidence=line
            venue_is_global=day is None
            continue
        match=DAY.fullmatch(line)
        if match:
            if day is not None and not venue_is_global:
                venue=venue_evidence=None
            number,month,explicit=match.groups()
            month=telde.MONTHS[telde.normalize(month)]
            try:
                day=dt.date(int(explicit or year+int(rollover and month==1)),month,int(number))
            except ValueError:
                day=None
            day_evidence=line
            continue
        if not TIMED.search(line):
            if day is not None:
                # A changed heading, wrapped title or ambiguous location may
                # alter the context. Refuse automated publication of this page.
                ambiguous+=1
            continue
        timed_lines+=1
        match=ROW.fullmatch(line)
        if not (match and day and venue):
            ambiguous+=1
            continue
        start,end,title=match.groups()
        title=title.strip(" ·:-")
        if (len(title)<7 or len(title)>170 or GENERIC.search(title)
                or TIMED.search(title) or re.search(r"\b(?:cancelad[oa]|suspendid[oa]|por confirmar)\b",title,re.I)):
            ambiguous+=1
            continue
        start=start.replace(".",":").zfill(5)
        end=end.replace(".",":").zfill(5) if end else None
        if start=="00:00" or (end and end<=start):
            ambiguous+=1
            continue
        cat=("musica" if re.search(r"concierto|música|musica|tributo|\bDJ\b",title,re.I)
             else "familia" if re.search(r"infantil|payaso|photocall|pasacalles|taller|mago",title,re.I)
             else "cultura" if re.search(r"teatro|cine|exposición|exposicion",title,re.I)
             else "otros")
        evidence=" | ".join((venue_evidence,day_evidence,line))
        items.append({"title":title,"date":day.isoformat(),"time":start,"end_time":end,
                      "venue":venue,"type":cat,"evidence":evidence,
                      "admission_type":"unknown","admission_details":None})
    return items,{"timed_lines":timed_lines,"ambiguous_lines":ambiguous}

def future_timed_rows(text,year,today,*,rollover=False):
    """Minimum visible schedule-line count for explicit date headings.

    This is only a coverage warning, not sufficient evidence for publishing.
    """
    day=None
    count=0
    for raw in text.splitlines():
        line=" ".join(raw.split())
        match=DAY.fullmatch(line)
        if match:
            number,month,explicit=match.groups()
            month=telde.MONTHS[telde.normalize(month)]
            try:
                day=dt.date(int(explicit or year+int(rollover and month==1)),month,int(number))
            except ValueError:
                day=None
        elif day and today<=day<=today+dt.timedelta(days=120) and ROW.fullmatch(line):
            count+=1
    return count
