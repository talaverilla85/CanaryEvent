# Cobertura de eventos en centros comerciales de Gran Canaria
Revisión: 23 noviembre 2026

Este inventario es **una lista de trabajo, NO una afirmación de que todos los
centros de Gran Canaria están integrados**. Los dos primeros publican fichas de eventos verificadas y Siete Palmas se vigila
sin publicar nada hasta encontrar actividades futuras con fecha y hora. No confundir
«fuente localizada» con «eventos capturados».

| Centro | Fuente localizada | Situación real |
|---|---|---|
| Las Arenas (Las Palmas GC) | https://cclasarenas.com/club-arenillo-programacion-navidad-2026/ | **Automático**: sesiones verificadas y cartel oficial general |
| El Corte Inglés Mesa y López (Las Palmas GC) | https://www.centroscomerciales.elcorteingles.es/centroscomerciales/es/eci/centros/centro-comercial-jose-mesa-y-lopez/eventos/mercado-navideno-las-palmas | **Automático**: mercado navideño y cartel propio |
| Atlántico Vecindario | https://ccatlantico.com/novedades/?sector=eventos | Pendiente de extractor. Existen anuncios, pero hay que separar promociones comerciales de talleres con fechas |
| Siete Palmas (Las Palmas GC) | https://sietepalmascc.com/ahora-mas/eventos | **Monitor automático en pruebas**: noticias oficiales; sin eventos futuros fechados a 24/11. Reutiliza la URL oficial de la imagen cuando está disponible; no archiva fotos en Drive |
| El Muelle (Las Palmas GC) | https://ccelmuelle.es/eventos-noticias/ | Pendiente. Mezcla anuncios antiguos y recientes; se debe comprobar el año original |
| La Ballena (Las Palmas GC) | https://centrocomerciallaballena.com/cat/eventos/ | Pendiente. Publica campaña Navidad 2026 sin fechas individuales |
| Las Ramblas (Las Palmas GC) | https://lasramblascentro.com/noticias/ | Pendiente. La página «Eventos de diciembre» corresponde a una Navidad que cita 2025; nunca atribuir a 2026 |
| La Minilla (Las Palmas GC) | https://laminillacc.com/ | Pendiente. Programa web visible sin calendario navideño completo |
| Las Terrazas Outlet (Telde) | https://lasterrazasoutlet.com/ | Pendiente. La web muestra novedades comerciales, no una agenda concreta validada |
| Mogán Mall (Puerto Rico, Mogán) | https://moganmall.com/navidad/ · [PDF oficial 2026](https://drive.google.com/file/d/1VxOoS5Y20SZCoFPqLlxEgPCHIkk9YT3v/view) | **Programa 2026–27 transcrito y sincronizado automáticamente desde un listado verificado**: fecha, hora, imagen remota oficial y enlace al PDF. El sitio HTML mantiene HTTP 403 para el bot: NO se elude. Las siguientes temporadas exigirán revisión de un nuevo PDF oficial |
| Alisios (Tamaraceite, Las Palmas GC) | https://www.vivealisios.com/wp-json/wp/v2/posts?categories=105 | **Automático**: API oficial WordPress, artículos completos, coros de diciembre, Tuba Christmas, Reyes Magos 2–5 de enero y JPEG oficial remoto. Horarios semanales sin inicio/fin confirmado no se convierten en eventos inventados |
| El Mirador (Jinámar, Telde) | Pendiente de localizar feed público oficial estable | No integrado |
| El Tablero (San Bartolomé de Tirajana) | Pendiente de localizar agenda pública oficial | No integrado |
| La Mareta (Telde) | Pendiente de localizar agenda pública oficial | No integrado |

Otros centros o complejos comerciales podrían añadir más fuentes: el inventario
no pretende ser exhaustivo de cada pequeño centro o zona comercial de la isla.

## Política
- Para publicar, exigir día, hora, actividad y recinto verificables. No
  rellenar años o sesiones a partir de campañas genéricas.
- Si la fuente es un programa completo, no transformar sus días de apertura
  en eventos diarios ficticios.
- La fuente oficial incluye carteles de campaña: identificarlos como
  «Imagen del programa», no como fotografías de la actividad individual.
- Fuentes de eventos orgánicos y campañas publicitarias de D'Parranda siguen
  siendo independientes; ninguna inclusión genera derecho a un banner.
- Prioridad de próximos conectores: La Ballena, El Muelle y Atlántico Vecindario;
  Mogán Mall solo si se dispone de acceso permitido y fechas verificadas.

## Mogán Mall · control de procedencia (24 noviembre 2026)

- El propio centro enlaza públicamente `MOGANMALL_AgendaDeNavidad_2026.pdf`, creado el 10/11/2026, desde `https://moganmall.com/navidad/`.
- PDF público: `https://drive.google.com/file/d/1VxOoS5Y20SZCoFPqLlxEgPCHIkk9YT3v/view` (3.415.654 bytes; SHA-256 `8da43f340ba9affb91dbee347a9dc432bf4c17dc136cefed8bb74c5257eabe38`). Es una sola página rasterizada, sin texto legible automáticamente.
- Las actividades se transcribieron y comprobaron visualmente contra el cartel oficial. `scripts/mogan_mall_official.py` almacena exclusivamente este calendario 2026–27; el sincronizador filtra fechas ya pasadas y deduplica. No afirma extraer cada día el HTML bloqueado ni reutiliza fechas en futuras Navidades.
- Imagen de las fichas: miniatura **externa** del PDF oficial, `https://drive.google.com/thumbnail?id=1VxOoS5Y20SZCoFPqLlxEgPCHIkk9YT3v&sz=w640`. D'Parranda no sube imágenes a Drive, ni guarda una copia del PDF, y enlaza su fuente original.
- La página SEO `/centros-comerciales/mogan-mall` aparece automáticamente cuando existan suficientes actividades futuras verificadas; desaparece del índice tras su finalización.
- Para la Navidad 2027/28 habrá que identificar otro programa oficial; este conector no debe inventar una edición anual.


## Centro Comercial Alisios — extracción oficial
- **Fuente principal:** WordPress REST del propio centro (vivealisios.com), /wp-json/wp/v2/posts?categories=105&per_page=35, por HTTPS y con robots.txt favorable. No usar como única fuente el HTML de /cat/novedades/novedades-sin-categoria/: el listado visible puede ir atrasado mientras REST ya contiene los artículos de noviembre.
- **Datos capturados:** ID de la publicación, URL oficial canónica, fecha original del artículo (para anclar diciembre/enero al año correcto), cuerpo HTML publicado con bloques de párrafo y lista, horario por actividad y primera imagen del propio artículo en /wp-content/uploads/.
- **Ejemplo verificado 2026–27:** «La magia está en el aire» (25/11/2026) confirma dos conciertos de coros (15 y 16/12), Tuba Christmas (29/12) y visitas a los Reyes Magos (2–5/01, dos sesiones 2–4/01), de donde salen siete fichas con fecha. El cartel oficial campananavidad900x600.jpg se enlaza desde la fuente, sin archivar fotografías en Drive.
- **No inventar:** una casa de Papá Noel, tren o talleres con horas semanales pero sin fechas de inicio/fin explícitas no deben transformarse automáticamente en multitud de sesiones; el mercadillo del 1/12 al 5/01 no ofrece hora de inicio en la noticia y no se convierte en una ficha con 00:00 inventado. La promoción de lotería y aperturas de tiendas se excluyen.
- **Control de calidad:** se verifican el año de publicación, los días de la semana mencionados, fecha/hora por sesión, dominio HTTPS oficial, origen exacto de la imagen, etiqueta editorial y ausencia de noticias fraudulentas. El resultado pasa por la deduplicación, APP fuente y validación de calidad existentes.
- **SEO y mapas:** punto de referencia Centro Comercial Alisios validado contra OpenStreetMap way 542515970 y dirección pública de vivealisios.com. La página automática /centros-comerciales/alisios se indexará solo cuando tenga suficiente programación futura distinta. Las visitas repetidas de Reyes Magos aparecen en la agenda colectiva; sus fichas individuales llevan noindex para no crear contenido casi duplicado. Los conciertos singulares sí pueden tener ficha SEO.
- **Operación:** la API pública oficial funciona desde el equipo autorizado, pero en GitHub Actions respondió HTTP 403 el 30/11/2026. **No se evade el bloqueo.** Si y solo si el REST devuelve HTTP 403, el conector usa el programa navideño 2026–27 ya verificado directamente del artículo oficial, con exactamente siete sesiones fechadas y su imagen original. Se guarda en el registro la advertencia y el modo de respaldo. El calendario de respaldo caduca el 5/01/2027; jamás se extiende automáticamente a Navidad 2027/28. Cuando el REST funcione directamente desde el servidor de sincronización, se recupera la extracción dinámica normal. Otros errores de acceso conservan la protección previa y no inventan actividades.
