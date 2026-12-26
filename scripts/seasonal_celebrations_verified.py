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
# Second review on 2026-12-22, cross-checked against the published catalogue.
GALDAR_PDF="https://www.galdar.es/wp-content/uploads/2026/11/Programa-Galdar-Ciudad-Navidad-26-27.pdf#page=13"
INGENIO_PDF="https://ingenio.es/wp-content/uploads/2026/11/Revista_Navidad_web.pdf"
SBT="https://www.maspalomas.com/mnunotprensa/3125-2026-pr-el-pasacalles-la-estrella-de-oriente-anunciara-las-navidades-del-mundo"
GUIA_PDF="https://santamariadeguia.es/wp-content/uploads/2026/11/Programa-Navidad-Guia-26-27.pdf#page=9"
SECOND_EXPANSION=(
 ("Llegada de Reyes Magos a Gáldar","2027-01-05T12:00:00",None,"Gáldar","Estadio de Barrial","familia",GALDAR_PDF,"El programa de Gáldar anuncia un espectáculo infantil a las 11:00 en el estadio de Barrial y la llegada de los Reyes en helicóptero a las 12:00. Consulta las condiciones de acceso."),
 ("Cabalgata de Reyes en Gáldar","2027-01-05T17:00:00",None,"Gáldar","Paseo de los Guanartemes (salida)","familia",GALDAR_PDF,"Desfile de los Reyes por las calles del casco histórico desde el paseo de los Guanartemes. El programa municipal anuncia la salida a las 17:00; no especifica la hora final."),
 ("Auto de Reyes Magos en Gáldar","2027-01-05T19:00:00",None,"Gáldar","Plaza de Santiago","familia",GALDAR_PDF,"Representación del Auto de Reyes Magos a las 19:00 en la plaza de Santiago, después de la cabalgata. La programación de la ciudad continúa a las 21:00 con un concierto."),
 ("XXII Fiesta de Fin de Año en Ingenio","2026-12-31T23:30:00","2027-01-01T06:00:00","Ingenio","Plaza de la Candelaria","musica",INGENIO_PDF,"La carpa de la plaza abre la fiesta a las 23:30 con DJ Valdy, Tony Bob y Sam-myto; en la explanada junto al Ayuntamiento actúan Paco Guedes, Ulises Acosta y Señor Natilla desde las 00:15. Ambas zonas terminan a las 06:00."),
 ("Recepción de los Reyes Magos en Ingenio","2027-01-05T10:00:00",None,"Ingenio","Campo de Fútbol Municipal Cristóbal Herrera","familia",INGENIO_PDF,"La revista municipal de Navidad anuncia la recepción de los Reyes a las 10:00 en el campo de fútbol Cristóbal Herrera. Consulta el programa antes de desplazarte."),
 ("Cabalgata de Reyes Magos en Ingenio","2027-01-05T18:30:00",None,"Ingenio","Casa del Obispo (salida)","familia",INGENIO_PDF,"La cabalgata sale a las 18:30 de la Casa del Obispo y termina en la plaza de la Coronación, según la revista navideña del Ayuntamiento. No consta hora de finalización."),
 ("Cabalgata de Reyes Magos en Maspalomas","2027-01-05T17:30:00",None,"San Bartolomé de Tirajana","Centro Comercial Yumbo (salida)","familia",SBT,"El desfile comienza en el Yumbo, sigue por las avenidas de Tirajana y Tunte y termina en el Pabellón Municipal de San Fernando. El Ayuntamiento anuncia recepción a las 20:00 y después música de Los Lola."),
 ("Precampanadas de Fin de Año en El Tablero","2026-12-27T21:00:00",None,"San Bartolomé de Tirajana","Plaza de El Tablero","musica",SBT,"Celebración anticipada de fin de año con Mejor con copas, DJ Twinyi y Ochentour desde las 21:00. La noticia municipal no indica precio ni hora de cierre."),
 ("Campanadas infantiles en Playa del Inglés","2026-12-27T11:00:00","2026-12-27T19:00:00","San Bartolomé de Tirajana","Playa del Inglés","familia",SBT,"Jornada de campanadas para niños con hinchables acuáticos, talleres y actuaciones en directo, de 11:00 a 19:00. La noticia municipal no detalla el acceso ni la ubicación dentro de la playa."),
 ("Concierto de Año Nuevo de Olga Cerpa y Mestisay","2027-01-01T18:30:00",None,"San Bartolomé de Tirajana","Mirador de Las Dunas","musica",SBT,"Concierto de bienvenida al nuevo año con Olga Cerpa y Mestisay a las 18:30 en el Mirador de Las Dunas, anunciado por el área municipal de Cultura."),
 ("Fiesta de Fin de Año en San Fernando de Maspalomas","2026-12-31",None,"San Bartolomé de Tirajana","Plaza Parque de San Fernando de Maspalomas","musica",SBT,"El Ayuntamiento confirma la despedida del año con música y cotillón en San Fernando; las bases municipales de instalación de chiringuitos identifican la plaza Parque. Horario y condiciones concretas pendientes de publicación."),
 ("Fiesta de Fin de Año en Castillo del Romeral","2026-12-31",None,"San Bartolomé de Tirajana","Plaza de la Paz (Castillo del Romeral)","musica",SBT,"Celebración municipal con música y cotillón en Castillo del Romeral. Las bases municipales de chiringuitos identifican la plaza de la Paz. El anuncio no precisa el horario ni el precio."),
 ("Fiesta de Fin de Año en Tunte","2026-12-31",None,"San Bartolomé de Tirajana","Plaza de Tunte","musica",SBT,"Despedida del año con música y cotillón, según el anuncio municipal. Las bases de chiringuitos de las fiestas identifican la plaza de Tunte. Horario y precio no publicados."),
 ("Cabalgata de Reyes Magos en Santa María de Guía","2027-01-05T17:30:00",None,"Santa María de Guía","Casco histórico de Santa María de Guía","familia",GUIA_PDF,"La programación oficial anuncia el desfile a las 17:30 por las calles Marqués del Muni y Médico Estévez hasta la iglesia matriz. Después tendrá lugar un espectáculo infantil en Plaza Grande y la entrega de las llaves. Consulta la salida actualizada en el programa.")
)
# Third review: municipal PDFs and a corroborated local-media reproduction.
SAN_MATEO_MEDIA="https://nublo.tv/index.php/vega-de-san-mateo-navidad-26-27/"
VALSEQUILLO_PDF="https://www.valsequillogc.es/ayto3/wp-content/uploads/2026/12/Programa-Navidad-Valsequillo-2026.pdf#page=25"
THIRD_EXPANSION=(
 ("Concierto navideño de Pedro Manuel Afonso","2026-12-23T19:30:00",None,"Vega de San Mateo","Local Sociocultural","musica",SAN_MATEO_MEDIA,"Concierto de Pedro Manuel Afonso a las 19:30, según la programación municipal reproducida por Nublo TV y Canarias Fiestas. Consulta el acceso antes de acudir."),
 ("Taller de LEGO en San Mateo","2026-12-29T12:00:00",None,"Vega de San Mateo","Biblioteca Municipal, calle del Agua","familia",SAN_MATEO_MEDIA,"Taller de LEGO a las 12:00 en la biblioteca, con inscripción previa según la programación reproducida por medios locales. Consulta disponibilidad y condiciones."),
 ("Concierto de Navidad de Besay Pérez","2026-12-30T19:30:00",None,"Vega de San Mateo","Local Sociocultural","musica",SAN_MATEO_MEDIA,"Concierto de Besay Pérez a las 19:30, recogido en la programación municipal reproducida por medios locales. No consta precio en los anuncios consultados."),
 ("Fin de Año de Día en San Mateo","2026-12-31T11:00:00",None,"Vega de San Mateo","Alameda de Santa Ana y Plaza Nuestra Señora del Pino","musica",SAN_MATEO_MEDIA,"Celebración diurna desde las 11:00 con campanadas al mediodía. El programa reproducido por medios locales anuncia animación musical; consulta cualquier cambio."),
 ("Cabalgata de Reyes Magos en San Mateo","2027-01-05T17:00:00",None,"Vega de San Mateo","Casco histórico de Vega de San Mateo","familia",SAN_MATEO_MEDIA,"Cabalgata anunciada a las 17:00 en la programación municipal reproducida por Nublo TV y Canarias Fiestas. Consulta el recorrido y los detalles de salida antes de acudir."),
 ("Nochevieja anticipada en Valsequillo","2026-12-26T21:00:00",None,"Valsequillo","Plaza de Tifariti","musica",VALSEQUILLO_PDF,"Fiesta de fin de año anticipada desde las 21:00, con Los Coquillos, Yoni y Aya, Armonía Show y DJ. Entrada gratuita según el programa municipal; el concierto de Los Coquillos forma parte de la misma celebración."),
 ("Cabalgata de Reyes Magos en Tenteniguada","2027-01-05T19:30:00",None,"Valsequillo","Calles de Tenteniguada","familia",VALSEQUILLO_PDF,"Cabalgata por las calles de Tenteniguada a las 19:30 según el programa municipal. Consulta el punto exacto de salida en los avisos del Ayuntamiento."),
 ("Gran Fiesta de Fin de Año en Santa María de Guía","2026-12-31T12:00:00",None,"Santa María de Guía","Plaza Grande","musica",GUIA_PDF,"Despedida del año en Plaza Grande desde las 12:00, con campanadas a las 18:00 según el programa municipal. No consta precio en la información consultada.")
)
# Official municipal final programme, published 17 December. Reviewed on 26
# December from pages 2 (permanent activities) and 3 (individual acts).
# Publish the upcoming named acts, not a generic poster or fabricated sessions.
# Morning and evening recurring activity/photocall slots have distinct titles
# because the stable municipal deduplication key includes title and date.
SBT_PARK_PROGRAMME="https://www.maspalomas.com/images/stories/documents/EventosFestejos/Navidad/20261217_Programa%20Navidades%20del%20Mundo%202026_ok.pdf"
SBT_PARK_EVENTS=(
 ("Navidades del Mundo: actividades familiares de tarde","2026-12-26T17:00:00","2026-12-26T21:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=2",
  "Sesión de actividades familiares de Navidades del Mundo en el Parque del Sur de Maspalomas, sábado 26 de diciembre, de 17:00 a 21:00. Pintacaras, castillos hinchables, manualidades, Casa de la Navidad, patinaje, tren navideño, puestos del mercado, food trucks y exposición temática. El programa municipal no especifica precios de las actividades ni requisitos de acceso."),
 ("Photocall infantil de Navidades del Mundo (tarde)","2026-12-26T18:00:00","2026-12-26T20:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Sesión de fotografías con un personaje infantil en el Parque del Sur de Maspalomas el sábado 26 de diciembre, entre las 18:00 y las 20:00. El programa no identifica al personaje ni señala condiciones de reserva."),
 ("Pasacalles «Cascanueces»","2026-12-26T17:30:00","2026-12-26T18:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Desfile familiar «Cascanueces» integrado en las Navidades del Mundo de Maspalomas. Se celebra el sábado 26 de diciembre a partir de las 17:30, en el Parque del Sur; el programa indica que los pasacalles terminan a las 18:00."),
 ("Aníbal el Mago: Regalos con Magia","2026-12-26T18:00:00",None,"San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Actuación infantil de magia a cargo de Aníbal. Se celebra el sábado 26 de diciembre a las 18:00 en el Teatrillo de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial no indica hora de finalización ni detalla precio o condiciones de acceso."),
 ("Las Fantásticas Aventuras de los Hermanos Grimm","2026-12-26T19:00:00",None,"San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Espectáculo familiar inspirado en los cuentos de los hermanos Grimm. Se celebra el sábado 26 de diciembre a las 19:00 en el Gran Teatro de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial no indica hora de finalización ni detalla precio o condiciones de acceso."),
 ("Navidades del Mundo: actividades familiares de mañana","2026-12-27T10:00:00","2026-12-27T14:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=2",
  "Sesión de actividades familiares de Navidades del Mundo en el Parque del Sur de Maspalomas, domingo 27 de diciembre, de 10:00 a 14:00. Pintacaras, castillos hinchables, manualidades, Casa de la Navidad, patinaje, tren navideño, puestos del mercado, food trucks y exposición temática. El programa municipal no especifica precios de las actividades ni requisitos de acceso."),
 ("Photocall infantil de Navidades del Mundo (mañana)","2026-12-27T12:00:00","2026-12-27T14:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Sesión de fotografías con un personaje infantil en el Parque del Sur de Maspalomas el domingo 27 de diciembre. El horario oficial es de 12:00 a 14:00; el programa no identifica al personaje ni indica si se necesita reserva."),
 ("Navidades del Mundo: actividades familiares de tarde","2026-12-27T17:00:00","2026-12-27T21:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=2",
  "Sesión de actividades familiares de Navidades del Mundo en el Parque del Sur de Maspalomas, domingo 27 de diciembre, de 17:00 a 21:00. Pintacaras, castillos hinchables, manualidades, Casa de la Navidad, patinaje, tren navideño, puestos del mercado, food trucks y exposición temática. El programa municipal no especifica precios de las actividades ni requisitos de acceso."),
 ("Photocall infantil de Navidades del Mundo (tarde)","2026-12-27T18:00:00","2026-12-27T20:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Sesión de fotografías con un personaje infantil en el Parque del Sur de Maspalomas el domingo 27 de diciembre, entre las 18:00 y las 20:00. El programa no identifica al personaje ni señala condiciones de reserva."),
 ("Pasacalles «Navidad de Cuento»","2026-12-27T17:30:00","2026-12-27T18:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Desfile familiar «Navidad de Cuento» integrado en las Navidades del Mundo de Maspalomas. Se celebra el domingo 27 de diciembre a partir de las 17:30, en el Parque del Sur; el programa indica que los pasacalles terminan a las 18:00."),
 ("La Urbana","2026-12-27T09:00:00","2026-12-27T18:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","ocio",SBT_PARK_PROGRAMME+"#page=3",
  "Cita denominada La Urbana en el calendario municipal. Se celebra el domingo 27 de diciembre a las 09:00 en el Gran Teatro de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial indica finalización a las 18:00 ni detalla precio o condiciones de acceso."),
 ("DJ Tami en Navidad","2026-12-27T18:00:00",None,"San Bartolomé de Tirajana","Parque del Sur, Maspalomas","musica",SBT_PARK_PROGRAMME+"#page=3",
  "Actuación de DJ Tami dentro de las Navidades del Mundo. Se celebra el domingo 27 de diciembre a las 18:00 en el Teatrillo de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial no indica hora de finalización ni detalla precio o condiciones de acceso."),
 ("Navidades del Mundo: actividades familiares de tarde","2026-12-28T17:00:00","2026-12-28T21:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=2",
  "Sesión de actividades familiares de Navidades del Mundo en el Parque del Sur de Maspalomas, lunes 28 de diciembre, de 17:00 a 21:00. Pintacaras, castillos hinchables, manualidades, Casa de la Navidad, patinaje, tren navideño, puestos del mercado, food trucks y exposición temática. El programa municipal no especifica precios de las actividades ni requisitos de acceso."),
 ("Photocall infantil de Navidades del Mundo (tarde)","2026-12-28T18:00:00","2026-12-28T20:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Sesión de fotografías con un personaje infantil en el Parque del Sur de Maspalomas el lunes 28 de diciembre, entre las 18:00 y las 20:00. El programa no identifica al personaje ni señala condiciones de reserva."),
 ("Dos locos por Navidad","2026-12-28T18:00:00",None,"San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Espectáculo navideño programado en el Teatrillo. Se celebra el lunes 28 de diciembre a las 18:00 en el Teatrillo de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial no indica hora de finalización ni detalla precio o condiciones de acceso."),
 ("Cine en Navidades del Mundo","2026-12-28T19:00:00",None,"San Bartolomé de Tirajana","Parque del Sur, Maspalomas","cultura",SBT_PARK_PROGRAMME+"#page=3",
  "Sesión de cine dentro de la programación navideña; el programa no indica la película. Se celebra el lunes 28 de diciembre a las 19:00 en el Gran Teatro de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial no indica hora de finalización ni detalla precio o condiciones de acceso."),
 ("Navidades del Mundo: actividades familiares de tarde","2026-12-29T17:00:00","2026-12-29T21:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=2",
  "Sesión de actividades familiares de Navidades del Mundo en el Parque del Sur de Maspalomas, martes 29 de diciembre, de 17:00 a 21:00. Pintacaras, castillos hinchables, manualidades, Casa de la Navidad, patinaje, tren navideño, puestos del mercado, food trucks y exposición temática. El programa municipal no especifica precios de las actividades ni requisitos de acceso."),
 ("Photocall infantil de Navidades del Mundo (tarde)","2026-12-29T18:00:00","2026-12-29T20:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Sesión de fotografías con un personaje infantil en el Parque del Sur de Maspalomas el martes 29 de diciembre, entre las 18:00 y las 20:00. El programa no identifica al personaje ni señala condiciones de reserva."),
 ("Payaso Zapitto","2026-12-29T18:00:00",None,"San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Actuación del payaso Zapitto. Se celebra el martes 29 de diciembre a las 18:00 en el Teatrillo de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial no indica hora de finalización ni detalla precio o condiciones de acceso."),
 ("Talent Show III","2026-12-29T19:00:00",None,"San Bartolomé de Tirajana","Parque del Sur, Maspalomas","cultura",SBT_PARK_PROGRAMME+"#page=3",
  "Tercera edición del Talent Show de la programación. Se celebra el martes 29 de diciembre a las 19:00 en el Gran Teatro de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial no indica hora de finalización ni detalla precio o condiciones de acceso."),
 ("Navidades del Mundo: actividades familiares de tarde","2026-12-30T17:00:00","2026-12-30T21:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=2",
  "Sesión de actividades familiares de Navidades del Mundo en el Parque del Sur de Maspalomas, miércoles 30 de diciembre, de 17:00 a 21:00. Pintacaras, castillos hinchables, manualidades, Casa de la Navidad, patinaje, tren navideño, puestos del mercado, food trucks y exposición temática. El programa municipal no especifica precios de las actividades ni requisitos de acceso."),
 ("Photocall infantil de Navidades del Mundo (tarde)","2026-12-30T18:00:00","2026-12-30T20:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Sesión de fotografías con un personaje infantil en el Parque del Sur de Maspalomas el miércoles 30 de diciembre, entre las 18:00 y las 20:00. El programa no identifica al personaje ni señala condiciones de reserva."),
 ("Salagadula Show","2026-12-30T18:00:00",None,"San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Musical infantil anunciado en la programación. Se celebra el miércoles 30 de diciembre a las 18:00 en el Teatrillo de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial no indica hora de finalización ni detalla precio o condiciones de acceso."),
 ("Cantilandia Musical","2026-12-30T19:00:00",None,"San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Espectáculo musical anunciado por la organización. Se celebra el miércoles 30 de diciembre a las 19:00 en el Gran Teatro de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial no indica hora de finalización ni detalla precio o condiciones de acceso."),
 ("Navidades del Mundo: actividades familiares de tarde","2027-01-02T17:00:00","2027-01-02T21:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=2",
  "Sesión de actividades familiares de Navidades del Mundo en el Parque del Sur de Maspalomas, sábado 2 de enero, de 17:00 a 21:00. Pintacaras, castillos hinchables, manualidades, Casa de la Navidad, patinaje, tren navideño, puestos del mercado, food trucks y exposición temática. El programa municipal no especifica precios de las actividades ni requisitos de acceso."),
 ("Photocall infantil de Navidades del Mundo (tarde)","2027-01-02T18:00:00","2027-01-02T20:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Sesión de fotografías con un personaje infantil en el Parque del Sur de Maspalomas el sábado 2 de enero, entre las 18:00 y las 20:00. El programa no identifica al personaje ni señala condiciones de reserva."),
 ("Pasacalles «Siguiendo la Estrella de Oriente»","2027-01-02T17:30:00","2027-01-02T18:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Desfile familiar «Siguiendo la Estrella de Oriente» integrado en las Navidades del Mundo de Maspalomas. Se celebra el sábado 2 de enero a partir de las 17:30, en el Parque del Sur; el programa indica que los pasacalles terminan a las 18:00."),
 ("Sésamo Street Boys: La Carta de Reyes de Elmo","2027-01-02T18:00:00",None,"San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Espectáculo infantil con temática de Reyes Magos. Se celebra el sábado 2 de enero a las 18:00 en el Teatrillo de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial no indica hora de finalización ni detalla precio o condiciones de acceso."),
 ("Tributo a Héroes del Silencio","2027-01-02T20:00:00",None,"San Bartolomé de Tirajana","Parque del Sur, Maspalomas","musica",SBT_PARK_PROGRAMME+"#page=3",
  "Concierto homenaje al grupo Héroes del Silencio. Se celebra el sábado 2 de enero a las 20:00 en el Gran Teatro de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial no indica hora de finalización ni detalla precio o condiciones de acceso."),
 ("Tributo a Hombres G","2027-01-02T21:30:00",None,"San Bartolomé de Tirajana","Parque del Sur, Maspalomas","musica",SBT_PARK_PROGRAMME+"#page=3",
  "Concierto homenaje a Hombres G. Se celebra el sábado 2 de enero a las 21:30 en el Gran Teatro de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial no indica hora de finalización ni detalla precio o condiciones de acceso."),
 ("Navidades del Mundo: actividades familiares de mañana","2027-01-03T10:00:00","2027-01-03T14:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=2",
  "Sesión de actividades familiares de Navidades del Mundo en el Parque del Sur de Maspalomas, domingo 3 de enero, de 10:00 a 14:00. Pintacaras, castillos hinchables, manualidades, Casa de la Navidad, patinaje, tren navideño, puestos del mercado, food trucks y exposición temática. El programa municipal no especifica precios de las actividades ni requisitos de acceso."),
 ("Photocall infantil de Navidades del Mundo (mañana)","2027-01-03T12:00:00","2027-01-03T14:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Sesión de fotografías con un personaje infantil en el Parque del Sur de Maspalomas el domingo 3 de enero. El horario oficial es de 12:00 a 14:00; el programa no identifica al personaje ni indica si se necesita reserva."),
 ("Navidades del Mundo: actividades familiares de tarde","2027-01-03T17:00:00","2027-01-03T21:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=2",
  "Sesión de actividades familiares de Navidades del Mundo en el Parque del Sur de Maspalomas, domingo 3 de enero, de 17:00 a 21:00. Pintacaras, castillos hinchables, manualidades, Casa de la Navidad, patinaje, tren navideño, puestos del mercado, food trucks y exposición temática. El programa municipal no especifica precios de las actividades ni requisitos de acceso."),
 ("Photocall infantil de Navidades del Mundo (tarde)","2027-01-03T18:00:00","2027-01-03T20:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Sesión de fotografías con un personaje infantil en el Parque del Sur de Maspalomas el domingo 3 de enero, entre las 18:00 y las 20:00. El programa no identifica al personaje ni señala condiciones de reserva."),
 ("Pasacalles «Ya llegan los Reyes»","2027-01-03T17:30:00","2027-01-03T18:00:00","San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Desfile familiar «Ya llegan los Reyes» integrado en las Navidades del Mundo de Maspalomas. Se celebra el domingo 3 de enero a partir de las 17:30, en el Parque del Sur; el programa indica que los pasacalles terminan a las 18:00."),
 ("El Mundo Mágico de Miriam Santana","2027-01-03T18:00:00",None,"San Bartolomé de Tirajana","Parque del Sur, Maspalomas","familia",SBT_PARK_PROGRAMME+"#page=3",
  "Espectáculo de Miriam Santana. Se celebra el domingo 3 de enero a las 18:00 en el Teatrillo de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial no indica hora de finalización ni detalla precio o condiciones de acceso."),
 ("Banda Infantil","2027-01-03T19:00:00",None,"San Bartolomé de Tirajana","Parque del Sur, Maspalomas","musica",SBT_PARK_PROGRAMME+"#page=3",
  "Actuación de banda infantil que consta en el programa del último día. Se celebra el domingo 3 de enero a las 19:00 en el Gran Teatro de Navidades del Mundo, dentro del Parque del Sur de Maspalomas. La programación oficial no indica hora de finalización ni detalla precio o condiciones de acceso."),
)

FREE_TITLES={"Guateque Familiar de Agüimes","Nochevieja anticipada en Valsequillo"}

def verified_rows(today):
    if not dt.date(2026,12,12)<=today<=dt.date(2027,1,6):
        return []
    entries=EVENTS+(EXPANSION_EVENTS if today>=dt.date(2026,12,21) else ())+(SECOND_EXPANSION+THIRD_EXPANSION if today>=dt.date(2026,12,22) else ())+(SBT_PARK_EVENTS if today>=dt.date(2026,12,26) else ())
    return [dict(title=title,start=start,end=end,municipality=muni,venue=venue,
                 category=cat,source_name=("Nublo TV · programación municipal reproducida" if url==SAN_MATEO_MEDIA else "Ayuntamiento de "+muni+" · programación de Navidad"),
                 source_url=url,organizer_url=("" if url==SAN_MATEO_MEDIA else url),details=details,
                 free=1 if title in FREE_TITLES else None,
                 price=("Gratis hasta completar aforo" if title=="Guateque Familiar de Agüimes" else "Gratis" if title in FREE_TITLES else ""),status="approved")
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
                method="reviewed_seasonal_snapshot")
