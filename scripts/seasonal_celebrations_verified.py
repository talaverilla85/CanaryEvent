"""Reviewed 2026–27 municipal celebrations; bounded, no annual recurrence.
The official HTML announcements were checked 2026-12-12. Preserve existing
records (including cancellations) and never replace an organizer's image.
"""
import datetime as dt

NAME="Reyes y Nochevieja · programación municipal documentada 2026–2027"
LPA="https://www.lpacultura.com/news/vive-la-navidad-llenara-la-ciudad-de-musica-actividades-familiares-y-espectaculos-luminicos"
GALDAR="https://www.galdar.es/galdar-vuelve-a-convertirse-en-ciudad-navidad-a-partir-del-27-de-noviembre/"
SANTA="https://www.santaluciagc.com/mas-de-medio-centenar-de-actividades-para-celebrar-que-santa-lucia-de-tirajana-es-el-hogar-de-la-navidad/"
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

def verified_rows(today):
    if not dt.date(2026,12,12)<=today<=dt.date(2027,1,6):
        return []
    return [dict(title=title,start=start,end=end,municipality=muni,venue=venue,
                 category=cat,source_name="Ayuntamiento de "+muni+" · programación de Navidad",
                 source_url=url,organizer_url=url,details=details,free=None,price="",status="approved")
            for title,start,end,muni,venue,cat,url,details in EVENTS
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
