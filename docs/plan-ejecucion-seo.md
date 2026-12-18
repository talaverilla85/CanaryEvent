# D’Parranda — plan de ejecución SEO y cobertura
Inicio: 12 diciembre 2026. Fechas objetivo, no garantías. Responsable de ejecución: cada sesión de trabajo; seguimiento diario SEO existente.

## Línea base (Search Console, consultada 12/12/2026)
- 3–9 dic: ~1080 impresiones, 25 clics, posición 9,8, CTR 2,3%.
- 26 nov–2 dic: 205 impresiones, 5 clics, posición 12,7.
- Indexación (informe 7 dic): 45 indexadas, 18 excluidas (8 descubiertas, 7 noindex, 2 404, 1 redirección).
- Las Arenas, Alisios, Mesa y López y Mogán Mall: 455 impresiones y 10 clics en el periodo 21 nov–9 dic.
- 5/14 centros trabajados, no todos con extracción dinámica comprobada. 5 páginas territoriales existentes incluyendo la insular, 4 municipales.

## Regla de ejecución
Máximo un frente de implementación principal activo. No abrir otro hasta cerrar el actual o documentar bloqueo externo, responsable, próxima comprobación y alternativa. Una incidencia externa no se oculta ni obliga a paralizar todo. El seguimiento diario de indexación y salud de fuentes es transversal. No cambiar fechas de los hitos silenciosamente; registrar desviaciones y razones. No confundir código integrado, publicación, solicitud de indexación e indexación efectiva.

| ID | Prioridad | Fecha objetivo | Entregable | Estado inicial |
|---|---|---|---|---|
| P0-01 | P0 | 13 dic | Cerrar publicación de seis actos Reyes/Nochevieja; comprobar fichas únicas, sitemap, noindex correcto y solicitar indexación de URL aptas en GSC | Terminada técnicamente el 13 dic; 6 solicitudes aceptadas, duplicado redirigido; indexación efectiva en seguimiento |
| P0-02 | P0 | 14 dic | Revisar las 18 exclusiones por URL, corregir causas propias y solicitar indexación de prioridades, comprobar sitemap | Auditoría completa (18/18); 2 solicitudes aceptadas, 5 pendientes por error de Google |
| P1-01 | P1 | 15 dic | Atlántico Vecindario: fuente, extractor/monitor, pruebas, producción y página SEO si hay contenido | Pendiente |
| P1-02 | P1 | 16 dic | El Muelle: mismo criterio | Pendiente |
| P1-03 | P1 | 17 dic | La Ballena: mismo criterio | Pendiente |
| P0-03 | P0 | 18 dic | Ampliar Reyes/Nochevieja con fuentes municipales pendientes; comprobar que la agenda Nochevieja es indexable y solicitar indexación; fichas singulares | Pendiente |
| P1-04 | P1 | 20 dic | Las Ramblas, La Minilla, Las Terrazas, uno a uno | Pendiente |
| P1-05 | P1 | 23 dic | El Mirador, El Tablero y La Mareta, uno a uno | Pendiente |
| P1-06 | P1 | 27 dic | Agendas municipales: primeros 8 municipios pendientes según volumen y demanda; enlazado y sitemap con contenido suficiente | Pendiente |
| P1-07 | P1 | 30 dic | Agendas municipales restantes; los 21 municipios cubiertos por página útil o bloqueo documentado | Pendiente |
| P2-01 | P2 | 4 ene 2027 | Revisión de resultados SEO, fichas singulares, cobertura y errores; replanificar enero | Pendiente |

Los objetivos diarios son orden de trabajo, no promesa de disponibilidad de fuentes. Si el primer bloque se retrasa, replanificar explícitamente. Prioridad P0 prevalece ante incidente crítico o contenido estacional con caducidad próxima.

## Definición de terminado
- Extractor: fuente pública oficial y fecha verificadas; no promociones; pruebas relevantes y regresión superadas; integración en sync, sin duplicados, sin inventar datos; observar un ciclo real y comprobar producción. Si no hay actos, monitor comprobado y estado explícito; si fuente bloqueada, documentar alternativa y seguimiento, no marcar como automático operativo.
- Página: HTTP 200, canonical única, título/H1/descripcion útil, contenido confirmado, enlaces desde agenda; sitemap e index/follow si reúne calidad, sin forzar indexación de páginas pobres. Fichas repetitivas se agrupan.
- Indexación: registrar URL, diagnóstico, solicitud aceptada si posible y fecha; Google decide cuándo indexa. Un ticket técnico puede cerrar con solicitud aceptada, la confirmación de Google queda en seguimiento.
- Salud: no desactivar TLS/robots, no inventar fechas/horarios, conservar datos verificados, respetar límites de IA y presupuesto. Probar y confirmar producción; no editar datos de cuentas ajenas ni contratar servicios.
- Cada sesión actualiza esta hoja con fecha, ID de tarea, estado (pendiente/en curso/bloqueada/terminada), evidencia (PR/commit, ejecución, URL), siguiente acción. No declarar terminado solo por commit.

## Rutina transversal
Cada día: GSC propiedad sc-domain:dparranda.es, datos últimos 7 días vs anteriores (si no hay acceso, informar), URLs prioritarias pendientes, salud del sync, una acción técnica principal, contenido editorial: hasta 3 piezas contrastadas, mínimo una de valor si existen evidencias suficientes. No inventar publicaciones ni usar artículos duplicados. Registrar qué se publicó y dónde.
Cada domingo: comparar impresiones, clics, CTR, posición, páginas indexadas, cobertura 14 centros/21 municipios; revisar prioridades y asignar siguiente tarea. Objetivos orientativos (no previsiones): 150 páginas indexadas, 10000 impresiones/semana, 300 clics/semana, CTR 3%, posición media 5. Priorizar búsquedas no de marca y páginas de posición 4–15.

## Registro
- 12 dic: primera fase SEO PR 83 desplegada, agenda Reyes verificada con 17 actividades y sitemap; Nochevieja 7 fichas pero pendiente de calidad. PR 84 añade seis actos oficiales; PR 85 permite indexación ordinaria de sus fichas verificadas. No se ha confirmado aún publicación de los seis ni solicitudes individuales. Sync 49040588264 en curso.

- Actualización P0-01: ejecución 49040588264 finalizada correctamente. Catálogo exportado: 516 registros (antes 505). Verificadas en Opera las fichas públicas /evento/1798, /evento/1799, /evento/1800, /evento/1801, /evento/1802 y /evento/1803, todas presentes en sitemap-eventos.xml con sus títulos SEO específicos. Reyes y Nochevieja presentes en sitemap-planes.xml. Detectada copia 1833 de Gran Cabalgata (Cabildo, sin hora ni recinto concreto), ausente del sitemap; conservar ficha municipal 1802 y resolver duplicación del catálogo tras verificar identidad. Solicitudes GSC individuales no confirmadas: conector Opera permite lectura y navegación, no pulsación de controles. Próxima acción P0-01: resolver duplicado y solicitar indexación por acceso autorizado con controles interactivos, sin repetir solicitudes ni confundir sitemap con indexación efectiva.

- 13 dic — P0-01: cierre técnico. Solicitada indexación de las seis URLs https://dparranda.es/evento/1798, /evento/1799, /evento/1800, /evento/1801, /evento/1802 y /evento/1803 en Search Console de dparranda.es; seis confirmaciones de solicitud aceptada/cola prioritaria. Duplicado /evento/1833 redirige a la ficha canónica /evento/1802; se conserva el registro original. No confundir solicitud aceptada con indexación efectiva. Seguimiento: comprobar las seis URLs sin repetir solicitudes. Siguiente frente P0-02: revisar exclusiones y corregir causas propias.

- 13 dic — P0-02: auditoría de las 18 exclusiones del informe GSC del 7 dic. Noindex: 1037, 939, 995, 341, 915 y 784 son eventos caducados (410), mientras que /que-hacer-hoy-gran-canaria responde 200, canonical propia, index/follow y 24 fichas. 404: 654 y 482, ambos caducados y ahora 410. Descubiertas sin indexar: 336 y 656 caducadas (410); 664, 670, 674 y 708 vigentes, 200/index/follow/canonical propia; /que-hacer-en-aguimes (8 fichas) y /que-hacer-en-ingenio (24 fichas visibles) vigentes, 200/index/follow/canonical propia. Redirección http://dparranda.es/ -> HTTPS 308 correcta. Los cuatro sitemaps aceptados por GSC; XML público comprobado: 6 URLs territoriales, 8 agendas temáticas, 33 eventos, 4 centros comerciales; las siete candidatas están incluidas. No se precisa cambio de código ni recuperar eventos pasados por este informe.
- 13 dic — solicitudes P0-02 aceptadas en GSC: https://dparranda.es/que-hacer-hoy-gran-canaria y https://dparranda.es/que-hacer-en-aguimes. Ingenio: solicitud sin confirmar, error de Google «Se ha producido un problema al enviar la solicitud de indexación. Vuelve a intentarlo más tarde». Sin constancia de cuota agotada. Se detuvo el proceso. Pendientes: /que-hacer-en-ingenio, /evento/664, /evento/708, /evento/670, /evento/674 (los cuatro últimos sin solicitud en este lote). En seguimiento diario, consultar primero estado GSC y reintentar solo URL no indexada, sin solicitud previa confirmada, y todavía vigente. No forzar ni repetir las dos aceptadas. No declarar cierre de solicitudes hasta confirmación o bloqueo documentado. P0-02 auditoría técnica terminada, solicitud parcial por bloqueo externo; próximo intento en revisión diaria autorizada.
- 18 dic — P0-02: GSC confirmado en Opera, informe del 14 dic: 58 indexadas, 12 excluidas (3 descubiertas, 6 noindex, 2 404 y 1 redirección). No se ha comprobado el estado de cada ficha pendiente: el conector Opera permite lectura y navegación pero no pulsar controles. No repetir solicitudes aceptadas. Bloqueo externo documentado, responsable: revisión SEO diaria; próxima comprobación 19 dic, alternativa: inspección individual desde sesión autorizada interactiva. Auditoría previa cerrada, confirmaciones en seguimiento. No se declaran resueltos los cuatro eventos sin evidencia.
- 18 dic — frente SEO estacional (CTR mercadillos), abierto por autorización del usuario, separado de cobertura pendiente. GSC 21 nov–16 dic: 2,54 mil impresiones, 55 clics, CTR 2,2%, posición 10,7; consultas de mercadillo 53 impresiones y cero clics (sin cruce consulta-página ni posición individual). Mejora focalizada de calendario, título/descripción y acceso confirmado en rama seo/mercadillos-ctr-20261218; conserva canonical y política de indexación. Pruebas locales 6/6. Pendiente revisión CI, integración, comprobación HTTP/HTML de producción y comparar consulta/URL/CTR tras un periodo comparable. No se cambian fechas objetivo previas ni se afirman mejoras de ranking antes de medir.
