"""Reviewed Christmas market snapshot, 2026–27; never infer annual recurrence.

Only individually sourced dates and named places are imported. Long markets
are date ranges, with daily hours in the description, not continuous sessions.
Missing hours are not represented by midnight. Press corroboration is labelled
as such when a direct organizer publication was not available.
"""
import datetime as dt

NAME = "Mercados navideños · programación documentada 2026–2027"
MOGAN_PDF = "https://eventosmogan.com/wp-content/uploads/2026/11/ProgramaNavidadMogan26-27.pdf"
GUIDE = "https://localguidegrancanaria.com/mercados-navidenos-gran-canaria/"
PRESS = "https://www.eldiario.es/canariasahora/sociedad/navidad-toma-gran-canaria-mercadillos-navidenos-podras-visitar-2026_1_13662690.html"

# Title, start, end, municipality, venue, category, source name, source URL,
# factual detail, explicitly confirmed free admission, optional official image.
EVENTS = (
    ("Mercado navideño de Alisios", "2026-12-01", "2027-01-05", "Las Palmas de Gran Canaria", "Centro Comercial Alisios", "ocio",
     "Centro Comercial Alisios · programación oficial", "https://www.vivealisios.com/la-magia-esta-en-el-aire/",
     "Mercado navideño en el Centro Comercial Alisios del 1 de diciembre al 5 de enero. El anuncio del centro no especifica el horario del mercado; consulta su programación antes de acudir.", None,
     "https://www.vivealisios.com/wp-content/uploads/2026/11/campananavidad900x600.jpg"),
    ("Mercado de Navidad · Plaza de Canarias (Santa Catalina)", "2026-12-04", "2027-01-05", "Las Palmas de Gran Canaria", "Plaza de Canarias (trasera del parque Santa Catalina)", "ocio",
     "Ayuntamiento de Las Palmas de Gran Canaria · Vive la Navidad", "https://lpacultura.com/pages/downloads",
     "Mercado de la Ciudad de la Navidad en la plaza de Canarias. Inauguración el 4 de diciembre a las 19:00 h. Según la programación publicada: lunes a jueves 16:00–21:00, viernes a domingo 11:00–21:00; 24 y 31 cerrado, 25 de diciembre y 1 de enero 16:00–21:00. El mercado termina el 5 de enero, no el 6 (feria de atracciones).", None, ""),
    ("42.ª Feria de Artesanía de Canarias · San Telmo", "2026-12-04", "2026-12-08", "Las Palmas de Gran Canaria", "Parque San Telmo", "cultura",
     "INFECAR · Feria de Artesanía de Canarias", "https://infecar.es/ferias-y-eventos/42o-feria-de-artesania-de-canarias/",
     "Feria regional de artesanía de Canarias en el parque San Telmo, del 4 al 8 de diciembre. Es distinta de la feria de Reyes de enero. Horario de apertura pendiente de publicación por la organización.", None, ""),
    ("Beefeater Xmas Market · Faro de Maspalomas", "2026-12-04", "2026-12-08", "San Bartolomé de Tirajana", "Faro de Maspalomas", "ocio",
     "Inner Market / Agencia Guapos · programa difundido por Local Guide", GUIDE,
     "Mercadillo navideño con expositores creativos junto al Faro de Maspalomas. Mercado de 10:00 a 22:00 h cada día; programación general de 10:00 a 01:00 h. Entrada gratuita sujeta a aforo; menores acompañados y con autorización. Horarios sujetos a cambios.", 1, ""),
    ("Semillas Market · edición navideña", "2026-12-05T11:00:00", "2026-12-05T20:00:00", "Las Palmas de Gran Canaria", "La Casa de las Semillas, calle León y Castillo, 274", "ocio",
     "La Casa de las Semillas · anuncio difundido por Calendario Eventos", "https://calendarioeventos.com/evento/market-semillas-market-diciembre",
     "Mercado navideño de marcas canarias, regalos y gastronomía. Sábado 5 de diciembre de 11:00 a 20:00 h; domingo 6 de 10:00 a 19:00 h. Entrada gratuita. Información de la organización: 928 24 55 00.", 1, ""),
    ("Semillas Market · edición navideña", "2026-12-06T10:00:00", "2026-12-06T19:00:00", "Las Palmas de Gran Canaria", "La Casa de las Semillas, calle León y Castillo, 274", "ocio",
     "La Casa de las Semillas · anuncio difundido por Calendario Eventos", "https://calendarioeventos.com/evento/market-semillas-market-diciembre",
     "Segunda jornada del mercado navideño de marcas canarias, regalos y gastronomía, de 10:00 a 19:00 h. Entrada gratuita. Información de la organización: 928 24 55 00.", 1, ""),
    ("Mercado navideño Navidades del Mundo · Parque Sur", "2026-12-06", "2027-01-04", "San Bartolomé de Tirajana", "Parque del Sur, Maspalomas", "ocio",
     "Ayuntamiento de San Bartolomé de Tirajana · bases municipales", "https://www.maspalomas.com/images/stories/documents/TablonAnuncios/Anuncios/2026/20261105_ANUNCIO_DEFINITIVO_BASES_MERCADO_NAVIDE%C3%91O.PDF",
     "Mercado navideño en Parque Sur. Calendario anunciado 6 de diciembre–4 de enero, pendiente del programa definitivo; las bases contemplan hasta el 6 de enero. Horario previsto 17:00–22:30 h; 20 y 27 de diciembre y 3 de enero también 11:00–14:00 h. Cerrado el 24 y el 31 de diciembre. Confirma la programación antes de acudir.", None, ""),
    ("Mercado de Navidad de Sardina del Sur", "2026-12-11", "2026-12-13", "Santa Lucía de Tirajana", "Plaza de San Nicolás de Bari, Sardina del Sur", "ocio",
     "Ayuntamiento de Santa Lucía de Tirajana · bases oficiales", "https://www.santaluciagc.com/wp-content/uploads/2026/11/20261120_BASES_MERCADO_DE_NAVIDAD_2026.pdf",
     "Mercado navideño en la plaza de San Nicolás de Bari. Las bases municipales indican viernes 11 y sábado 12 de 10:00 a 23:00 h y domingo 13 de 10:00 a 15:00 h. Consulta el programa definitivo si se modifica el horario de apertura.", None, ""),
    ("Feria artesanal y comercial Villa de Moya en Navidad", "2026-12-12T17:00:00", "2026-12-12T21:00:00", "Moya", "Calle Miguel Hernández", "cultura",
     "Ayuntamiento de Moya · programa municipal reproducido por Norte Gran Canaria", "https://imagenes.nortegrancanaria.com/pdf/Navidad%20Moya%202026-2027.pdf",
     "Feria artesanal y comercial de Navidad en la calle Miguel Hernández. Sábado 12 de diciembre de 17:00 a 21:00 h; domingo 13 de 10:00 a 14:00 h.", None, ""),
    ("Feria artesanal y comercial Villa de Moya en Navidad", "2026-12-13T10:00:00", "2026-12-13T14:00:00", "Moya", "Calle Miguel Hernández", "cultura",
     "Ayuntamiento de Moya · programa municipal reproducido por Norte Gran Canaria", "https://imagenes.nortegrancanaria.com/pdf/Navidad%20Moya%202026-2027.pdf",
     "Segunda jornada de la feria artesanal y comercial de Navidad en la calle Miguel Hernández, de 10:00 a 14:00 h.", None, ""),
    ("Merca Navidad · Arguineguín", "2026-12-12T20:00:00", None, "Mogán", "Calle Miguel Marrero, Arguineguín", "ocio",
     "Ayuntamiento de Mogán · programa oficial de Navidad", MOGAN_PDF,
     "Mercado de artesanía y regalos desde las 20:00 h, con actuaciones de Última Llave, Kilian Viera y DJ Julián, según el programa municipal de Navidad (página 8).", None, ""),
    ("Noel’s Market · Arguineguín", "2026-12-18", "2026-12-20", "Mogán", "Explanada del SPAR de Arguineguín", "ocio",
     "Canarias Ahora · programación navideña documentada", PRESS,
     "Mercado navideño previsto del 18 al 20 de diciembre en la explanada del SPAR de Arguineguín. Fechas y recinto corroborados en la prensa local; horario y programa del organizador aún por confirmar.", None, ""),
    ("Mercado navideño de Gáldar", "2026-12-18", "2027-01-05", "Gáldar", "Calle Fernando Guanarteme", "ocio",
     "Ayuntamiento de Gáldar · Gáldar Ciudad Navidad", "https://www.galdar.es/galdar-ya-brilla-como-ciudad-navidad/",
     "Mercado navideño en la calle Fernando Guanarteme, del 18 de diciembre al 5 de enero. El programa municipal confirma fechas y ubicación; horarios específicos pendientes de publicación.", None, ""),
    ("Merca Navidad · Playa de Mogán", "2026-12-26T20:00:00", None, "Mogán", "Plaza de Las Gañanías, Playa de Mogán", "ocio",
     "Ayuntamiento de Mogán · programa oficial de Navidad", MOGAN_PDF,
     "Mercado de artesanía, regalos y alimentación desde las 20:00 h, con Versiona2, Cristian Hernández y DJ Promaster. Programa oficial municipal de Navidad, página 14.", None, ""),
    ("Feria de Reyes de Telde · Teldelandia", "2027-01-02", "2027-01-04", "Telde", "Zona comercial de San Gregorio", "familia",
     "Ayuntamiento de Telde · Teldelandia 2026", "https://www.telde.es/teldelandia-se-adentra-en-la-magia-de-la-navidad-con-una-amplia-programacion-cultural-y-familiar/",
     "Feria de Reyes del 2 al 4 de enero en el casco comercial de Telde, con ludotecas, talleres, actividades y presencia de los pajes de los Reyes Magos. El Ayuntamiento no especifica horas en su comunicado; consulta el programa definitivo.", None, ""),
)

# Poster entries held back until the exact venue or session is confirmed:
# La Aldea (5 Dec), Arucas (2–3 Jan); Semillas (19–20 Dec and 2–3 Jan).
# Mesa y López is already in the catalog; do not add a competing listing.

def verified_rows(today):
    if not dt.date(2026, 12, 1) <= today <= dt.date(2027, 1, 5):
        return []
    rows = []
    for title, start, end, muni, venue, cat, source, url, details, free, image in EVENTS:
        if dt.date.fromisoformat((end or start)[:10]) < today:
            continue
        row = dict(title=title, start=start, end=end, municipality=muni, venue=venue,
                   category=cat, free=free, price="Gratis" if free == 1 else "", details=details,
                   source_name=source, source_url=url, status="approved")
        if image:
            row.update(image_url=image, image_alt="Imagen oficial de la campaña navideña de Alisios",
                       image_origin=url, image_status="official_remote")
        rows.append(row)
    return rows

def synchronize(conn, now, today, *, upsert):
    rows = verified_rows(today)
    added = changed = 0
    for row in rows:
        result = upsert(conn, row)
        added += result == "added"
        changed += result == "changed"
    conn.execute("""INSERT INTO source_log(source,checked_at,found,added,changed,error)
        VALUES(?,?,?,?,?,?) ON CONFLICT(source) DO UPDATE SET
        checked_at=excluded.checked_at,found=excluded.found,added=excluded.added,
        changed=excluded.changed,error=excluded.error""", (NAME, now, len(rows), added, changed, ""))
    conn.commit()
    return dict(source=NAME, checked_at=now, found=len(rows), added=added, changed=changed, error="",
                method="reviewed_seasonal_snapshot")
