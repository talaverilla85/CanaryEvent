"""Editorial safeguards for scraped event copy before SQLite / JSON / Postgres.

The organiser's listing sometimes embeds WordPress HTML/Read More links in
descriptions. Extract plain text safely; never expose HTML syntax in an event.
One official Santa Brígida excursion has additional verified, time-bounded facts
which the municipal index omitted. Those facts must not be used in later years.
"""
from __future__ import annotations

import html
import re
from bs4 import BeautifulSoup

TRIP_SOURCE = (
    "https://eventos.santabrigida.es/eventos/"
    "salida-cultural-jardin-de-la-marquesa/"
)
TRIP_DATE = "2026-11-27"
TRIP_VENUE = "Club Municipal de Mayores de Santa Brígida"
BAILE_SOURCE = "https://eventos.santabrigida.es/eventos/baile-especial-fin-de-ano-5/"
BAILE_DATE = "2026-12-30"


def plain_description(value):
    """Remove publisher markup and 'Read more' furniture without deleting text."""
    text = html.unescape(str(value or "").replace("\\n", " ").replace("\\t", " "))
    has_markup = bool(re.search(r"<\s*[/!]?\s*[a-z][^>]*>", text, re.I))
    has_teaser = False
    if has_markup:
        soup = BeautifulSoup(text, "html.parser")
        for a in soup.select("a.read-more, a[aria-label^='Leer más'], .read-more"):
            has_teaser = True
            a.decompose()
        for bad in soup.select("script, style, iframe, svg"):
            bad.decompose()
        text = soup.get_text(" ", strip=True)
    text = re.sub(r"\s+", " ", html.unescape(text)).strip()
    if has_teaser or re.search(r"\s(?:Leer más|Leer mas)\s*$", text, re.I):
        text = re.sub(r"\s*(?:\.\.\.|…)\s*(?:Leer m[aá]s)?\s*$", "", text, flags=re.I)
        text = text.rstrip(" .") + ". Consulta la publicación original para ampliar la información."
    return text


def normalize_event(record):
    """Return copy with verified content and safe plain text; never infer coordinates."""
    item = dict(record)
    item["details"] = plain_description(item.get("details", ""))
    if (item.get("source_url") == TRIP_SOURCE and
            str(item.get("start", "")).startswith(TRIP_DATE) and
            item.get("source_name", "").startswith("Ayuntamiento de Santa Brígida")):
        item["venue"] = TRIP_VENUE
        item["price"] = "16 € almuerzo + 6 € entrada"
        item["free"] = 0
        item["details"] = (
            "Salida cultural organizada por el Club Municipal de Mayores de "
            "Santa Brígida para visitar el Jardín de la Marquesa, en Arucas, "
            "con almuerzo posterior en el Restaurante Balcón de Zamora, "
            "en Valleseco. Precio anunciado: 16 € por el almuerzo y 6 € "
            "por la entrada al jardín; transporte y seguro gratuitos a "
            "cargo de la Concejalía de Mayores y Servicios Sociales. "
            "Actividad dirigida a socios del Club de Mayores; el público "
            "general solo puede participar si quedan plazas libres. "
            "Inscripción presencial anunciada del 16 al 18 de noviembre "
            "(8:00–14:00), o hasta completar aforo. "
            "Información: 928 644 242. "
            "La fuente identifica el Club de Mayores como local, "
            "pero no confirma el punto exacto de encuentro o salida. "
            "Consulta a la organización antes de desplazarte."
        )
    if (item.get("source_url") == BAILE_SOURCE and
            str(item.get("start", "")).startswith(BAILE_DATE) and
            item.get("source_name", "").startswith("Ayuntamiento de Santa Brígida")):
        # Official event body (verified 2026-12-21) repeats 18:00–22:00
        # and explicitly confirms free admission, unlike the calendar header.
        item["start"] = BAILE_DATE + "T18:00:00"
        item["end"] = BAILE_DATE + "T22:00:00"
        item["free"] = 1
        item["price"] = "Gratis hasta completar aforo"
        item["venue"] = TRIP_VENUE
        item["details"] = (
            "Baile especial de fin de año organizado por el Club Municipal "
            "de Mayores de Santa Brígida, con música de Demelza y Raúl y "
            "campanadas simbólicas. Entrada gratuita con aforo limitado: "
            "prioridad para socios y acceso al público general si quedan plazas. "
            "El texto de la ficha municipal indica de 18:00 a 22:00, aunque "
            "su cabecera señala las 17:00. Confirma la hora con el club "
            "antes de acudir (928 644 242)."
        )
    # Final municipal programme supersedes preliminary stall tender. Keep
    # the original import key (calculated before normalization) and event ID.
    if (item.get("source_url") == "https://www.maspalomas.com/images/stories/documents/TablonAnuncios/Anuncios/2026/20261105_ANUNCIO_DEFINITIVO_BASES_MERCADO_NAVIDE%C3%91O.PDF"
            and item.get("title") == "Mercado navideño Navidades del Mundo · Parque Sur"
            and item.get("start") in ("2026-12-06", "2026-12-19")
            and item.get("municipality") == "San Bartolomé de Tirajana"):
        item.update(
            start="2026-12-19",
            end="2027-01-03",
            source_name="Ayuntamiento de San Bartolomé de Tirajana · programación de Navidad",
            source_url="https://www.maspalomas.com/images/stories/documents/EventosFestejos/Navidad/20261217_Programa%20Navidades%20del%20Mundo%202026_ok.pdf#page=2",
            organizer_url="https://www.maspalomas.com/images/stories/documents/EventosFestejos/Navidad/20261217_Programa%20Navidades%20del%20Mundo%202026_ok.pdf",
            details="El mercado navideño forma parte de Navidades del Mundo, programa familiar municipal del Parque del Sur de Maspalomas, del 19 de diciembre al 3 de enero. El calendario definitivo indica apertura de las actividades de 17:00 a 21:00 los días 19, 21, 22, 23, 25, 26, 28, 29 y 30 de diciembre y 2 de enero; los días 20 y 27 de diciembre y 3 de enero, de 10:00 a 14:00 y de 17:00 a 21:00. Sin actividades los días 24 y 31 de diciembre y 1 de enero. Consulta las fichas individuales de cada actuación en la agenda; el programa no indica precio del mercado.",
        )
    return item
