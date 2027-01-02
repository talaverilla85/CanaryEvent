"""Conservative export-time reconciliation of Cabildo vs municipal events.

A Cabildo entry may have a source-specific primary key, so SQLite keeps both
original records for traceability. Export avoids double cards only when the
municipal and Cabildo listings agree on normalized title, municipality and
calendar date, without contradictory exact session times/known venues.
"""
from collections import defaultdict

MUNICIPAL_PREFIXES=(
 "Ayuntamiento de Santa Brígida",
 "Ayuntamiento de Arucas",
 "Ayuntamiento de Ingenio",
 "Ayuntamiento de Teror",
 "Ayuntamiento de Artenara",
 "Ayuntamiento de Telde",
 "Ayuntamiento de Agüimes · programación de teatros",
 "Ayuntamiento de Agüimes · Teatro Cruce de Culturas",
)
CABILDO_PREFIX="Portal oficial de Eventos Gran Canaria"
def is_known_venue(text):
    val=(text or "").strip()
    return bool(val) and not val.lower().startswith(("consultar","por confirmar","pendiente"))
def is_clock(text):
    return bool(text and len(text)>10 and "T" in text)
def safe_same_program(a,b,norm):
    if is_clock(a.get("start")) and is_clock(b.get("start")):
        if a["start"][11:16]!=b["start"][11:16]:return False
    if is_known_venue(a.get("venue")) and is_known_venue(b.get("venue")):
        if norm(a["venue"])!=norm(b["venue"]):return False
    return True
def same_verified_venue(a,b,norm,municipality):
    """Strong venue match only; never infer that two different halls coincide."""
    aa=norm(a or "")
    bb=norm(b or "")
    if not aa or not bb:return False
    if aa==bb:return True
    # The municipal Gáldar culture programme spells Guaires in the venue,
    # whereas the Cabildo uses Guaire. Both refer to the same named centre.
    if norm(municipality)==norm("Gáldar"):
        aliases={norm("Centro Cultural Guaire"),norm("Centro Cultural Guaires")}
        if {aa,bb}==aliases:return True
    # A venue may include a *specific postal address* appended as a subtitle.
    # Do not allow arbitrary prefix matches: they can be separate stages.
    left=str(a or "").split(" · ",1)
    right=str(b or "").split(" · ",1)
    if len(left)>1 and norm(left[0])==bb and any(
        x in norm(left[1]) for x in ("calle","avenida","carretera","plaza","numero")):
        return True
    if len(right)>1 and norm(right[0])==aa and any(
        x in norm(right[1]) for x in ("calle","avenida","carretera","plaza","numero")):
        return True
    return False

# Only these independently documented Gáldar Guaires productions have
# different display titles on the municipal, Cabildo and ticket listings.
# Never fuzzy-match unrelated productions simply because they share a day.
GALDAR_GUIARES_TITLE_ALIASES=(
 {"todo-pa-ultima-hora","todo-pa-ultima-hora-jorge-avila"},
 {"solo-palique","solo-palique-galdar","solo-palique-humor-en-directo"},
 {"mas-alla-del-pasillo","mas-alla-del-pasillo-ivan-torres",
  "mas-alla-del-pasillo-ivan-torres-galdar"},
 {"en-busca-de-la-magia","en-busca-de-la-magia-galdar"},
 {"eureka","eureka-un-show-de-mikel-bermejo"},
)


def score(e):
    return (
        int(is_clock(e.get("start")))*8+
        int(is_known_venue(e.get("venue")))*3+
        int(bool(e.get("price") or e.get("free")==1))*3+
        int(bool(e.get("image_url")))*2+
        int(str(e.get("source_name") or "").startswith(MUNICIPAL_PREFIXES))
    )
def reconcile(events,norm):
    groups=defaultdict(list)
    for e in events:
        title_key=norm(e["title"])
        # Both official sites refer to the same market, with a shortened title.
        # Narrow this alias to its exact day and town; never merge annually or
        # conflate other markets with different dates or venues.
        if (norm(e["municipality"])==norm("Artenara")
            and str(e["start"])[:10]=="2026-10-31"
            and title_key in (norm("II Mercadillo Tradicional · Artenara"),
                              norm("II Edición del Mercadillo Tradicional de Artenara"))):
            title_key=norm("II Edición del Mercadillo Tradicional de Artenara")
        groups[(title_key,str(e["start"])[:10],norm(e["municipality"]))].append(e)
    eliminated=set()
    # For the *same printed title, date and municipality*, the event's
    # ORIGINAL cultural organizer has more direct evidence of its own
    # opening hour and hall than a reposted Cabildo listing. Some Cabildo
    # descriptions use an incorrect hall or a placeholder time; do not
    # publish two apparently identical event cards because of that.
    # Never arbitrate between two distinct primary organizers or between
    # unrelated titles using fuzzy similarity.
    PRIMARY_CULTURAL_SOURCES={
        "LPA Cultura · agenda municipal oficial",
        "Teatro Pérez Galdós · programación oficial",
        "Auditorio Alfredo Kraus · programación oficial",
        "Sociedad Filarmónica de Las Palmas · conciertos",
        "Teatro Cuyás · agenda oficial",
        "Sala Insular de Teatro · agenda oficial",
        "Ayuntamiento de Agüimes · programación de teatros",
        "Ayuntamiento de Agüimes · Teatro Cruce de Culturas"
    }
    for group in groups.values():
        originals=[e for e in group
                   if str(e.get("source_name") or "") in PRIMARY_CULTURAL_SOURCES
                   and is_known_venue(e.get("venue"))]
        aggregates=[e for e in group
                    if str(e.get("source_name") or "").startswith(CABILDO_PREFIX)]
        # Multiple primary sources may agree on the same hall and session.
        # Do not use an unverified source to override a different showtime.
        if originals and all(
            norm(other["venue"])==norm(originals[0]["venue"])
            and safe_same_program(other,originals[0],norm)
            for other in originals):
            for copied in aggregates:
                # Keep legacy priority of original cultural organizers.
                # For new stage feeds, different confirmed showtimes may
                # represent separate performances and must remain distinct.
                if (str(originals[0]["source_name"]).startswith(
                    ("Teatro Cuy", "Sala Insular", "Ayuntamiento de Agüimes"))
                    and is_clock(copied.get("start"))
                    and is_clock(originals[0].get("start"))
                    and copied["start"][11:16]!=originals[0]["start"][11:16]):
                    continue
                eliminated.add(copied["id"])
    for group in groups.values():
        if len(group)<2:continue
        muni=[e for e in group if str(e.get("source_name") or "").startswith(MUNICIPAL_PREFIXES)]
        cab=[e for e in group if str(e.get("source_name") or "").startswith(CABILDO_PREFIX)]
        for municipal in muni:
            for other in cab:
                if municipal["id"] in eliminated or other["id"] in eliminated:continue
                if not safe_same_program(municipal,other,norm):continue
                winner=max((municipal,other),key=lambda e:(score(e),-int(e["id"])))
                loser=other if winner is municipal else municipal
                eliminated.add(loser["id"])
    # Reconcile duplicate factual entries from *any* official pair or even
    # duplicate indexed Cabildo URLs, but only when exact session times and
    # named venues agree. This conservatively handles Juventud/Cabildo,
    # official municipal event pages and double-indexed performances.
    for group in groups.values():
        remaining=[e for e in group if e["id"] not in eliminated]
        if len(remaining)<2:continue
        for i,a in enumerate(remaining):
            if a["id"] in eliminated:continue
            for b in remaining[i+1:]:
                if b["id"] in eliminated:continue
                if not (is_clock(a.get("start")) and is_clock(b.get("start"))):continue
                if a["start"][11:16]!=b["start"][11:16]:continue
                if not (is_known_venue(a.get("venue")) and is_known_venue(b.get("venue"))):
                    continue
                if not same_verified_venue(a["venue"],b["venue"],norm,a["municipality"]):
                    continue
                winner=max((a,b),key=lambda e:(score(e),-int(e["id"])))
                eliminated.add(b["id"] if winner is a else a["id"])
                if a["id"] in eliminated:break
    # First-party Circuito de Artes Escénicas advertises the definitive hall
    # and session time for its own productions. The Cabildo aggregator can
    # repeat the same show with a wrong hall or an unknown time. Prefer the
    # exact named organizer's event page; leave its Cabildo record in SQLite.
    # Never apply this trust to unapproved domains or conflicting known hours.
    for group in groups.values():
        originals=[e for e in group
                   if str(e.get("source_name") or "")=="Circuito de Artes Escénicas GC"
                   and str(e.get("source_url") or "").startswith(
                       "https://artesescenicasgrancanaria.com/evento-")
                   and is_known_venue(e.get("venue")) and is_clock(e.get("start"))]
        aggregates=[e for e in group
                    if str(e.get("source_name") or "").startswith(CABILDO_PREFIX)]
        for official in originals:
            for aggregate in aggregates:
                if official["id"] in eliminated or aggregate["id"] in eliminated:continue
                if (is_clock(aggregate.get("start")) and
                    aggregate["start"][11:16]!=official["start"][11:16]):
                    continue
                eliminated.add(aggregate["id"])
    # Two independently confirmed aliases of concert listings, where
    # the ORIGINAL society or theatre programme spells out the performance
    # more fully than the secondary announcement. This does not infer
    # matches for generic performances sharing a day and location.
    def same_day_hall(a,b):
        return (
            str(a.get("start") or "")[:10]==str(b.get("start") or "")[:10]
            and is_known_venue(a.get("venue")) and is_known_venue(b.get("venue"))
            and norm(a["venue"])==norm(b["venue"])
            and (not is_clock(a.get("start")) or not is_clock(b.get("start"))
                 or a["start"][11:16]==b["start"][11:16])
        )
    for original in events:
        if original["id"] in eliminated:continue
        title=norm(original["title"])
        source=str(original.get("source_name") or "")
        for other in events:
            if original["id"]==other["id"] or other["id"] in eliminated:
                continue
            if not same_day_hall(original,other):
                continue
            second=norm(other["title"])
            other_source=str(other.get("source_name") or "")
            if (source=="Sociedad Filarmónica de Las Palmas · conciertos"
                and title.startswith(norm("Concierto Aniversario de la Sociedad Filarmónica"))
                and other_source=="Teatro Pérez Galdós · programación oficial"
                and second==norm("Concierto Aniversario")):
                eliminated.add(other["id"])
            if (source=="Sociedad Filarmónica de Las Palmas · conciertos"
                and (other_source.startswith(CABILDO_PREFIX)
                     or other_source=="Auditorio Alfredo Kraus · programación oficial")
                and str(original["start"])[:10]=="2026-11-12"
                and ("shostakovich" in title and "mussorgs" in title)
                and ("shostakovich" in second and "mussorgs" in second)):
                eliminated.add(other["id"])
    # This specific 2026 municipal performance is published by the original
    # organizer in its current programme; the Cabildo has a conflicting
    # title/artist listing at precisely the same hall and time. Keep that
    # original source row for review, but do not expose both public cards.
    current_lpa=any(e.get("source_url")=="https://lpacultura.com/events/sonidos-de-medio-mundo"
        and e.get("source_name")=="LPA Cultura · agenda municipal oficial"
        and e.get("start")=="2026-12-12T20:30:00" and e.get("end")=="2026-12-12T22:00:00"
        and norm(e.get("municipality"))==norm("Las Palmas de Gran Canaria")
        and norm(e.get("venue"))==norm("Auditorio José Antonio Ramos") for e in events)
    if current_lpa:
        for e in events:
            if (e.get("source_url")=="https://www.eventosgrancanaria.com/event/E-20261212-0002/navidad-canaria"
                and str(e.get("source_name", "")).startswith(CABILDO_PREFIX)
                and e.get("start")=="2026-12-12T20:30:00" and e.get("end")=="2026-12-12T22:00:00"
                and norm(e.get("municipality"))==norm("Las Palmas de Gran Canaria")
                and norm(e.get("venue")) in {norm("Auditorio José Antonio Ramos"),norm("Auditorio José Antonio Ramos El Auditorio José Antonio Ramos")}):
                eliminated.add(e["id"])
    # The Cuyás website migrated from /evento-... to /espectaculo/ in 2026.
    # The official Circuito feed and former Cuyás feed may retain longer
    # titles for exactly the same show. Match ONLY verified origins, identical
    # named hall, exact minute and an unambiguous title prefix or suffix.
    groups_by_session=defaultdict(list)
    for e in events:
        if e["id"] in eliminated or not is_clock(e.get("start")):
            continue
        if not is_known_venue(e.get("venue")):
            continue
        key=(str(e["start"])[:16],norm(e["municipality"]),norm(e["venue"]))
        groups_by_session[key].append(e)
    for group in groups_by_session.values():
        wp=[e for e in group if e["id"] not in eliminated
            and str(e.get("source_name"))=="Teatro Cuyás · agenda oficial"
            and str(e.get("source_url") or "").startswith(
                "https://teatrocuyas.com/espectaculo/")]
        existing=[e for e in group if e["id"] not in eliminated
            and ((str(e.get("source_name"))=="Circuito de Artes Escénicas GC"
                  and str(e.get("source_url") or "").startswith(
                      "https://artesescenicasgrancanaria.com/evento-"))
                 or (str(e.get("source_name"))=="Teatro Cuyás · agenda oficial"
                     and str(e.get("source_url") or "").startswith(
                         "https://teatrocuyas.com/evento-")))]
        for current in wp:
            if current["id"] in eliminated:continue
            title=norm(current["title"])
            for previous in existing:
                if previous["id"] in eliminated:continue
                prior=norm(previous["title"])
                shorter,longer=sorted((title,prior),key=len)
                if len(shorter)<9 or not (
                    shorter==longer or longer.startswith(shorter+"-")
                    or longer.endswith("-"+shorter)):
                    continue
                # Keep the older descriptive listing when its image has
                # a verified original source; otherwise prefer new primary.
                keep_old=bool(previous.get("image_url")) and (
                    not current.get("image_url") or len(prior)>len(title))
                eliminated.add(current["id"] if keep_old else previous["id"])
                if current["id"] in eliminated:break
    # Gáldar Guaires first-party/ticket/Cabildo announcements can use an
    # expanded show title. Match only reviewed exact aliases, a *single*
    # calendar date and a proven hall, never incompatible session times.
    guaires_groups=defaultdict(list)
    galdar=norm("Gáldar")
    hall_aliases={norm("Centro Cultural Guaire"),norm("Centro Cultural Guaires")}
    for e in events:
        if e["id"] in eliminated or norm(e.get("municipality"))!=galdar:
            continue
        if norm(e.get("venue")) not in hall_aliases:
            continue
        title=norm(e.get("title"))
        canonical=next((sorted(aliases,key=len)[0]
                        for aliases in GALDAR_GUIARES_TITLE_ALIASES
                        if title in aliases),None)
        if canonical:
            guaires_groups[(canonical,str(e.get("start") or "")[:10])].append(e)
    for group in guaires_groups.values():
        for i,a in enumerate(group):
            if a["id"] in eliminated:continue
            for b in group[i+1:]:
                if b["id"] in eliminated:continue
                if (is_clock(a.get("start")) and is_clock(b.get("start"))
                    and a["start"][11:16]!=b["start"][11:16]):
                    continue
                if not same_verified_venue(a["venue"],b["venue"],norm,"Gáldar"):
                    continue
                winner=max((a,b),key=lambda e:(score(e),
                    int(str(e.get("source_name") or "").startswith("Ayuntamiento de Gáldar")),
                    -int(e["id"])))
                eliminated.add(b["id"] if winner is a else a["id"])
                if a["id"] in eliminated:break
    # Verified one-off duplicates, matched by exact IDs, source, municipality,
    # date and clock. Keep primary-source records; never delete SQLite rows.
    # These three pairs were checked against the public catalogue 2026-12-22.
    # Three additional pairs checked in the catalogue of 2027-01-02.
    seasonal_pairs=(
        (1303,2229,"2026-12-19","San Bartolomé de Tirajana",
         "https://www.maspalomas.com/images/stories/documents/EventosFestejos/Navidad/20261217_Programa%20Navidades%20del%20Mundo%202026_ok.pdf#page=2",
         "https://www.maspalomas.com/images/stories/documents/EventosFestejos/Navidad/20261217_Programa%20Navidades%20del%20Mundo%202026_ok.pdf#page=2"),
        (2078,717,"2027-01-22T19:30:00","Las Palmas de Gran Canaria",
         "https://www.eventosgrancanaria.com/event/E-20270122-0006/mariposas-negras-en-concierto-43-fimc-enparalelo",
         "https://www.icdcultural.org/espectaculos-fimc-2026/mariposas-negras"),
        (1298,1389,"2026-12-04","Las Palmas de Gran Canaria",
         "https://lpacultura.com/pages/downloads",
         "https://www.eventosgrancanaria.com/event/E-20261204-0032/mercado-navideno-ciudad-de-la-navidad"),
        (1802,1833,"2027-01-05T16:30:00","Las Palmas de Gran Canaria",
         "https://www.lpacultura.com/events/2422-gran-cabalgata-ssmm-reyes-magos-de-oriente",
         "https://www.eventosgrancanaria.com/event/E-20270105-0001/gran-cabalgata-ssmm-reyes-magos-de-oriente"),
        (1695,1818,"2027-01-01T00:30:00","Agüimes",
         "https://www.tureservaonline.es/es/events/fiesta-ano-nuevo-2027",
         "https://www.eventosgrancanaria.com/event/E-20270101-0002/fiesta-ano-nuevo-2027"),
        (1031,1129,"2027-01-02T17:00:00","Las Palmas de Gran Canaria",
         "https://cclasarenas.com/club-arenillo-programacion-navidad-2026/",
         "https://cclasarenas.com/club-arenillo-programacion-navidad-2026/"),
    )
    by_id={e["id"]:e for e in events}
    for keep,copy,start,muni,primary,secondary in seasonal_pairs:
        a,b=by_id.get(keep),by_id.get(copy)
        if (a and b and keep not in eliminated and
            a.get("start")==b.get("start")==start and
            a.get("municipality")==b.get("municipality")==muni and
            a.get("source_url")==primary and b.get("source_url")==secondary):
            eliminated.add(copy)
    # The 5 January 2027 Arucas agenda card lacks the clock, but its source
    # is the exact individual poster linked by the timed municipal card.
    a,b=by_id.get(2121),by_id.get(2237)
    if (a and b and a["id"] not in eliminated and
        a.get("start")=="2027-01-05T19:00:00" and b.get("start")=="2027-01-05" and
        a.get("municipality")==b.get("municipality")=="Arucas" and
        a.get("source_url")=="https://www.arucas.org/modules.php?file=ver_gen&id=TVRBd05EQT0%3D&mod=portal" and
        b.get("source_url")=="https://www.arucas.org/modules.php?mod=portal&file=ver_gen&id=TVRBeE1UVT0=" and
        a.get("title")=="Cabalgata de Reyes en Arucas" and b.get("title")=="CABALGATA DE REYES"):
        eliminated.add(2237)
    return [e for e in events if e["id"] not in eliminated]
