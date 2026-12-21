"""Reviewed 2026–27 municipal celebrations; bounded, no annual recurrence.
The official HTML announcements were checked 2026-12-12. Preserve existing
records (including cancellations) and never replace an organizer's image.
"""
import datetime as dt

NAME="Reyes y Nochevieja · programación municipal documentada 2026–2027"
LPA="https://www.lpacultura.com/news/vive-la-navidad-llenara-la-ciudad-de-musica-actividades-familiares-y-espectaculos-luminicos"
GALDAR="https://www.galdar.es/galdar-vuelve-a-convertirse-en-ciudad-navidad-a-partir-del-27-de-noviembre/"
SANTA="https://www.santaluciagc.com/mas-de-medio-centenar-de-actividades-para-celebrar-que-santa-lucia-de-tirajana-es-el-hogar-de-la-navidad/"

# Official publications checked 2026-12-21; the PDF is the municipality's own programme.
TEROR="https://teror.es/navidad-2026/"
ARUCAS="https://www.arucas.org/modules.php?file=ver_gen&id=TVRBd05EQT0%3D&mod=portal"
AGUIMES="https://aguimes.es/aguimes-celebra-la-navidad-con-mas-de-40-actividades-en-todos-los-barrios/"
MOGAN="https://eventosmogan.com/wp-content/uploads/2026/11/ProgramaNavidadMogan26-27.pdf"
EVENTS=(
 ("Fiesta de Nochevieja en Santa Catalina","2026-12-31T22:00:00","2027-01-01T05:30:00","Las Palmas de Gran Canaria","Recinto de Santa Catalina","musica",LPA,
  "Celebración municipal de Nochevieja en Santa Catalina desde las 22:00 del 31 de diciembre hasta las 05:30 del 1 de enero, con música de varias formaciones. El Ayuntamiento anuncia fuegos artificiales a las 23:59 desde Los Muellitos, en La Cícer. Consulta las condiciones de acceso y posibles cambios."),
 ("Campanadas, fuegos artificiales y verbena de Fin de Año en Gáldar","2026-12-31T23:30:00",None,"Gáldar","Plaza de Santiago","musica",GALDAR,
  "La plaza de Santiago recibe el año nuevo con campanadas, fuegos artificiales y música de Armonía Show y DJ Aythami. La Concejalía de Cultura y Fiestas anuncia el comienzo a las 23:30; no ha precisado la hora de cierre en su comunicado."),
 ("Preuvas de Nochevieja en Vecindario","2026-12-31",None,"Santa Lucía de Tirajana","Plaza de Los Algodoneros","ocio",SANTA,
  "Celebración anticipada de fin de año en la plaza de Los Algodoneros de Vecindario, dentro del programa municipal de Navidad. El comunicado confirma el día 31 de diciembre y el recinto; consulta el horario definitivo antes de acudir."),
 ("Llegada de SSMM Reyes Magos de Oriente","2027-01-05T11:00:00","2027-01-05T14:00:00","Las Palmas de Gran Canaria","Base Naval","familia","https://www.lpacultura.com/events/2421-llegada-de-ssmm-reyes-magos-de-oriente",
  "Recepción de Melchor, Gaspar y Baltasar en la Base Naval de Las Palmas de Gran Canaria, antes de su desfile por la ciudad. La agenda municipal de Navidad 2026–2027 anuncia el martes 5 de enero de 11:00 a 14:00."),
 ("Gran Cabalgata SSMM Reyes Magos de Oriente","2027-01-05T16:30:00","2027-01-05T21:30:00","Las Palmas de Gran Canaria","Calle Juan Rejón (salida)","familia","https://www.lpacultura.com/events/2422-gran-cabalgata-ssmm-reyes-magos-de-oriente",
  "Cabalgata de Reyes con carrozas y animación por las calles de Las Palmas de Gran Canaria. El programa municipal fija la salida en la calle Juan Rejón, en La Isleta, y la llegada al parque de San Telmo. Horario anunciado: martes 5 de enero de 16:30 a 21:30."),
 ("Entrega de llaves a los Reyes Magos en Vecindario","2027-01-05",None,"Santa Lucía de Tirajana","Plaza de San Rafael","familia",SANTA,
  "El Ayuntamiento de Santa Lucía de Tirajana anuncia la entrega de las llaves a los Reyes Magos el 5 de enero en la plaza de San Rafael de Vecindario. El comunicado no especifica la hora del acto; consulta la programación oficial.")
)

# Additional individually verified acts absent from the public 2026-12-21 agenda.
EXPANSION_EVENTS=(
 ("Concierto de Navidad de la Banda de Música de Teror","2026-12-25T20:00:00",None,"Teror","Basílica del Pino","musica",TEROR,"Concierto navideño de la banda local en la Basílica del Pino. Comienza a las 20:00 el día de Navidad; el programa municipal no detalla el precio."),
 ("Tardeo de Fin de Año en Teror","2026-12-31T16:00:00",None,"Teror","Carpa de la Plaza de Sintes","musica",TEROR,"Despedida del año con Los Lola a las 16:00, Star Music a las 18:00 y brindis con DJ Promaster a las 20:00. El programa no anuncia hora de finalización."),
 ("Cabalgata y recepción de Reyes Magos en Teror","2027-01-05T18:00:00",None,"Teror","Paseo González Díaz (salida)","familia",TEROR,"Desfile desde el paseo González Díaz hasta la plaza de Sintes. Después del recorrido, la carpa de la plaza acogerá la recepción de los Reyes."),
 ("Mercadillo de Reyes de Arucas","2027-01-02T11:00:00","2027-01-02T22:00:00","Arucas","Parque de las Flores","ocio",ARUCAS,"Mercadillo de Reyes en el Parque de las Flores, anunciado para los días 2 y 3 de enero de 11:00 a 22:00. Esta ficha corresponde al sábado."),
 ("Mercadillo de Reyes de Arucas","2027-01-03T11:00:00","2027-01-03T22:00:00","Arucas","Parque de las Flores","ocio",ARUCAS,"Segunda jornada del mercadillo de Reyes en el Parque de las Flores, de 11:00 a 22:00."),
 ("Llegada de los Reyes Magos a Arucas","2027-01-05T12:00:00",None,"Arucas","Iglesia de San Juan Bautista","familia",ARUCAS,"Recepción de los Reyes de Oriente al mediodía en la iglesia de San Juan Bautista, tras un desfile por León y Castillo y la calle Reloj."),
 ("Cabalgata de Reyes en Arucas","2027-01-05T19:00:00",None,"Arucas","Plaza de la Constitución (llegada)","familia",ARUCAS,"Cabalgata por el casco histórico desde las 19:00. Termina en la plaza de la Constitución con la entrega de la llave de la ciudad."),
 ("Guateque Familiar de Agüimes","2026-12-26",None,"Agüimes","Recinto Ferial de Agüimes (Cruce de Arinaga)","familia",AGUIMES,"Despedida anticipada del año con El Combo Dominicano, Los Salvapantallas, Los 600, Señor Natilla y sesiones de DJ. Entrada gratuita hasta completar aforo. La noticia municipal no indica la hora de apertura."),
 ("Último Tardeo del Año en Arinaga","2026-12-31",None,"Agüimes","Caseta del Muelle de Arinaga","musica",AGUIMES,"Celebración de fin de año en la Caseta del Muelle. El comunicado municipal no precisa el horario ni el precio."),
 ("Fiesta de Fin de Año en Agüimes","2026-12-31",None,"Agüimes","Plaza del Rosario","musica",AGUIMES,"Celebración de Nochevieja en la plaza del Rosario con actuaciones de Aseres y DJ Antonio Boada. Horario concreto no detallado en el anuncio."),
 ("Pasacalle y llegada de Reyes Magos a Arinaga","2027-01-05T11:00:00",None,"Agüimes","El Canal de Arinaga (salida)","familia",AGUIMES,"Pasacalle de El Canal hasta El Muelle desde las 11:00, llegada de los Reyes a mediodía y posterior paseo real por los barrios."),
 ("Espectáculo familiar de Reyes en Arinaga","2027-01-05T13:00:00",None,"Agüimes","Plaza de Arinaga","familia",AGUIMES,"Espectáculo para familias en la plaza de Arinaga dentro de la jornada municipal de Reyes."),
 ("Magna Cabalgata de Reyes de Agüimes","2027-01-05T19:30:00",None,"Agüimes","Casco histórico de Agüimes","familia",AGUIMES,"Desfile tradicional organizado por la Asociación La Salle. El Ayuntamiento confirma su celebración el 5 de enero desde las 19:30 por el casco de Agüimes."),
 ("Precampanadas de Fin de Año en Puerto Rico","2026-12-31T11:00:00",None,"Mogán","Playa de Puerto Rico","musica",MOGAN,"Brindis de precampanadas en la playa con música y uvas, anunciado para las 11:00 en el programa de Navidad de Mogán."),
 ("Fiesta de Fin de Año en Arguineguín","2027-01-01T00:30:00",None,"Mogán","Plaza Pérez Galdós, Arguineguín","musica",MOGAN,"Fiesta tras la medianoche de Nochevieja con la Orquesta La Leyenda y los DJ Aroa y Airsho Ortega."),
 ("Fiesta de Fin de Año en Playa de Mogán","2027-01-01T00:10:00",None,"Mogán","Plaza Dr. Pedro Betancor León, Playa de Mogán","musica",MOGAN,"Actuaciones de Yoni y Aya y el Grupo Una Más para dar la bienvenida a 2027, a partir de las 00:10."),
 ("Campanadas y fiesta de Fin de Año en Mogán pueblo","2027-01-01T00:00:00",None,"Mogán","Plaza Sarmiento y Coto, Mogán pueblo","musica",MOGAN,"Campanadas a medianoche y música desde las 00:10, con Grupo Una Más, Grupo Aquarela y DJ Promaster."),
 ("Cabalgata de Reyes de Arguineguín","2027-01-05T18:00:00",None,"Mogán","Acceso al Muelle de Arguineguín (salida)","familia",MOGAN,"Desfile desde el muelle hasta plaza Pérez Galdós, con entrega de la llave y recogida de cartas. El programa prevé un tramo sin ruido hasta la playa de Las Marañuelas."),
 ("Auto de Reyes Magos en Mogán","2027-01-05T20:30:00",None,"Mogán","Iglesia de San Antonio de Padua, Mogán pueblo","familia",MOGAN,"Representación del Auto de Reyes a las 20:30, en la iglesia de San Antonio de Padua.")
)
FREE_TITLES={"Guateque Familiar de Agüimes"}

def verified_rows(today):
    if not dt.date(2026,12,12)<=today<=dt.date(2027,1,6):
        return []
    entries=EVENTS+(EXPANSION_EVENTS if today>=dt.date(2026,12,21) else ())
    return [dict(title=title,start=start,end=end,municipality=muni,venue=venue,
                 category=cat,source_name="Ayuntamiento de "+muni+" · programación de Navidad",
                 source_url=url,organizer_url=url,details=details,
                 free=1 if title in FREE_TITLES else None,
                 price="Gratis hasta completar aforo" if title in FREE_TITLES else "",status="approved")
            for title,start,end,muni,venue,cat,url,details in entries
            if (end or start)[:10]>=today.isoformat()]

def synchronize(conn,now,today,*,upsert,dedup_key):
    rows=verified_rows(today)
    added=changed=preserved=0
    for row in rows:
        old=conn.execute("SELECT id,status FROM events WHERE dedup_key=?",(dedup_key(row),)).fetchone()
        if old:
            preserved+=1
            continue
        result=upsert(conn,row)
        added+=result=="added"
        changed+=result=="changed"
    conn.execute("""INSERT INTO source_log(source,checked_at,found,added,changed,error)
        VALUES(?,?,?,?,?,?) ON CONFLICT(source) DO UPDATE SET
        checked_at=excluded.checked_at,found=excluded.found,added=excluded.added,
        changed=excluded.changed,error=excluded.error""",(NAME,now,len(rows),added,changed,""))
    conn.commit()
    return dict(source=NAME,checked_at=now,found=len(rows),added=added,changed=changed,error="",preserved=preserved,
                method="reviewed_official_seasonal_snapshot")
