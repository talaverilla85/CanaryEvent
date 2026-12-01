"""Reviewed official Christmas district PDF (2026–27 only).

The PDF is a multi-column poster rather than a reliable sequential text feed.
A human-reviewed mapping of each date, time, venue and route is bound to the
exact PDF SHA-256. No presumed annual recurrence. The live programme index
notices new/revised PDF links and marks them for review instead of guessing.
"""
import datetime as dt

PDF_URL="https://lpacultura.com/storage/notices/Navidad/2026/PROGRAMA%20NAVIDAD%20distritios%2027..pdf"
PDF_SHA256="a1a7d76688e71d7e3380b06205f7d99633767b6f1702e2bf54f21d241f0b2b9b"
IMAGE="https://lpacultura.com/storage/events/a37359c83eaf525e3b90fc4f3c437f0c.jpg"
SOURCE="LPA Cultura · agenda municipal oficial"
MUNICIPALITY="Las Palmas de Gran Canaria"
ISLETA="Isleta–Puerto–Guanarteme"
CIUDAD="Ciudad Alta"
TAM="Tamaraceite–San Lorenzo–Tenoya"
CENTRO="Centro"
RUTA_NORTE="Isla Perdida, Piletas, Ciudad del Campo, Lo Blanco, El Toscón Alto y Bajo, Las Mesas, Tenoya, Cuevas Blancas, Los Giles, Ladera Alta, Casa Ayala, Cañada Honda, Costa Ayala, La Galera, avenida Pepe Dámaso y La Suerte."
RUTA_SUR="Riscos Negros, El Román, La Milagrosa, San Lorenzo, Llanos María Rivera, Siete Puertas, El Zardo, Almatriche Alto y Bajo, Cuesta Blanca, Hoya Andrea, La Guillena, Las Majadillas y carretera general de Tamaraceite."
# Date (MM-DD), hour, title, named venue or actual route, category, extra.
GROUPS={
 ISLETA:[
 ('12-04','17:30','Talleres de Navidad','Plaza del Pueblo','familia',''),
 ('12-04','18:00','Castillos hinchables','Calle Presidente Alvear, frente a la iglesia del Pino','familia',''),
 ('12-05','18:00','Casa de la Navidad','Parque del Castillo de la Luz','familia',''),
 ('12-06','17:30','Talleres de Navidad','Plaza del Pilar','familia',''),
 ('12-07','17:30','Talleres de Navidad','Plaza Juan del Río Ayala','familia',''),
 ('12-08','18:30','Musical La Bella y la Bestia en Navidad','Plaza del Pilar','familia',''),
 ('12-11','17:30','Talleres de Navidad','Plaza Ferret','familia',''),
 ('12-11','20:00','Concierto de Navidad','Plaza Sagrado Corazón de Jesús, calle Caracas','musica',''),
 ('12-12','18:00','Castillos hinchables','Plaza del Pueblo','familia',''),
 ('12-13','17:30','Talleres de Navidad','Parque del Castillo de la Luz','familia',''),
 ('12-13','18:00','Casa de la Navidad','Plaza del Pilar','familia',''),
 ('12-18','17:30','Talleres de Navidad','Plaza de Las Coloradas','familia',''),
 ('12-18','18:00','Castillos hinchables','Plaza Ferret','familia',''),
 ('12-18','20:00','Concierto a la luz de las velas: Magical Christmas','Parroquia Santa María del Pino','musica',''),
 ('12-19','18:00','Casa de la Navidad','Plaza de Las Coloradas','familia',''),
 ('12-19','18:30','Circo de la Navidad – Compañía Perezoff','Plaza del Pilar','familia',''),
 ('12-20','18:00','Castillos hinchables','Plaza Pino Apolinario','familia',''),
 ('12-20','20:00','Concierto a la luz de las velas: Magical Christmas','Parroquia Nuestra Señora de la Luz','musica',''),
 ('12-21','18:00','Castillos hinchables','Nueva Isleta','familia','El cartel indica el barrio, no una plaza concreta.'),
 ('12-26','18:30','Circo de la Navidad – Compañía Perezoff','Plaza de la Luz, frente a la iglesia','familia',''),
 ('12-28','17:30','Talleres de Navidad','Plaza Farray','familia',''),
 ('12-29','17:30','Talleres de Navidad','Plaza alcalde Fernando Ortiz Wiot','familia',''),
 ('01-03','18:00','Pasacalle de los pajes de los Reyes Magos','Parque de Santa Catalina','familia','Salida del parque de Santa Catalina hasta la Plaza del Pilar.'),
 ('01-04','18:00','Pasacalle de los pajes de los Reyes Magos','Plaza de la Luz','familia','Salida de la Plaza de la Luz hasta la Plaza Manuel Becerra.'),
 ],
 CIUDAD:[
 ('12-04','17:30','Cantajuegos: La Reina de las nieves','Sala Polivalente del Distrito Ciudad Alta','familia',''),
 ('12-04','18:00','Baile navideño para mayores con chocolatada','Local social de la Plaza de Don Benito','ocio','Dirigido a mayores.'),
 ('12-05','11:00','Visita de Papá Noel','Parque Juan Pablo II','familia',''),
 ('12-06','11:00','Visita de Papá Noel','Parque de Las Rehoyas','familia',''),
 ('12-07','17:00','Visita de Papá Noel','Polígono Cruz de Piedra, plaza junto a la iglesia','familia',''),
 ('12-08','11:00','Visita de Papá Noel','Canchas deportivas de Las Torres','familia',''),
 ('12-09','17:00','Visita de Papá Noel','Parque del Canódromo','familia',''),
 ('12-10','17:00','Visita de Papá Noel','Parque de Las Olas','familia',''),
 ],
 TAM:[
 ('12-04','17:00','Merienda de los pensionistas','Polideportivo Municipal Leoncio Castellano','ocio','Organizada por Servicios Sociales del distrito; dirigida a pensionistas.'),
 ('12-12','20:30','Belén viviente','Plaza de San Lorenzo y aledaños','cultura',''),
 ('12-19','20:30','IV Encuentro de Villancicos','Plaza de San Lorenzo','musica',''),
 ('12-21','16:00','Visita itinerante de Papá Noel','Isla Perdida y barrios del distrito','familia','Recorrido anunciado: '+RUTA_NORTE),
 ('01-03','16:00','Visita itinerante de los pajes de los Reyes Magos','Isla Perdida y barrios del distrito','familia','Recorrido anunciado: '+RUTA_NORTE),
 ('01-04','16:00','Visita itinerante de los pajes de los Reyes Magos','Riscos Negros y barrios del distrito','familia','Recorrido anunciado: '+RUTA_SUR),
 ],
 CENTRO:[
 ('12-18','20:00','Concierto Parranda Guaguas','Parque San Telmo','musica',''),
 ('12-19','19:00','Belén viviente','Plaza de la iglesia de Lomo Apolinario','cultura',''),
 ('12-20','18:00','Paseo parrandero navideño cantando villancicos','Los Tarahales, La Paterna, Casablanca III y Lomo Apolinario','musica','Recorrido por esos barrios; consultar los puntos de paso.'),
 ('12-21','18:00','Paseo parrandero navideño cantando villancicos','Miller Bajo, Divina Pastora, San Francisco y San Nicolás','musica','Recorrido por esos barrios; consultar los puntos de paso.'),
 ('12-22','18:00','Paseo parrandero navideño cantando villancicos','Triana y Arenales','musica','Recorrido por ambos barrios; consultar los puntos de paso.'),
 ('12-23','18:00','Paseo parrandero navideño cantando villancicos','Alcaravaneras y Mesa y López','musica','Recorrido por ambos barrios; consultar los puntos de paso.'),
 ],
}

def verified_rows(today):
    if not dt.date(2026,11,26)<=today<=dt.date(2027,1,4):return []
    rows=[]
    for district,items in GROUPS.items():
        for date,hour,title,venue,category,extra in items:
            day=dt.date.fromisoformat(('2027' if date.startswith('01') else '2026')+'-'+date)
            if day<today:continue
            details=(f"{title}, dentro de la programación municipal Navidad en los distritos de Las Palmas de Gran Canaria. "
                     f"Distrito {district}. Fecha: {day.strftime('%d/%m/%Y')}, a las {hour} h. Lugar: {venue}. "
                     + (extra+' ' if extra else '')+"Consulta el programa oficial para posibles cambios y requisitos de acceso.")
            rows.append(dict(title=f"{title} · Navidad en {district}",start=day.isoformat()+"T"+hour+":00",end=None,
                municipality=MUNICIPALITY,venue=venue,category=category,free=None,price="",details=details,
                source_name=SOURCE,source_url=PDF_URL,status="approved",organizer_url="https://lpacultura.com/programs/navidad-2026-2027",
                image_url=IMAGE,image_alt="Cartel oficial de la Navidad en los distritos de Las Palmas de Gran Canaria",image_origin=PDF_URL,image_status="official_remote"))
    return rows
