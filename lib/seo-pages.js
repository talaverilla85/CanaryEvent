import { browserPosterUrl } from './official-poster.js';
import teldelandia from '../data/teldelandia_2026.json' with { type: 'json' };
// D'Parranda: SEO landing pages for Gran Canaria (first, deliberately limited rollout).
// Pure rendering helpers; no database writes or dependency on the main SPA.
export const SITE = 'https://dparranda.es';

export const SEO_PAGES = Object.freeze([
  {
    key: 'gran-canaria',
    path: '/que-hacer-en-gran-canaria',
    municipality: null,
    place: 'Gran Canaria',
    title: 'Eventos en Gran Canaria | Agenda de ocio y planes | D’Parranda',
    heading: 'Eventos en Gran Canaria: qué hacer y cuándo',
    description: 'Agenda de eventos en Gran Canaria: conciertos, teatro, fiestas, actividades con niños y planes gratis. Consulta fechas, municipios, horarios y fuentes de los organizadores.',
    agendaHeading: 'Próximos eventos en Gran Canaria',
    editorial: 'Elige una fecha, un municipio o un tipo de actividad en la agenda. En cada ficha puedes consultar el recinto, las fechas y los horarios disponibles, y acceder a la fuente publicada. Los eventos que duran varios días pueden tener cierres o sesiones concretas: revisa sus condiciones. Los planes gratuitos se identifican solo cuando consta la entrada libre.'
  },
  {
    key: 'las-palmas-de-gran-canaria',
    path: '/eventos-en-las-palmas-de-gran-canaria',
    municipality: 'Las Palmas de Gran Canaria',
    place: 'Las Palmas de Gran Canaria',
    title: 'Eventos en Las Palmas de Gran Canaria | D’Parranda',
    heading: 'Eventos en Las Palmas de Gran Canaria',
    description: 'Consulta la agenda de eventos en Las Palmas de Gran Canaria: conciertos, teatro, exposiciones y planes próximos con enlaces a sus fuentes.',
    editorial: 'La capital reúne propuestas culturales, música, teatro y actividades durante todo el año. Aquí puedes descubrir próximas citas en Las Palmas de Gran Canaria, consultar sus datos y decidir qué plan encaja contigo. Comprueba siempre la información del organizador antes de desplazarte.'
  },
  {
    key: 'ingenio',
    path: '/que-hacer-en-ingenio',
    municipality: 'Ingenio',
    place: 'Ingenio',
    title: 'Qué hacer en Ingenio | Agenda de eventos | D’Parranda',
    heading: 'Qué hacer en Ingenio',
    description: 'Encuentra eventos en Ingenio y Carrizal: actividades culturales, música, fiestas y planes para disfrutar del municipio de Gran Canaria.',
    editorial: 'En Ingenio, Carrizal y su entorno hay planes para diferentes momentos de la semana. Reunimos las próximas actividades publicadas del municipio para que descubras propuestas de cultura, ocio y vida local sin tener que consultar muchas agendas por separado.'
  },
  {
    key: 'telde',
    path: '/eventos-en-telde',
    municipality: 'Telde',
    place: 'Telde',
    title: 'Eventos en Telde | Agenda y qué hacer en Telde | D’Parranda',
    heading: 'Eventos en Telde',
    description: 'Agenda de eventos en Telde: conciertos, teatro, mercadillos, fiestas, actividades infantiles y planes en San Juan, San Gregorio, Jinámar y los barrios.',
    intro: 'Consulta todos los próximos eventos del municipio de Telde: conciertos, teatro, exposiciones, fiestas de barrio y planes en familia.',
    agendaHeading: 'Agenda de próximos eventos en Telde',
    editorial: 'Descubre qué hacer en Telde y sus barrios, desde San Juan y San Gregorio hasta Jinámar y Lomo Magullo. Aquí se reúnen los planes del Teatro Municipal Juan Ramón Jiménez, las bibliotecas, plazas y otros recintos del municipio. Consulta la fecha, el lugar y la fuente de cada actividad antes de asistir.'
  },
  {
    key: 'aguimes',
    path: '/que-hacer-en-aguimes',
    municipality: 'Agüimes',
    place: 'Agüimes',
    title: 'Qué hacer en Agüimes y Arinaga | Eventos y agenda | D’Parranda',
    heading: 'Eventos en Agüimes y Arinaga: qué hacer',
    agendaHeading: 'Próximos eventos en Agüimes, Cruce de Arinaga y Playa de Arinaga',
    description: 'Consulta eventos y planes en Agüimes, Cruce de Arinaga y Playa de Arinaga: cultura, fiestas, música y actividades del sureste de Gran Canaria.',
    editorial: '¿Buscas algo que hacer por Agüimes, Cruce de Arinaga o Playa de Arinaga? Esta agenda reúne actividades publicadas en el municipio para descubrir planes cerca de casa, organizar una salida o compartir una propuesta con amigos y familia.'
  },
  {"key":"santa-lucia-de-tirajana","path":"/eventos-en-santa-lucia-de-tirajana","municipality":"Santa Lucía de Tirajana","place":"Santa Lucía de Tirajana y Vecindario","title":"Eventos en Santa Lucía de Tirajana y Vecindario | Agenda y planes | D’Parranda","heading":"Eventos en Santa Lucía de Tirajana y Vecindario","description":"Qué hacer en Santa Lucía de Tirajana: consulta eventos, fiestas, cultura, música y planes en Vecindario, El Doctoral, Sardina y el casco de Santa Lucía. Fechas, recintos y fuentes.","agendaHeading":"Próximos eventos en Santa Lucía de Tirajana","editorial":"El municipio reúne actividades en Vecindario y sus barrios, además del casco histórico de Santa Lucía. Consulta el lugar exacto de cada cita: los distintos núcleos no comparten un único recinto.","localExpansion":true},
  {"key":"mogan","path":"/eventos-en-mogan","municipality":"Mogán","place":"Mogán, Arguineguín y Puerto Rico","title":"Eventos en Mogán, Arguineguín y Puerto Rico | Agenda y planes | D’Parranda","heading":"Eventos en Mogán, Arguineguín y Puerto Rico","description":"Qué hacer en Mogán: consulta eventos, fiestas, cultura, música y planes en Arguineguín, Puerto Rico, Playa de Mogán y Mogán pueblo. Fechas, recintos y fuentes.","agendaHeading":"Próximos eventos en Mogán","editorial":"Distingue los planes de la costa de los que se celebran en el casco de Mogán. La agenda indica el recinto de cada celebración para que puedas organizar tu desplazamiento.","localExpansion":true},
  {"key":"san-bartolome-de-tirajana","path":"/eventos-en-san-bartolome-de-tirajana","municipality":"San Bartolomé de Tirajana","place":"Maspalomas y San Bartolomé de Tirajana","title":"Eventos en Maspalomas y San Bartolomé de Tirajana | Agenda y planes | D’Parranda","heading":"Eventos en Maspalomas y San Bartolomé de Tirajana","description":"Qué hacer en San Bartolomé de Tirajana: consulta eventos, fiestas, cultura, música y planes en Maspalomas, Playa del Inglés, San Fernando, El Tablero y Tunte. Fechas, recintos y fuentes.","agendaHeading":"Próximos eventos en San Bartolomé de Tirajana","editorial":"Desde la costa turística hasta Tunte, el municipio abarca núcleos muy distintos. Consulta la ubicación y el horario de cada espectáculo, fiesta o actividad antes de salir.","localExpansion":true},
  {"key":"galdar","path":"/eventos-en-galdar","municipality":"Gáldar","place":"Gáldar","title":"Eventos en Gáldar | Agenda y planes | D’Parranda","heading":"Eventos en Gáldar","description":"Qué hacer en Gáldar: consulta eventos, fiestas, cultura, música y planes en el casco de Gáldar, sus plazas y barrios. Fechas, recintos y fuentes.","agendaHeading":"Próximos eventos en Gáldar","editorial":"La agenda de Gáldar reúne citas de su casco histórico y de otros barrios del municipio. Comprueba en cada ficha el recinto, especialmente cuando una fiesta tiene varios actos en plazas diferentes.","localExpansion":true},
  {"key":"santa-brigida","path":"/eventos-en-santa-brigida","municipality":"Santa Brígida","place":"Santa Brígida","title":"Eventos en Santa Brígida | Agenda y planes | D’Parranda","heading":"Eventos en Santa Brígida","description":"Qué hacer en Santa Brígida: consulta eventos, fiestas, cultura, música y planes en Santa Brígida y sus barrios. Fechas, recintos y fuentes.","agendaHeading":"Próximos eventos en Santa Brígida","editorial":"Encuentra actividades del municipio, desde propuestas culturales a fiestas y encuentros vecinales. Si una actividad requiere inscripción o tiene acceso limitado, consulta las condiciones del organizador.","localExpansion":true},
  {"key":"teror","path":"/eventos-en-teror","municipality":"Teror","place":"Teror","title":"Eventos en Teror | Agenda y planes | D’Parranda","heading":"Eventos en Teror","description":"Qué hacer en Teror: consulta eventos, fiestas, cultura, música y planes en el casco de Teror y sus barrios. Fechas, recintos y fuentes.","agendaHeading":"Próximos eventos en Teror","editorial":"Consulta la programación de Teror por fecha y recinto, incluidas las citas de la plaza de Sintes y otros espacios municipales cuando figuren en el programa publicado.","localExpansion":true},
  {"key":"santa-maria-de-guia","path":"/eventos-en-santa-maria-de-guia","municipality":"Santa María de Guía","place":"Santa María de Guía","title":"Eventos en Santa María de Guía | Agenda y planes | D’Parranda","heading":"Eventos en Santa María de Guía","description":"Qué hacer en Santa María de Guía: consulta eventos, fiestas, cultura, música y planes en Guía, su casco histórico y sus barrios. Fechas, recintos y fuentes.","agendaHeading":"Próximos eventos en Santa María de Guía","editorial":"La agenda identifica actividades de Guía por fecha y lugar, tanto en el casco como en otros barrios. En los actos que recorren varias calles, comprueba los avisos actualizados de la organización.","localExpansion":true},
  {"key":"arucas","path":"/eventos-en-arucas","municipality":"Arucas","place":"Arucas","title":"Eventos en Arucas | Agenda y planes | D’Parranda","heading":"Eventos en Arucas","description":"Qué hacer en Arucas: consulta eventos, fiestas, cultura, música y planes en Arucas y sus barrios. Fechas, recintos y fuentes.","agendaHeading":"Próximos eventos en Arucas","editorial":"Reúne planes culturales, mercados y celebraciones en el municipio. Consulta si cada cita corresponde al casco histórico o a otro barrio y revisa posibles cambios de horario.","localExpansion":true},
  {"key":"vega-de-san-mateo","path":"/eventos-en-vega-de-san-mateo","municipality":"Vega de San Mateo","place":"Vega de San Mateo","title":"Eventos en Vega de San Mateo | Agenda y planes | D’Parranda","heading":"Eventos en Vega de San Mateo","description":"Qué hacer en Vega de San Mateo: consulta eventos, fiestas, cultura, música y planes en San Mateo y sus barrios. Fechas, recintos y fuentes.","agendaHeading":"Próximos eventos en Vega de San Mateo","editorial":"Descubre los próximos planes de San Mateo, con especial atención a los recintos y horarios publicados. Las fichas enlazan con la fuente consultada; los precios o condiciones que no consten no se dan por supuestos.","localExpansion":true},
  {
    key: 'fin-de-semana',
    kind: 'weekend',
    path: '/que-hacer-este-fin-de-semana-gran-canaria',
    municipality: null,
    place: 'Este fin de semana',
    title: 'Eventos este fin de semana en Gran Canaria | D’Parranda',
    heading: 'Qué hacer este fin de semana en Gran Canaria',
    description: 'Qué hacer este fin de semana en Gran Canaria: agenda de viernes, sábado y domingo, con conciertos, teatro, fiestas y actividades familiares por fecha y municipio.',
    editorial: '¿Tienes libre el viernes, sábado o domingo? Reunimos los planes con sesión fechada para el fin de semana correspondiente en Gran Canaria. Los programas de varias semanas sin sesiones confirmadas quedan fuera de esta selección para no inducir a error.'
  },
  {
    key: 'hoy',
    kind: 'today',
    path: '/que-hacer-hoy-gran-canaria',
    municipality: null,
    place: 'Hoy',
    title: 'Qué hacer hoy en Gran Canaria | Eventos de hoy | D’Parranda',
    heading: 'Qué hacer hoy en Gran Canaria',
    description: 'Consulta los eventos de hoy en Gran Canaria: conciertos, fiestas, teatro, mercadillos y planes con niños. Horarios y lugares publicados, por municipio y categoría.',
    editorial: '¿Qué puedes hacer hoy en Gran Canaria? Esta página muestra las actividades cuya sesión comienza hoy, según la fecha de Canarias. No presupone que un curso o exposición de varias semanas se celebra diariamente: consulta siempre el horario oficial.'
  },
  {
    key: 'con-ninos',
    kind: 'kids',
    path: '/que-hacer-con-ninos-gran-canaria',
    municipality: null,
    place: 'Con niños',
    title: 'Planes con niños en Gran Canaria | Agenda familiar | D’Parranda',
    heading: 'Planes con niños en Gran Canaria: qué hacer en familia',
    description: 'Qué hacer con niños en Gran Canaria: teatro familiar, talleres, cuentacuentos y espectáculos. Fechas, municipios, precios y edades cuando están publicados.',
    editorial: 'Descubre propuestas anunciadas expresamente como infantiles o familiares: teatro, musicales, actividades y experiencias en Gran Canaria. No basta con que una actividad mencione la palabra familia: revisa la edad recomendada y las condiciones con cada organizador antes de acudir.'
  },
  {
    key: 'navidad',
    kind: 'christmas',
    path: '/navidad-gran-canaria',
    municipality: null,
    place: 'Navidad',
    title: 'Navidad en Gran Canaria | Papá Noel, Reyes Magos y planes | D’Parranda',
    heading: 'Navidad en Gran Canaria: actividades y eventos',
    description: 'Descubre la agenda de Navidad en Gran Canaria: encendidos, talleres, mercadillos, conciertos, Papá Noel, Reyes Magos y planes familiares por municipios.',
    editorial: 'La Navidad se vive en toda Gran Canaria. Encuentra talleres infantiles, encendidos, mercados, espectáculos, visitas de Papá Noel y los Reyes Magos anunciados por ayuntamientos, recintos y centros comerciales. Incluimos únicamente actividades con fecha publicada y enlazamos las fuentes. Comprueba horarios, reserva y posibles cambios antes de salir.'
  },
  {
    key: 'mercadillos-navidenos',
    kind: 'christmas-markets',
    path: '/mercadillos-navidenos-gran-canaria',
    municipality: null,
    place: 'Mercadillos navideños',
    title: 'Mercadillos navideños en Gran Canaria | Fechas y horarios | D’Parranda',
    heading: 'Mercadillos navideños en Gran Canaria',
    intro: 'Descubre dónde y cuándo visitar mercados de Navidad, ferias artesanales y mercados de Reyes por toda la isla.',
    agendaHeading: 'Calendario de mercadillos de Navidad',
    description: '¿Dónde hay mercadillos de Navidad en Gran Canaria? Consulta fechas, horarios publicados y municipios de los mercados navideños y ferias de Reyes. Fuentes oficiales en cada ficha.',
    editorial: 'Encuentra mercados navideños en Las Palmas de Gran Canaria, el norte y el sur de la isla. Elige por fecha y municipio: los mercados de varias semanas pueden tener cierres festivos, mientras que las ferias artesanales suelen concentrarse en jornadas concretas. Cada mercado reúne las fechas y horarios publicados; consulta su ficha para ver el recinto, posibles cierres, condiciones de entrada y fuente oficial. No damos por hecho que todos los mercados abran a diario.'
  },
  {
    key: 'reyes',
    kind: 'kings',
    path: '/reyes-magos-gran-canaria',
    municipality: null,
    place: 'Reyes Magos',
    title: 'Reyes Magos en Gran Canaria | Cabalgatas y visitas | D’Parranda',
    heading: 'Reyes Magos en Gran Canaria: cabalgatas, visitas y horarios',
    intro: 'Organiza la visita a los Reyes Magos: consulta las cabalgatas, recepciones y pasacalles anunciados en la isla.',
    agendaHeading: 'Agenda de Reyes Magos por fecha y municipio',
    description: 'Consulta las cabalgatas de Reyes Magos, recepciones, pasacalles de pajes y visitas en Gran Canaria, con fechas, horas y fuentes oficiales.',
    editorial: 'Distingue las cabalgatas con recorrido anunciado de las recepciones en plazas, teatros y centros comerciales. Si viajas con niños, consulta en la fuente las condiciones de acceso, los recorridos y las sesiones adaptadas antes de salir.'
  },
  {
    key: 'nochevieja',
    kind: 'new-year',
    path: '/nochevieja-gran-canaria',
    municipality: null,
    place: 'Nochevieja',
    title: 'Nochevieja en Gran Canaria | Fiestas y fin de año | D’Parranda',
    heading: 'Nochevieja y fin de año en Gran Canaria',
    intro: 'Consulta las celebraciones de despedida del año y las fiestas de Año Nuevo que ya tienen fecha y lugar publicados.',
    agendaHeading: 'Celebraciones de fin de año y Año Nuevo',
    description: 'Agenda de Nochevieja en Gran Canaria: fiestas de fin de año, campanadas y celebraciones de Año Nuevo con información de sus organizadores.',
    editorial: 'No todas las fiestas de despedida se celebran a medianoche. Comprueba la hora de inicio, si necesitas entrada o reserva y el programa oficial antes de acudir. Solo incluimos las celebraciones anunciadas.'
  },
  {
    key: 'gratis',
    kind: 'free',
    path: '/planes-gratis-gran-canaria',
    municipality: null,
    place: 'Gratis',
    title: 'Planes gratis en Gran Canaria | Eventos gratuitos | D’Parranda',
    heading: 'Planes gratis en Gran Canaria',
    description: 'Agenda de eventos y planes gratis en Gran Canaria: actividades, conciertos y ocio con gratuidad publicada. Consulta municipios, fechas, edad y condiciones de acceso.',
    editorial: 'Salir y disfrutar no siempre requiere gastar dinero. Esta selección incluye únicamente eventos señalados expresamente como gratuitos, no aquellos sin precio publicado. Algunas actividades pueden necesitar reserva previa o tener plazas limitadas: comprueba los requisitos en la fuente oficial.'
  }
]);

export const pageForKey = key => SEO_PAGES.find(page => page.key === key) || null;
export const escapeHtml = value => String(value ?? '')
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
  .replace(/"/g, '&quot;').replace(/'/g, '&#39;');

export function normalizePlace(value) {
  return String(value || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .toLocaleLowerCase('es').replace(/\s+/g, ' ').trim();
}

export function canaryToday(date = new Date()) {
  const parts = new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Atlantic/Canary', year: 'numeric', month: '2-digit', day: '2-digit'
  }).formatToParts(date);
  const part = key => parts.find(p => p.type === key)?.value || '';
  return part('year') + '-' + part('month') + '-' + part('day');
}

function isoDay(value) {
  const match = /^(\d{4}-\d{2}-\d{2})/.exec(String(value || ''));
  return match ? match[1] : '';
}
function safeUrl(value) {
  try {
    const url = new URL(String(value || ''));
    return url.protocol === 'https:' || url.protocol === 'http:' ? url.href : '';
  } catch { return ''; }
}
function dateText(value) {
  const day = isoDay(value);
  if (!day) return 'Fecha por confirmar';
  const date = new Date(day + 'T12:00:00Z');
  const label = new Intl.DateTimeFormat('es-ES', {
    timeZone: 'UTC', day: 'numeric', month: 'short', year: 'numeric'
  }).format(date);
  const time = /T(\d{2}):(\d{2})/.exec(String(value || ''));
  return label + (time ? ' · ' + time[1] + ':' + time[2] : '');
}
const categoryNames = {
  musica:'Música', cultura:'Cultura', familia:'En familia',
  gastronomia:'Gastronomía', deporte:'Deporte', naturaleza:'Naturaleza',
  ocio:'Ocio', otros:'Otros'
};

const FAMILY_FRIENDLY = /\b(?:teatro familiar|musical familiar|espect[aá]culo familiar|actividades? familiares?|programa(?:ci[oó]n)? (?:navideña )?familiar|senderos? en familia|rutas? en familia|celebrar (?:la navidad )?en familia|fin de a[nñ]o en familia|disfrutar en familia|para toda la familia|para niñ[oa]s|para peques|para (?:que )?(?:los )?m[aá]s pequeñ[oa]s|p[uú]blico familiar|p[uú]blico infantil|(?:actividades?|taller(?:es)?|teatro|espect[aá]culos?|festival(?:es)?|p[uú]blico|programa(?:ci[oó]n)?) infantil(?:es)?|cuentacuentos|para todas las edades)\b/i;
const ONLY_ADULTS = /\b(?:solo|s[oó]lo|exclusiv[oa]s?|exclusivamente|dirigido)\s+(?:a |para )?(?:personas )?(?:adult[oa]s|mayores de\s*(?:1[89]|[2-9]\d)\s*años)\b|\b(?:para|dirigido a|exclusivo para)\s+(?:personas |j[oó]venes )?(?:entre|de)\s*(?:1[89]|[2-9]\d)\s*(?:y|a)\s*\d+\s*años\b/i;
const CHRISTMAS_TERMS = /(?:navidad|navideñ[oa]s?|pap[aá] noel|santa claus|reyes magos|cabalgata de reyes|belenes? navideñ[oa]s?|bel[eé]n viviente|villancicos|nochebuena|nochevieja|rosc[oó]n de reyes|encendido (?:de )?(?:luces|navideñ[oa])|alumbrado navideñ[oa]|cascanueces|tren de renos|taller de renos|taller de elfo|taller el grinch|mercadillo? navideñ[oa])/i;
export function christmasRelated(event) {
  return CHRISTMAS_TERMS.test(String(event?.title||'')+' '+String(event?.details||''));
}
// Only actual markets and fairs, never concerts or children's workshops
// whose description happens to mention a nearby Christmas market.
export function christmasMarketRelated(event) {
  const t=normalizePlace(event?.title || '').replace(/[’‘]/g,"'");
  if (/^(?:concierto|taller|inauguraci[oó]n|encendido|espectaculo|visita|pasacalle)\b/.test(t)) return false;
  if (/\b(?:mercadillo|mercado|mercadillos|mercados|market|feria artesanal|feria de artesania|feria de reyes|feria comercial)\b/.test(t)
      && /\b(?:navidad|naviden[oa]s?|xmas|christmas|noel|reyes)\b/.test(t)) return true;
  if (/^merc(?:a|a )navidad\b/.test(t)) return true;
  // The regional December craft fair is a named Christmas-season market,
  // not every artisan fair that takes place in December.
  return /^42\.ª feria de artesania de canarias.*san telmo/.test(t)
      && event?.source_name==='INFECAR · Feria de Artesanía de Canarias';
}
function marketGroupKey(e) {
  return [normalizePlace(e.title),normalizePlace(e.municipality),normalizePlace(e.venue)].join('|');
}
function marketGroups(events,today) {
  const groups=new Map();
  for(const event of events) {
    const key=marketGroupKey(event);
    if(!groups.has(key))groups.set(key,[]);
    groups.get(key).push(event);
  }
  return Array.from(groups.values()).map(group=>{
    const sessions=new Map();
    for(const e of group) {
      const slot=e.series_start?{...e,start:e.series_start,end:e.series_end}:e;
      sessions.set(String(slot.start)+'|'+String(slot.end||''),slot);
    }
    const ordered=Array.from(sessions.values()).sort((a,b)=>String(a.start).localeCompare(String(b.start)));
    return {...group[0],marketSessions:ordered};
  }).sort((a,b)=>{
    const active=e=>e.marketSessions.some(s=>isoDay(s.start)<=today && (isoDay(s.end)||isoDay(s.start))>=today);
    if(active(a)!==active(b))return active(a)?-1:1;
    return String(a.marketSessions[0].start).localeCompare(String(b.marketSessions[0].start));
  });
}
function seasonalYear(today) {
  return Number(today.slice(0,4)) - (Number(today.slice(5,7)) === 1 ? 1 : 0);
}
export function seasonalCelebration(event, kind, today) {
  const title=normalizePlace(event?.title || '');
  const date=isoDay(event?.start);
  const year=seasonalYear(today);
  if (!date || date<today || date<year+'-12-01' || date>(year+1)+'-01-06') return false;
  if (/^(?:fila 0|taller|curso)\b/.test(title)) return false;
  if (kind==='kings') {
    return /\b(?:cabalgata|pasacalle|visita|recepcion|llegada|entrega de (?:las )?llaves|pajes|auto de reyes|espectaculo familiar de reyes)\b/.test(title) &&
      /\b(?:reyes magos|reyes de|reyes en|reyes$|pajes)\b/.test(title);
  }
  return /\b(?:nochevieja|fin de ano|despide el ano|(?:pre-?)?campanadas|ano nuevo|teldespide|ultimo tardeo del ano)\b/.test(title);
}
const GENERIC_DESCRIPTION = /^(?:actividad en |actividad publicada|información básica facilitada|periodo de actividad|consulta la fuente |información del evento|evento publicado |fecha y hora extraídas)/i;
const isoOffset = (iso, days) => {
  const stamp = new Date(iso + 'T12:00:00Z');
  if (Number.isNaN(stamp.getTime())) return '';
  stamp.setUTCDate(stamp.getUTCDate() + days);
  return stamp.toISOString().slice(0, 10);
};
const longDay = iso => new Intl.DateTimeFormat('es-ES', {
  timeZone:'UTC', weekday:'long', day:'numeric', month:'long', year:'numeric'
}).format(new Date(iso + 'T12:00:00Z'));
export function intentPeriod(page, today=canaryToday()) {
  if (page?.kind === 'today') return {start:today,end:today,
    label:'Planes para hoy: ' + longDay(today)};
  if (page?.kind === 'weekend') {
    const dow = new Date(today + 'T12:00:00Z').getUTCDay();
    const fridayShift = dow === 0 ? -2 : 5 - dow;
    const fri = isoOffset(today, fridayShift);
    const sun = isoOffset(fri, 2);
    return {start:fri,end:sun,label:'Del ' + longDay(fri) + ' al ' + longDay(sun)};
  }
  return null;
}
export function familyFriendly(event) {
  const title=String(event?.title||'');
  const text=title+' '+String(event?.details||'');
  return !ONLY_ADULTS.test(text)&&(FAMILY_FRIENDLY.test(text)||/\binfantil(?:es)?\b/i.test(title));
}
export function landingIndexable(page, events) {
  if (!page?.kind && !page?.localExpansion) return events.length >= 3;
  const useful = events.filter(e => Number.isSafeInteger(e.id) && (e.id>0 || (page.kind==='christmas-markets' && e.id<0 && Number.isSafeInteger(e.series_id) && e.series_id>0)) &&
    String(e.title||'').trim().length>=5 &&
    String(e.venue||'').trim().length>=5 &&
    /^https:\/\//i.test(String(e.source_url||'')) &&
    String(e.details||'').trim().length>=90 &&
    !GENERIC_DESCRIPTION.test(String(e.details||'').trim()));
  return new Set(useful.map(e => normalizePlace(e.title))).size >= 3;
}

export function upcomingEvents(allEvents, page, today = canaryToday()) {
  if (!Array.isArray(allEvents) || !page) return [];
  const target = page.municipality ? normalizePlace(page.municipality) : '';
  const intent = intentPeriod(page, today);
  return allEvents.filter(event => {
    if (!event || event.id == null || !event.title || !isoDay(event.start)) return false;
    if (event.paid_promotion === true) return false;
    if (target && normalizePlace(event.municipality) !== target) return false;
    const lastDate = isoDay(event.end) || isoDay(event.start);
    if (lastDate < today) return false;
    // Time-based SEO requires an actual session start in the selected window.
    // No assumption that a month-long listing runs on every day in the range.
    if (intent && (isoDay(event.start) < today || isoDay(event.start) < intent.start ||
      isoDay(event.start) > intent.end)) return false;
    if (page.kind === 'kids' && !familyFriendly(event)) return false;
    if (page.kind === 'christmas' && !christmasRelated(event)) return false;
    if (page.kind === 'christmas-markets' && !christmasMarketRelated(event)) return false;
    if (['kings','new-year'].includes(page.kind) && !seasonalCelebration(event,page.kind,today)) return false;
    if (page.kind === 'free' && event.free !== 1 && event.free !== true) return false;
    if (page.kind && (!Number.isSafeInteger(event.id) || event.id === 0 || (event.id < 0 && (page.kind !== 'christmas-markets' || !Number.isSafeInteger(event.series_id) || event.series_id <= 0)))) return false;
    return true;
  }).sort((a, b) => {
    // Prefer future sessions; long-running activities that began weeks ago go later.
    const futureA = isoDay(a.start) >= today;
    const futureB = isoDay(b.start) >= today;
    if (futureA !== futureB) return futureA ? -1 : 1;
    const keyA = futureA ? String(a.start) : (isoDay(a.end) || isoDay(a.start));
    const keyB = futureB ? String(b.start) : (isoDay(b.end) || isoDay(b.start));
    return keyA.localeCompare(keyB) || String(a.id).localeCompare(String(b.id));
  });
}

// Keep the same official-image eligibility as the public D'Parranda catalog.
// Never display an unverified external image or a URL from an unknown host.
const OFFICIAL_IMAGE_HOSTS = new Set([
  'ingenio.es','www.ingenio.es','eventos.aguimes.es',
  'actividadesjuventud.laspalmasgc.es','artesescenicasgrancanaria.com',
  'www.artesescenicasgrancanaria.com','www.eventosgrancanaria.com',
  'www.tureservaonline.es','auditorioalfredokraus.es','teatroperezgaldos.es',
  'salainsulardeteatro.com','teatrocuyas.com','eventos.santabrigida.es',
  'lpacultura.com','cdn.prod.website-files.com','tejeda.eu','valleseco.es',
  'santamariadeguia.es','www.vegadesanmateo.es','vegadesanmateo.es',
  'api.sociedadfilarmonicalpgc.com','teror.es',
  'www.galdar.es','www.arucas.org','lpabibliotecas.com','www.maspalomas.com',
  'www.santaluciagc.com','www.telde.es','teldecultura.org',
  'cclasarenas.com','www.centroscomerciales.elcorteingles.es','sietepalmascc.com','www.vivealisios.com'
]);

const MOGAN_PDF = 'https://drive.google.com/file/d/1VxOoS5Y20SZCoFPqLlxEgPCHIkk9YT3v/view';
const MOGAN_IMAGE = 'https://drive.google.com/thumbnail?id=1VxOoS5Y20SZCoFPqLlxEgPCHIkk9YT3v&sz=w640';
const MOGAN_SOURCE = 'Centro Comercial Mogán Mall · Agenda de Navidad 2026';
export function officialPosterUrl(event) {
  if (!event || event.image_status !== 'official_remote' || !event.image_url) return '';
  // Public image is a Google-hosted thumbnail of Mogán Mall's own PDF,
  // which the organiser links directly from its Christmas programme.
  // Never allow arbitrary Drive documents merely because they have an image flag.
  if (event.source_name === MOGAN_SOURCE && event.source_url === MOGAN_PDF &&
      event.image_origin === MOGAN_PDF && event.image_url === MOGAN_IMAGE)
    return MOGAN_IMAGE;
  try {
    const url = new URL(String(event.image_url));
    return url.protocol === 'https:' && OFFICIAL_IMAGE_HOSTS.has(url.hostname)
      ? url.href : '';
  } catch { return ''; }
}

function eventDateLabel(event, today) {
  // Some official programmes advertise two *separate* sessions on one day.
  // Show both sessions on the card; never imply an uninterrupted 11–20 event.
  const sessions = /Horario anunciado:\s*((?:\d{2}:\d{2}[–-]\d{2}:\d{2})(?:,\s*\d{2}:\d{2}[–-]\d{2}:\d{2})+)/.exec(
    String(event.details || ''));
  if (sessions) return dateText(event.start).split(' · ')[0] +
    ' · Dos sesiones: ' + sessions[1].replace(/,\s*/g, ' y ');
  const start = isoDay(event.start);
  const end = isoDay(event.end);
  if (end && end > start) {
    if (start < today) return 'En curso · Hasta el ' + dateText(event.end).split(' · ')[0];
    if (end===isoOffset(start,1) && /T\d{2}:\d{2}/.test(event.start) && /T\d{2}:\d{2}/.test(event.end)) return dateText(event.start)+' – '+dateText(event.end);
    return 'Del ' + dateText(event.start).split(' · ')[0] + ' al ' + dateText(event.end).split(' · ')[0];
  }
  return dateText(event.start);
}

function eventCard(event, today, headingTag='h3', audienceKind=null) {
  const title = escapeHtml(event.title);
  const city = escapeHtml(event.municipality);
  const venue = escapeHtml(event.venue || 'Consulta el lugar en la fuente');
  const date = escapeHtml(event.marketSessions
    ? event.marketSessions.map(s=>{const label=eventDateLabel(s,today);const endTime=/T(\d{2}:\d{2})/.exec(String(s.end||''));return endTime&&isoDay(s.end)===isoDay(s.start)&&/T\d{2}:\d{2}/.test(s.start)?label+'–'+endTime[1]:label;}).join(' · ')
    : eventDateLabel(event, today)+(headingTag==='h4'&&!String(event.start).includes('T')&&!String(event.details||'').includes('Horario anunciado:')?' · Horario por confirmar':''));
  const marketDetails=event.marketSessions&&event.details
    ? '<p class="market-details">'+escapeHtml(String(event.details).slice(0,480))+'</p>' : '';
  const category = escapeHtml(categoryNames[event.category] || 'Plan');
  const eventLink = '/evento/' + encodeURIComponent(String(event.id));
  const source = safeUrl(event.source_url);
  const sourceLink = source
    ? '<a class="source" target="_blank" rel="noopener noreferrer" href="' + escapeHtml(source) + '">Fuente del evento</a>'
    : '';
  const photo = officialPosterUrl(event);
  const imageSrc = browserPosterUrl(event,photo);
  const poster = photo && (photo === MOGAN_IMAGE || /\/plot\/event_/.test(photo) ||
    /https:\/\/(?:eventos\.santabrigida\.es|lpacultura\.com|teror\.es|tejeda\.eu|www\.galdar\.es|www\.arucas\.org|santamariadeguia\.es)\//.test(photo));
  const cover = '<div class="cover-fallback" aria-hidden="true">'
    + '<span class="cover-top">D’PARRANDA · GRAN CANARIA</span>'
    + '<strong class="cover-name">' + title + '</strong>'
    + '<span class="cover-bottom">' + category + ' · ' + city + '</span></div>'
    + (imageSrc ? '<img class="official-cover' + (poster ? ' poster-art' : '') + '" '
      + 'src="' + escapeHtml(imageSrc) + '" data-poster-source="' + escapeHtml(photo) + '" '
      + 'loading="lazy" decoding="async" referrerpolicy="strict-origin-when-cross-origin" '
      + 'alt="' + escapeHtml(event.image_alt || ('Cartel del evento: ' + event.title)) + '">'
      : '');
  return '<article class="event-card"><a class="event-primary" href="' + eventLink + '">'
    + '<div class="cover" data-category="' + escapeHtml(event.category || 'otros') + '">' + cover + '</div>'
    + '<div class="event-content"><span class="category">' + category + '</span>'
    + '<'+headingTag+'>' + title + '</'+headingTag+'><p class="date">' + date + '</p>'
    + (audienceKind ? audienceInfoHtml(event,audienceKind) : headingTag==='h4'&&(event.free===1||event.free===true)?'<p class="date">Entrada gratuita confirmada</p>':'')
    + '<p class="venue">' + venue + ' · ' + city + '</p>' + marketDetails
    + '<strong class="open">Ver detalles del evento →</strong></div></a>'
    + (sourceLink ? '<div class="source-line">' + sourceLink + '</div>' : '') + '</article>';
}

export function renderIntentSitemap(allEvents, today=canaryToday()) {
  const urls = SEO_PAGES.filter(page => (page.kind || page.localExpansion) &&
    landingIndexable(page, upcomingEvents(allEvents, page, today)))
    .map(page => SITE + page.path);
  return '<?xml version="1.0" encoding="UTF-8"?>\n'
    + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + urls.map(url => '  <url><loc>' + escapeHtml(url) + '</loc></url>').join('\n')
    + '\n</urlset>\n';
}

// The official programme includes dates for some neighbourhood activities
// without an exact venue or itinerary. Show them as editorial information,
// not geolocated events or Event structured data.
function teldelandiaProgram(today) {
  if (today < '2026-11-27' || today > '2027-01-11') return '';
  const pending = teldelandia.pending.filter(p => isoDay(p.end || p.start) >= today);
  const rows = pending.map(p => {
    const dates = dateText(p.start) + (p.end ? ' – ' + dateText(p.end) : '');
    return '<li><strong>'+escapeHtml(dates)+' · '+escapeHtml(p.title)+'</strong><br>'+
      escapeHtml(p.area)+' — '+escapeHtml(p.pending)+'</li>';
  }).join('');
  return '<section class="editorial" aria-labelledby="teldelandia-heading">'+
    '<h2 id="teldelandia-heading">Navidad en Telde 2026–2027 · Teldelandia</h2>'+
    '<p>La programación navideña de Telde reúne conciertos, exposiciones, teatro infantil, villancicos, '+
    'visitas de Papá Noel, ferias y actos de Reyes. Consulta las fichas de la agenda y el '+
    '<a href="'+escapeHtml(teldelandia.pdf)+'" target="_blank" rel="noopener noreferrer">programa municipal completo en PDF</a>. '+
    'También puedes consultar las <a href="'+escapeHtml(teldelandia.source)+'" target="_blank" rel="noopener noreferrer">novedades de Telde Cultura</a>.</p>'+
    (rows ? '<h3>Otras actividades anunciadas en los barrios</h3>'+
      '<p>La programación oficial anuncia estas citas, pero aún no detalla todos sus horarios o puntos de encuentro. '+
      'Comprueba los datos con la organización antes de desplazarte.</p><ul>'+rows+'</ul>' : '')+
    '</section>';
}

function christmasSponsor(ad) {
  // Editorial events and paid placements must never be interchangeable.
  if (!ad || ad.id !== 'arimar-fundador' || ad.enabled !== true) return '';
  let link;
  try {
    link = new URL(String(ad.button_url || ''));
    if (link.protocol !== 'https:') return '';
    link.searchParams.set('utm_source', 'dparranda');
    link.searchParams.set('utm_medium', 'banner');
    link.searchParams.set('utm_campaign', 'arimar');
    link.searchParams.set('utm_content', 'navidad');
  } catch { return ''; }
  const image = /^\/sponsors\/[a-z0-9._/-]+\.(?:webp|png|jpe?g)$/i.test(String(ad.image || ''))
    ? '<img src="' + escapeHtml(ad.image) + '" loading="lazy" decoding="async" alt="' + escapeHtml(ad.image_alt || 'Imagen de AriMar') + '">'
    : '';
  return '<aside class="christmas-sponsored" aria-label="Publicidad de AriMar">' +
    '<span class="christmas-sponsored-label">ESPACIO PATROCINADO · PUBLICIDAD</span>' +
    '<a href="' + escapeHtml(link.href) + '" data-sponsored-click="arimar-fundador" target="_blank" rel="sponsored noopener noreferrer">' +
    '<span class="christmas-sponsored-image">' + image + '</span>' +
    '<span class="christmas-sponsored-copy"><strong>' + escapeHtml(ad.headline || 'AriMar') + '</strong>' +
    '<small>' + escapeHtml(ad.description || '') + '</small>' +
    '<span class="christmas-sponsored-cta">' + escapeHtml(ad.button_text || 'Ver más') + '</span></span></a></aside>';
}

// One evergreen island hub. Counts are catalogue records, not estimates of
// attendance or unique shows, and date-specific counts are session starts.
// Other municipalities/categories open a validated filter in the existing PWA;
// fragments do not introduce new competing indexable URLs.
const ISLAND_MUNICIPALITIES = Object.freeze(['Agaete','Agüimes','Artenara','Arucas','Firgas','Gáldar','Ingenio','La Aldea de San Nicolás','Las Palmas de Gran Canaria','Mogán','Moya','San Bartolomé de Tirajana','Santa Brígida','Santa Lucía de Tirajana','Santa María de Guía','Tejeda','Telde','Teror','Valleseco','Valsequillo','Vega de San Mateo']);
const ISLAND_CATEGORIES = Object.freeze([
  ['musica','Conciertos y música'],['cultura','Cultura, teatro y exposiciones'],
  ['familia','Actividades familiares'],['deporte','Deportes'],['gastronomia','Gastronomía'],
  ['naturaleza','Naturaleza y aire libre'],['ocio','Ocio y fiestas'],['otros','Otros planes']
]);
const agendaUrl = params => '/#agenda=1'+Object.entries(params).map(([key,value])=>'&'+key+'='+encodeURIComponent(value)).join('');
const countLabel = n => n+' '+(n===1?'cita':'citas');

function islandAgendaOverview(events,today) {
  const links = [
    ['hoy','Eventos de hoy',longDay(today)],
    ['fin-de-semana','Este fin de semana',intentPeriod(pageForKey('fin-de-semana'),today).label],
    ['con-ninos','Planes con niños','Propuestas familiares e infantiles'],
    ['gratis','Planes gratis','Gratuidad confirmada']
  ].map(([key,label,detail])=>{
    const page=pageForKey(key), selection=upcomingEvents(events,page,today);
    return {href:page.path,label,detail,count:selection.length};
  });
  const municipalities = ISLAND_MUNICIPALITIES.map(name=>{
    const selection=events.filter(event=>event.municipality===name);
    const page=SEO_PAGES.find(page=>page.municipality===name);
    return {label:name,count:selection.length,
      href:page&&landingIndexable(page,selection)?page.path:agendaUrl({municipio:name})};
  }).filter(item=>item.count>0);
  const categories=ISLAND_CATEGORIES.map(([key,label])=>({label,count:events.filter(e=>e.category===key).length,href:agendaUrl({categoria:key})})).filter(item=>item.count>0);
  const week=events.filter(e=>isoDay(e.start)>=today&&isoDay(e.start)<=isoOffset(today,6)).length;
  return {links,municipalities,categories,week};
}
function renderIslandAgendaOverview(overview) {
  const quick=overview.links.map(item=>'<li><a href="'+escapeHtml(item.href)+'"><strong>'+escapeHtml(item.label)+' · '+countLabel(item.count)+'</strong><span>'+escapeHtml(item.detail)+'</span></a></li>').join('');
  const chips=items=>items.map(item=>'<a href="'+escapeHtml(item.href)+'">'+escapeHtml(item.label)+' <small>('+countLabel(item.count)+')</small></a>').join('');
  return '<section class="verified-upcoming island-guide" aria-labelledby="island-guide-heading"><h2 id="island-guide-heading">Encuentra planes por fecha, municipio o actividad</h2><p>Elige tu agenda. Las cifras cuentan las citas publicadas; varias sesiones de un espectáculo pueden ser citas distintas. Los planes de hoy se muestran por fecha, no como disponibilidad en tiempo real.</p><ul>'+quick+'</ul>'+
    (overview.municipalities.length?'<details><summary>Eventos por municipio · '+overview.municipalities.length+' municipios con citas</summary><nav aria-label="Eventos por municipio" class="towns">'+chips(overview.municipalities)+'</nav></details>':'')+
    (overview.categories.length?'<details><summary>Eventos por tipo de actividad</summary><nav aria-label="Eventos por categoría" class="towns">'+chips(overview.categories)+'</nav></details>':'')+
    '<p class="island-guide-actions"><a href="'+escapeHtml(agendaUrl({cuando:'week'}))+'">Próximos 7 días: '+countLabel(overview.week)+' con sesión fechada</a><a href="'+escapeHtml(agendaUrl({}))+'">Abrir toda la agenda con filtros →</a></p></section>';
}

// Date-specific landings have a complete text agenda, with a limited number
// of posters per day. No assumptions about the hours of an ongoing programme.
function renderDateAgenda(page, events, today, period) {
  const groups=[];
  for(let day=period.start;day<=period.end;day=isoOffset(day,1)){
    if(day<today)continue;
    groups.push({day,events:events.filter(e=>isoDay(e.start)===day)});
  }
  const when=page.kind==='today'?'today':'weekend';
  const towns=ISLAND_MUNICIPALITIES.map(name=>({name,count:events.filter(e=>e.municipality===name).length})).filter(x=>x.count);
  const categories=ISLAND_CATEGORIES.map(([key,name])=>({key,name,count:events.filter(e=>e.category===key).length})).filter(x=>x.count);
  const free=events.filter(e=>e.free===1||e.free===true).length;
  const family=events.filter(familyFriendly).length;
  const dateNav=groups.length>1?'<nav class="date-agenda-days" aria-label="Ir al día de la agenda">'+
    groups.map(g=>'<a href="#dia-'+g.day+'">'+escapeHtml(longDay(g.day))+' <small>('+countLabel(g.events.length)+')</small></a>').join('')+'</nav>':'';
  const filterLinks=(items,param)=>items.map(item=>'<a href="'+escapeHtml(agendaUrl({cuando:when,[param]:item.key||item.name}))+'">'+escapeHtml(item.name)+' <small>('+countLabel(item.count)+')</small></a>').join('');
  const guide='<section class="verified-upcoming island-guide date-guide" aria-labelledby="date-guide-heading">'+
    '<h2 id="date-guide-heading">Organiza tu plan '+(when==='today'?'para hoy':'del fin de semana')+'</h2>'+
    '<p>'+escapeHtml(countLabel(events.length))+' con inicio en las fechas indicadas · '+towns.length+' municipios con citas'+
    (free?' · '+countLabel(free)+' con gratuidad confirmada':'')+(family?' · '+countLabel(family)+' familiares o infantiles':'')+
    '. Las cifras se refieren a fechas publicadas, no a plazas disponibles ni a sesiones todavía pendientes por hora.</p>'+
    dateNav+(towns.length?'<details><summary>Filtrar por municipio en la agenda</summary><nav aria-label="Abrir agenda por municipio" class="towns">'+filterLinks(towns,'municipio')+'</nav></details>':'')+
    (categories.length?'<details><summary>Filtrar por categoría en la agenda</summary><nav aria-label="Abrir agenda por categoría" class="towns">'+filterLinks(categories,'categoria')+'</nav></details>':'')+
    '<p class="island-guide-actions"><a href="'+escapeHtml(agendaUrl({cuando:when}))+'">Ver planes aún próximos o en curso en el buscador →</a><a href="'+pageForKey(when==='today'?'fin-de-semana':'hoy').path+'">'+(when==='today'?'Eventos este fin de semana':'Eventos de hoy')+'</a></p></section>';
  const listItem=event=>{
    const timeLabel=eventDateLabel(event,today);
    const price=event.free===1||event.free===true?' · Entrada gratuita confirmada':'';
    const locality=[event.venue||'Consulta el recinto',event.municipality].filter(Boolean).join(' · ');
    const source=safeUrl(event.source_url);
    return '<li><a href="/evento/'+encodeURIComponent(String(event.id))+'"><strong>'+escapeHtml(event.title)+'</strong><span>'+
      escapeHtml(timeLabel+(!String(event.start).includes('T')&&!timeLabel.includes('Dos sesiones:')?' · Horario por confirmar':'')+' · '+locality)+'</span><span>'+
      escapeHtml((categoryNames[event.category]||'Plan')+price)+'</span></a>'+
      (source?'<a class="date-source" href="'+escapeHtml(source)+'" target="_blank" rel="noopener noreferrer">Fuente del evento</a>':'')+'</li>';
  };
  const sections=groups.map(g=>{
    // Preserve date order and avoid the first busy day hiding all later days.
    const posters=g.events.slice(0,6), rest=g.events.slice(6);
    return '<section class="date-agenda-day" id="dia-'+g.day+'" aria-labelledby="heading-'+g.day+'"><h3 id="heading-'+g.day+'">'+escapeHtml(longDay(g.day))+'</h3>'+
      '<p class="day-count">'+countLabel(g.events.length)+' con fecha publicada</p>'+
      (posters.length?'<div class="cards">'+posters.map(e=>eventCard(e,today,'h4')).join('')+'</div>':'<p class="day-count">Todavía no hay citas fechadas para este día.</p>')+
      (rest.length?'<div class="verified-upcoming date-agenda-list"><h4>Más eventos del día ('+rest.length+')</h4><ul>'+rest.map(listItem).join('')+'</ul></div>':'')+'</section>';
  }).join('');
  return {guide,sections};
}

// Age/price are published conditions, never inferred from the category, title,
// a missing price, the plot of a show, or the absence of an age restriction.
function audienceInfo(event, kind) {
  const details=String(event.details||'');
  const price=String(event.price||'').trim();
  const free=event.free===1||event.free===true;
  const age=/(?:\b(?:exclusiv[oa]s?|exclusivamente|dirigido)\s+(?:a |para )?(?:personas |j[oó]venes |niñ[oa]s )?(?:entre|de)\s*\d{1,2}\s*(?:y|a)\s*\d{1,2}\s*años\b|\b(?:edad(?:es)?(?: recomendada[s]?)?\s*[:–-]?\s*(?:de|entre)?\s*\d{1,2}(?:\s*(?:y|a|-)\s*\d{1,2})?\s*años|(?:p[uú]blico|recomendad[oa] para|dirigido a|edad(?: recomendada)?\s*[:–-]?)\s*(?:a partir de|desde|mayores de)\s*\d{1,2}\s*años)\b|\b(?:para todas las edades|todas las edades)\b)/i.exec(details);
  const conditions=[];
  if(/\b(?:productos|consumiciones)\b[^.]{0,80}\b(?:de pago|se pagan)\b/i.test(details))conditions.push('Productos o consumiciones de pago');
  if(/\b(?:aforo limitado|plazas limitadas)\b/i.test(details))conditions.push('Aforo o plazas limitados');
  if(/\b(?:inscripci[oó]n obligatoria|reserva obligatoria|requiere (?:inscripci[oó]n|reserva)|previa (?:inscripci[oó]n|reserva))\b/i.test(details))conditions.push('Requiere inscripción o reserva');
  if(/\bprioridad\s+soci(?:os|as|@s)\b/i.test(details))conditions.push('Prioridad a socios; consulta acceso general');
  if(!conditions.length&&/\bconsulta (?:plazas e inscripci[oó]n|condiciones de acceso)\b/i.test(details))conditions.push('Consulta plazas y condiciones');
  return {
    price:free ? (/acceso libre/i.test(price)?'Acceso libre confirmado':'Entrada gratuita confirmada') :
      (price ? 'Precio publicado: '+price.slice(0,100) : 'Precio: consulta la fuente'),
    age:age?'Edad anunciada: '+age[0]:(kind==='kids'?'Edad: consulta la fuente':''),
    conditions
  };
}
function audienceInfoHtml(event,kind) {
  const info=audienceInfo(event,kind);
  return '<p class="audience-price">'+escapeHtml(info.price)+'</p>'+
    (info.age?'<p class="audience-note">'+escapeHtml(info.age)+'</p>':'')+
    info.conditions.map(c=>'<p class="audience-note">'+escapeHtml(c)+'</p>').join('');
}
function renderAudienceAgenda(page, events, today) {
  const groups=ISLAND_MUNICIPALITIES.map(name=>({name,events:events.filter(e=>normalizePlace(e.municipality)===normalizePlace(name))})).filter(g=>g.events.length);
  const recognized=new Set(groups.flatMap(g=>g.events));
  const other=events.filter(e=>!recognized.has(e));
  if(other.length)groups.push({name:'Municipio por confirmar',events:other});
  groups.forEach((g,i)=>g.id='zona-'+(i+1));
  const dateCount=(start,end)=>events.filter(e=>isoDay(e.start)>=start&&isoDay(e.start)<=end).length;
  const weekend=intentPeriod(pageForKey('fin-de-semana'),today);
  const todayCount=dateCount(today,today);
  const weekendCount=dateCount(weekend.start<today?today:weekend.start,weekend.end);
  const weekCount=dateCount(today,isoOffset(today,6));
  const freeCount=events.filter(e=>e.free===1||e.free===true).length;
  const familyCount=events.filter(familyFriendly).length;
  const municipalityCount=groups.length-(other.length?1:0);
  const kind=page.kind;
  const hero=countLabel(events.length)+' con fecha actual o futura · '+municipalityCount+' municipios con citas. '+
    (kind==='free'?'Acceso gratuito anunciado; comprueba condiciones de participación.':'Actividades anunciadas como familiares o infantiles; consulta edad y precio.');
  const guide='<section class="verified-upcoming island-guide date-guide" aria-labelledby="audience-guide-heading"><h2 id="audience-guide-heading">'+
    (kind==='free'?'Qué hacer gratis en Gran Canaria':'Encuentra actividades infantiles y familiares')+'</h2><p>'+
    escapeHtml(countLabel(todayCount)+' con inicio hoy · '+countLabel(weekendCount)+' con inicio este fin de semana · '+countLabel(weekCount)+' con inicio en los próximos 7 días')+
    (kind==='kids'?' · '+countLabel(freeCount)+' con gratuidad confirmada':' · '+countLabel(familyCount)+' familiares o infantiles')+
    '. Las cifras cuentan citas, no actividades distintas ni disponibilidad por hora. Los programas de varios días no se contabilizan como sesiones diarias.</p>'+
    '<nav aria-label="Ir a los planes por municipio" class="date-agenda-days">'+groups.map(g=>'<a href="#'+g.id+'">'+escapeHtml(g.name)+' <small>('+countLabel(g.events.length)+')</small></a>').join('')+'</nav>'+
    '<p class="island-guide-actions"><a href="'+pageForKey(kind==='free'?'con-ninos':'gratis').path+'">'+(kind==='free'?'Ver toda la agenda con niños':'Ver todos los planes gratis')+'</a><a href="'+pageForKey('fin-de-semana').path+'">Todos los eventos del fin de semana</a></p></section>';
  const listItem=event=>{
    const d=eventDateLabel(event,today);
    const location=[event.venue||'Consulta el recinto',event.municipality].filter(Boolean).join(' · ');
    const source=safeUrl(event.source_url);
    const info=audienceInfo(event,kind);
    return '<li><a href="/evento/'+encodeURIComponent(String(event.id))+'"><strong>'+escapeHtml(event.title)+'</strong><span>'+
      escapeHtml(d+(!String(event.start).includes('T')&&!d.includes('Dos sesiones:')?' · Horario por confirmar':'')+' · '+location)+'</span><span class="audience-price">'+escapeHtml(info.price)+'</span>'+
      (info.age?'<span>'+escapeHtml(info.age)+'</span>':'')+info.conditions.map(c=>'<span>'+escapeHtml(c)+'</span>').join('')+'</a>'+
      (source?'<a class="date-source" href="'+escapeHtml(source)+'" target="_blank" rel="noopener noreferrer">Fuente del evento</a>':'')+'</li>';
  };
  const sections=groups.map(g=>{
    const posters=g.events.slice(0,6), rest=g.events.slice(6);
    return '<section class="date-agenda-day audience-day" id="'+g.id+'" aria-labelledby="heading-'+g.id+'"><h3 id="heading-'+g.id+'">'+escapeHtml(g.name)+'</h3>'+
      '<p class="day-count">'+countLabel(g.events.length)+' con fecha publicada</p>'+
      '<div class="cards">'+posters.map(e=>eventCard(e,today,'h4',kind)).join('')+'</div>'+
      (rest.length?'<div class="verified-upcoming date-agenda-list"><h4>Más planes en '+escapeHtml(g.name)+' ('+rest.length+')</h4><ul>'+rest.map(listItem).join('')+'</ul></div>':'')+'</section>';
  }).join('');
  return {guide,sections,hero,ordered:groups.flatMap(g=>g.events)};
}

// Seasonal agenda is a complete, date-grouped calendar. Key dates are linked
// first so early visits and concerts cannot hide the actual celebrations.
function renderSeasonAgenda(page, events, today) {
  const kings=page.kind==='kings';
  const year=seasonalYear(today);
  const keyDays=kings?[(year+1)+'-01-05',(year+1)+'-01-06']:[year+'-12-31',(year+1)+'-01-01'];
  const groups=[...new Set(events.map(e=>isoDay(e.start)))].map(day=>({
    day, events:events.filter(e=>isoDay(e.start)===day)
  }));
  const places=ISLAND_MUNICIPALITIES.filter(name=>events.some(e=>normalizePlace(e.municipality)===normalizePlace(name)));
  const nav=[...groups].sort((a,b)=>(keyDays.includes(b.day)?1:0)-(keyDays.includes(a.day)?1:0)||a.day.localeCompare(b.day));
  const highlights=keyDays.map(day=>{
    if(day<today)return '';
    const n=groups.find(g=>g.day===day)?.events.length||0;
    return n?'<a href="#dia-'+day+'">'+escapeHtml(longDay(day))+' · '+countLabel(n)+'</a>':
      '<span>'+escapeHtml(longDay(day))+': sin citas publicadas en esta agenda todavía</span>';
  }).filter(Boolean).join(' ');
  const hero=countLabel(events.length)+' con fecha publicada'+(places.length?' · '+places.length+' municipios con citas':'')+
    '. '+(kings?'Cabalgatas, llegadas, visitas y recepciones anunciadas.':'Preuvas, campanadas, fiestas y otras celebraciones de fin de año anunciadas.');
  const guide='<section class="verified-upcoming island-guide date-guide" aria-labelledby="season-guide-heading"><h2 id="season-guide-heading">'+
    (kings?'Cuándo son las cabalgatas de Reyes y las visitas':'Dónde celebrar Nochevieja y Año Nuevo')+'</h2>'+
    '<p>'+escapeHtml(kings?'Consulta primero el 5 y 6 de enero. No todas las visitas son cabalgatas; revisa el lugar, la salida o el recorrido en la ficha.':'Consulta primero el 31 de diciembre y el 1 de enero. Los conciertos y las fiestas anticipadas tienen sus propias fechas.')+'</p>'+
    (highlights?'<p class="island-guide-actions">'+highlights+'</p>':'')+
    '<nav aria-label="Ir al día de la programación" class="date-agenda-days">'+nav.map(g=>'<a href="#dia-'+g.day+'">'+escapeHtml(longDay(g.day))+' <small>('+countLabel(g.events.length)+')</small></a>').join('')+'</nav>'+
    (places.length?'<p>Municipios con citas en esta agenda: '+escapeHtml(places.join(' · '))+'.</p>':'')+
    '<p>Se muestran fechas anunciadas, no plazas disponibles. Si falta un horario, precio o recorrido, consulta la fuente del organizador.</p>'+
    '<p class="island-guide-actions"><a href="'+pageForKey('navidad').path+'">Toda la programación de Navidad</a><a href="'+pageForKey('gran-canaria').path+'">Otros eventos en Gran Canaria</a></p></section>';
  const listItem=event=>{
    const location=[event.venue||'Consulta el recinto',event.municipality].filter(Boolean).join(' · ');
    const source=safeUrl(event.source_url);
    const info=audienceInfo(event,page.kind);
    const date=eventDateLabel(event,today);
    return '<li><a href="/evento/'+encodeURIComponent(String(event.id))+'"><strong>'+escapeHtml(event.title)+'</strong><span>'+
      escapeHtml(date+(!String(event.start).includes('T')&&!date.includes('Dos sesiones:')?' · Horario por confirmar':'')+' · '+location)+'</span><span class="audience-price">'+escapeHtml(info.price)+'</span>'+
      info.conditions.map(c=>'<span>'+escapeHtml(c)+'</span>').join('')+'</a>'+
      (source?'<a class="date-source" href="'+escapeHtml(source)+'" target="_blank" rel="noopener noreferrer">Fuente del evento</a>':'')+'</li>';
  };
  const sections=groups.map(g=>'<section class="date-agenda-day" id="dia-'+g.day+'" aria-labelledby="heading-'+g.day+'"><h3 id="heading-'+g.day+'">'+escapeHtml(longDay(g.day))+'</h3>'+
    '<p class="day-count">'+countLabel(g.events.length)+' con fecha publicada</p><div class="cards">'+g.events.slice(0,6).map(e=>eventCard(e,today,'h4',page.kind)).join('')+'</div>'+
    (g.events.length>6?'<div class="verified-upcoming date-agenda-list"><h4>Más citas del día ('+(g.events.length-6)+')</h4><ul>'+g.events.slice(6).map(listItem).join('')+'</ul></div>':'')+'</section>').join('');
  return {hero,guide,sections,ordered:groups.flatMap(g=>g.events)};
}

// Municipal pages: complete crawlable agenda, with a bounded number of posters.
function renderLocalAgenda(page, events, today) {
  const startsToday=events.filter(e=>isoDay(e.start)===today).length;
  const week=events.filter(e=>isoDay(e.start)>=today&&isoDay(e.start)<=isoOffset(today,6)).length;
  const free=events.filter(e=>e.free===1||e.free===true).length;
  const family=events.filter(familyFriendly).length;
  const venues=[...new Set(events.map(e=>String(e.venue||'').trim()).filter(Boolean))].slice(0,8);
  const localLink=params=>agendaUrl({municipio:page.municipality,...params});
  const guide='<section class="verified-upcoming island-guide" aria-labelledby="local-guide-heading"><h2 id="local-guide-heading">Qué hacer en '+escapeHtml(page.place)+' hoy y en los próximos días</h2><p>'+
     countLabel(startsToday)+' con inicio hoy · '+countLabel(week)+' con inicio en los próximos 7 días · '+countLabel(free)+' de entrada gratuita confirmada · '+countLabel(family)+' familiares o infantiles. Las fechas no indican disponibilidad de plazas.</p>'+
     '<p class="island-guide-actions"><a href="'+escapeHtml(localLink({cuando:'today'}))+'">Ver planes de hoy</a><a href="'+escapeHtml(localLink({cuando:'week'}))+'">Próximos 7 días</a><a href="'+escapeHtml(localLink({}))+'">Abrir agenda con filtros →</a></p>'+
     (venues.length?'<p>Recintos de la programación: '+escapeHtml(venues.join(' · '))+'.</p>':'')+'</section>';
  const listItem=event=>{
    const source=safeUrl(event.source_url);
    const date=eventDateLabel(event,today);
    const price=event.free===1||event.free===true?'Entrada gratuita confirmada':event.price?'Precio publicado: '+String(event.price).slice(0,100):'Precio: consulta la fuente';
    return '<li><a href="/evento/'+encodeURIComponent(String(event.id))+'"><strong>'+escapeHtml(event.title)+'</strong><span>'+
      escapeHtml(date+(!String(event.start).includes('T')&&!String(event.end||'').includes('T')?' · Horario por confirmar':'')+' · '+(event.venue||'Consulta el recinto'))+'</span><span>'+escapeHtml((categoryNames[event.category]||'Plan')+' · '+price)+'</span></a>'+
      (source?'<a class="date-source" href="'+escapeHtml(source)+'" target="_blank" rel="noopener noreferrer">Fuente del evento</a>':'')+'</li>';
  };
  const rest=events.slice(8);
  const sections='<div class="cards">'+events.slice(0,8).map(e=>eventCard(e,today,'h3','local')).join('')+'</div>'+
    (rest.length?'<div class="verified-upcoming date-agenda-list"><h3>Más eventos en '+escapeHtml(page.municipality)+' ('+rest.length+')</h3><ul>'+rest.map(listItem).join('')+'</ul></div>':'');
  return {guide,sections,hero:countLabel(events.length)+' con fecha actual o futura en '+page.place+'. Consulta fechas, horarios, recintos y fuentes; abre cada ficha para conocer los detalles.'};
}

export function renderLanding(page, allEvents, opts = {}) {
  const today = opts.today || canaryToday();
  const events = upcomingEvents(allEvents, page, today);
  const maxCards = page.key === 'telde' ? events.length : (page.kind === 'christmas' || page.kind === 'mall') ? 120 : 48;
  const displayEvents = page.kind==='christmas-markets' ? marketGroups(events,today) : events;
  const dateAgendaKind = page.kind==='today'||page.kind==='weekend';
  const audienceKind = page.kind==='free'||page.kind==='kids';
  const audienceAgenda = audienceKind && events.length ? renderAudienceAgenda(page,events,today) : null;
  const seasonKind = page.kind==='kings'||page.kind==='new-year';
  const seasonAgenda = seasonKind && events.length ? renderSeasonAgenda(page,events,today) : null;
  const localAgenda = (page.localExpansion || page.key==='aguimes') && events.length ? renderLocalAgenda(page,events,today) : null;
  const limited = localAgenda ? events : seasonAgenda ? seasonAgenda.ordered : audienceAgenda ? audienceAgenda.ordered : dateAgendaKind ? displayEvents : displayEvents.slice(0, maxCards);
  const indexable = landingIndexable(page, events);
  const period = intentPeriod(page, today);
  const dateAgenda = dateAgendaKind && events.length ? renderDateAgenda(page,events,today,period) : null;
  const islandOverview = page.key==='gran-canaria' ? islandAgendaOverview(events,today) : null;
  const islandGuide = islandOverview && events.length ? renderIslandAgendaOverview(islandOverview) : '';
  const heroIntro = localAgenda ? localAgenda.hero : seasonAgenda ? seasonAgenda.hero : audienceAgenda ? audienceAgenda.hero : islandOverview && events.length ? countLabel(events.length)+' con fecha actual o futura'+(islandOverview.municipalities.length ? ' · '+islandOverview.municipalities.length+' municipios con citas' : '')+'. Descubre conciertos, cultura, fiestas y planes en familia por toda la isla.' : page.intro || (period ? period.label : 'Conciertos, cultura y experiencias. Encuentra tu próximo plan.');
  const agendaHeading = page.agendaHeading || ({weekend:'Planes de este fin de semana',today:'Planes para hoy',
    kids:'Próximos planes para disfrutar en familia',free:'Próximos planes gratuitos',
    christmas:'Próximas actividades de Navidad en Gran Canaria'})[page.kind] || 'Próximos planes';
  const canonical = SITE + page.path;
  const year = seasonalYear(today);
  const pageTitle = page.kind === 'christmas'
    ? 'Navidad en Gran Canaria ' + year + ' | Agenda, mercadillos y Reyes Magos | D’Parranda'
    : page.kind === 'christmas-markets' ? 'Mercadillos navideños Gran Canaria '+year+'–'+(year+1)+': fechas y horarios | D’Parranda'
    : page.kind === 'kings' ? 'Cabalgatas de Reyes Magos en Gran Canaria '+(year+1)+' | Horarios | D’Parranda'
    : page.kind === 'new-year' ? 'Nochevieja en Gran Canaria '+year+' | Campanadas y fiestas | D’Parranda' : page.title;
  const pageHeading=seasonKind ? (page.kind==='kings'?'Cabalgatas de Reyes Magos en Gran Canaria '+(year+1)+': visitas y horarios':'Nochevieja en Gran Canaria '+year+': campanadas y fiestas de Año Nuevo') : page.heading;
  const pageDescription=seasonKind ? (page.kind==='kings'?'Cabalgatas y visitas de Reyes Magos '+(year+1)+' en Gran Canaria: consulta el 5 de enero y las demás fechas, municipios, horarios y fuentes oficiales.':'Dónde celebrar Nochevieja '+year+' en Gran Canaria: preuvas, campanadas, fiestas del 31 de diciembre y Año Nuevo '+(year+1)+'. Consulta fechas, lugares y entradas publicadas.') : page.description;
  const pageLinks = SEO_PAGES.filter(item=>item.key===page.key ||
    (!item.localExpansion && !['kings','new-year'].includes(item.kind)) ||
    (['kings','new-year'].includes(item.kind) && landingIndexable(item,upcomingEvents(allEvents,item,today)))).map(item => '<a' + (item.key === page.key ? ' aria-current="page"' : '') +
    ' href="' + escapeHtml(item.path) + '">' + escapeHtml(item.key==='gran-canaria' ? 'Eventos en Gran Canaria' : item.key==='hoy' ? 'Eventos de hoy' : item.key==='fin-de-semana' ? 'Eventos este fin de semana' : item.key==='con-ninos' ? 'Planes con niños' : item.key==='gratis' ? 'Planes gratis' : item.place) + '</a>').join('');
  const localNavItems=page.key==='gran-canaria'?'':SEO_PAGES.filter(item=>item.localExpansion&&item.key!==page.key&&landingIndexable(item,upcomingEvents(allEvents,item,today))).map(item=>'<a href="'+escapeHtml(item.path)+'">'+escapeHtml(item.place)+'</a>').join('');
  const localNav=localNavItems?'<details class="towns-wrap"><summary>Más agendas municipales</summary><nav aria-label="Otras agendas municipales" class="towns">'+localNavItems+'</nav></details>':'';
  const schema = JSON.stringify([
    {
      '@context':'https://schema.org', '@type':'CollectionPage', '@id':canonical + '#page',
      name:pageHeading, description:pageDescription, url:canonical, inLanguage:'es-ES',
      isPartOf:{ '@type':'WebSite', name:'D’Parranda', url:SITE },
      ...((page.municipality || ['gran-canaria','telde'].includes(page.key) || ['mall','christmas-markets','kings','new-year','today','weekend','kids','free'].includes(page.kind)) && indexable ? {mainEntity:{
        '@type':'ItemList',numberOfItems:limited.length,
        itemListElement:limited.map((event,i) => ({
          '@type':'ListItem',position:i+1,name:String(event.title),
          url:SITE+'/evento/'+encodeURIComponent(String(event.id))
        }))
      }} : {})
    },
    {
      '@context':'https://schema.org', '@type':'BreadcrumbList',
      itemListElement: [
        { '@type':'ListItem', position:1, name:'Inicio', item:SITE + '/' },
        { '@type':'ListItem', position:2, name:page.place, item:canonical }
      ]
    }
  ]).replace(/</g, '\\u003c');
  const empty = '<div class="empty"><h2>Próximamente más planes</h2><p>Ahora mismo no hay suficientes actividades confirmadas para esta selección. Consulta la portada para descubrir otros planes de Gran Canaria.</p><a href="/">Explorar todos los planes →</a></div>';
  const sponsor = page.kind === 'christmas' ? christmasSponsor(opts.sponsor) : '';
  const cards = localAgenda || dateAgendaKind || audienceKind || seasonKind ? '' : limited.map((event,i) => (i===3 ? sponsor : '') + eventCard(event, today)).join('') +
    (limited.length<4 ? sponsor : '');
  const countContext = page.kind === 'today' ? ' con fecha de hoy' :
    page.kind === 'weekend' ? ' con sesión para este fin de semana' :
    page.kind === 'kids' ? ' identificados como familiares o infantiles' :
    page.kind === 'free' ? ' confirmados como gratuitos' :
    page.kind === 'christmas' ? ' relacionados con Navidad' :
     page.kind === 'mall' ? ' en este centro comercial' : ' con fecha actual o futura';
  const mallLinks = ['christmas','christmas-markets','mall','kings'].includes(page.kind) && Array.isArray(opts.mallLinks)
    ? opts.mallLinks.filter(link => link.href!==page.path && /^\/centros-comerciales\/[a-z0-9-]+$/.test(link.href || ''))
      .map(link => '<a href="'+escapeHtml(link.href)+'">'+escapeHtml(link.title)+'</a>').join('') : '';
  const mallNav = mallLinks ? '<section class="towns-wrap"><p class="towns-title">Navidad en centros comerciales</p><nav class="towns" aria-label="Programaciones de centros comerciales">'+mallLinks+'</nav></section>' : '';
  const eventIds=new Set(events.map(e=>Number(e.id)));
  const priorityLinks=Array.isArray(opts.priorityLinks)?opts.priorityLinks.filter(link=>
    Number.isSafeInteger(link?.id)&&eventIds.has(link.id)&&
    link.href==='/evento/'+link.id&&String(link.title||'').trim().length>=5)
    .slice(0,14):[];
  const priorityNav=priorityLinks.length?
    '<section class="verified-upcoming" aria-labelledby="verified-heading">'+
    '<h2 id="verified-heading">Próximos eventos con información completa</h2>'+
    '<p>Accede directamente a sus fechas, lugares y fuentes oficiales.</p>'+
    '<ul>'+priorityLinks.map(link=>
      '<li><a href="'+escapeHtml(link.href)+'"><strong>'+escapeHtml(link.title)+'</strong>'+
      '<span>'+escapeHtml(link.date)+' · '+escapeHtml(link.venue)+'</span></a></li>').join('')+
    '</ul></section>':'';
  const summary = page.kind==='christmas-markets' && displayEvents.length
    ? '<p class="result-count">'+displayEvents.length+' mercadillos y ferias documentados · '+events.length+' fichas de fechas o jornadas publicadas</p>'
    : events.length ? '<p class="result-count">' + events.length + ' ' + (events.length === 1 ? 'plan publicado' : 'planes publicados') + countContext + (events.length > limited.length ? ' · Mostrando los ' + limited.length + ' más próximos' : '') + '</p>'
    : '';
  // A compact text calendar gives visitors the key dates without scrolling
  // through every poster. Every row points to an existing, verified record.
  const marketCalendar = page.kind==='christmas-markets' && displayEvents.length
    ? '<section class="verified-upcoming" aria-labelledby="market-calendar-heading"><h2 id="market-calendar-heading">Mercadillos de Navidad por municipio: fechas y horarios</h2><p>Consulta los mercados abiertos o próximos. Indicamos el acceso gratuito solo si está confirmado y los horarios que constan en la ficha; los mercados de varios días pueden tener horarios especiales.</p><ul>'+
      displayEvents.map(event=>{
        const labels=event.marketSessions.map(s=>{
          const label=eventDateLabel(s,today);
          const endTime=/T(\d{2}:\d{2})/.exec(String(s.end||''));
          return endTime&&isoDay(s.end)===isoDay(s.start)&&/T\d{2}:\d{2}/.test(s.start)&&!label.includes('Dos sesiones:')?label+'–'+endTime[1]:label;
        }).join(' · ');
        const free=event.marketSessions.every(s=>s.free===true||s.free===1)?' · Entrada gratuita confirmada':' · Consulta las condiciones de acceso';
        return '<li><a href="/evento/'+encodeURIComponent(String(event.id))+'"><strong>'+escapeHtml(event.municipality)+' — '+escapeHtml(event.title)+'</strong><span>'+escapeHtml(labels)+' · '+escapeHtml(event.venue||'Consulta el recinto')+escapeHtml(free)+'</span></a>'+
          (safeUrl(event.source_url)?'<a href="'+escapeHtml(safeUrl(event.source_url))+'" target="_blank" rel="noopener noreferrer">Fuente del organizador</a>':'')+'</li>';
      }).join('')+'</ul><p><a href="#agenda">Ver horarios y detalles de cada mercado ↓</a></p></section>' : '';
  const mallFeatured = page.kind==='mall' && Array.isArray(page.featuredIds) && safeUrl(page.programmeUrl)
    ? '<section class="verified-upcoming" aria-labelledby="mall-featured-heading"><h2 id="mall-featured-heading">Actividades destacadas y cómo llegar</h2>'+
      (page.programmeNotice?'<p><strong>'+escapeHtml(page.programmeNotice)+'</strong></p>':'')+
      '<ul>'+page.featuredIds.map(id=>events.find(e=>e.id===id)).filter(Boolean).map(e=>
        '<li><a href="/evento/'+encodeURIComponent(String(e.id))+'"><strong>'+escapeHtml(e.title)+'</strong><span>'+escapeHtml(eventDateLabel(e,today))+
        (normalizePlace(e.title).includes('pista de hielo sintetico')?' · Horario anunciado: 12:00–20:00':'')+'</span></a></li>').join('')+
      '</ul><p>'+escapeHtml(page.visitInfo)+'</p><p><a href="'+escapeHtml(safeUrl(page.programmeUrl))+'" target="_blank" rel="noopener noreferrer">Programa actualizado del centro</a></p></section>' : '';
  const mallHighlights = page.kind==='mall' && Array.isArray(page.programmeHighlights) && page.programmeHighlights.length && safeUrl(page.programmeUrl)
    ? '<section class="verified-upcoming" aria-labelledby="mall-highlights-heading"><h2 id="mall-highlights-heading">Horarios, fechas y precios de Navidad</h2><p>Resumen del programa oficial. Las actividades de varios días pueden tener cierres o cambios de horario.</p><ul>'+
      page.programmeHighlights.filter(item=>safeUrl(item.source)).map(item=>
        '<li><strong>'+escapeHtml(item.label)+'</strong><span>'+escapeHtml(item.details)+'</span> <a href="'+escapeHtml(safeUrl(item.source))+'" target="_blank" rel="noopener noreferrer">Ver información oficial</a></li>').join('')+
      '</ul><p><a href="'+escapeHtml(safeUrl(page.programmeUrl))+'" target="_blank" rel="noopener noreferrer">Ver programación completa de Las Arenas</a></p></section>' : '';
  const quickCalendar = ['christmas','mall'].includes(page.kind) && displayEvents.length
    ? '<section class="verified-upcoming" aria-labelledby="quick-calendar-heading"><h2 id="quick-calendar-heading">Fechas y lugares de los próximos planes</h2><p>Consulta las próximas citas del calendario. Para horarios de apertura, sesiones y reservas, revisa cada ficha.</p><ul>'+
      displayEvents.slice(0,10).map(event=>{
        const labels=event.marketSessions?event.marketSessions.map(s=>eventDateLabel(s,today)).join(' · '):eventDateLabel(event,today);
        return '<li><a href="/evento/'+encodeURIComponent(String(event.id))+'"><strong>'+escapeHtml(event.title)+'</strong><span>'+escapeHtml(labels)+' · '+escapeHtml(event.venue)+' · '+escapeHtml(event.municipality)+'</span></a></li>';
      }).join('')+'</ul><p><a href="#agenda">Ver toda la programación ↓</a></p></section>' : '';
  const html = [
    '<!doctype html><html lang="es"><head><meta charset="utf-8">',
    '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">',
    '<title>', escapeHtml(pageTitle), '</title>',
    '<meta name="description" content="', escapeHtml(pageDescription), '">',
    '<meta name="robots" content="', indexable ? 'index,follow,max-image-preview:large' : 'noindex,follow', '">',
    '<link rel="canonical" href="', escapeHtml(canonical), '">',
    '<meta property="og:type" content="website"><meta property="og:title" content="', escapeHtml(pageTitle), '">',
    '<meta property="og:description" content="', escapeHtml(pageDescription), '">',
    '<meta property="og:url" content="', escapeHtml(canonical), '">',
    '<meta name="theme-color" content="#10364D">',
    '<link rel="icon" href="/favicon.png" type="image/png">',
    '<link rel="manifest" href="/manifest.webmanifest">',
    '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&amp;family=Outfit:wght@400;600;700;800;900&amp;display=swap" media="print" onload="this.media=\'all\'">',
    '<script type="application/ld+json">', schema, '</script>',
    '<link rel="stylesheet" href="/brand/seo-local.css?v=4">',
    '</head><body>',
    '<header class="top"><div class="shell"><a class="logo" href="/" aria-label="D’Parranda, volver al inicio"><img src="/brand/dparranda-logo.svg?v=6" alt="D’Parranda" width="845" height="294"></a><div class="top-aside"><small>UNA ISLA. MIL PLANES.</small><a class="back" href="/">Todos los planes →</a></div></div></header>',
    '<section class="hero shell"><div class="shell"><div class="kicker">D’PARRANDA · GRAN CANARIA</div><h1>', escapeHtml(pageHeading), '</h1><p>', escapeHtml(heroIntro), '</p></div></section>',
    '<main class="shell"><section class="towns-wrap"><p class="towns-title">Explora otros planes</p><nav aria-label="Explorar planes por municipio, fecha o tipo" class="towns">', pageLinks, '</nav></section>', localNav, islandGuide, localAgenda?.guide || dateAgenda?.guide || audienceAgenda?.guide || seasonAgenda?.guide || '', mallNav, marketCalendar, mallFeatured, mallHighlights, quickCalendar,
    '<section class="agenda" id="agenda" aria-labelledby="agenda-title"><div class="agenda-head"><p class="agenda-eyebrow">La isla no para</p><h2 id="agenda-title">', escapeHtml(agendaHeading), '</h2>', summary, '</div>',
    localAgenda ? localAgenda.sections : dateAgenda ? dateAgenda.sections : audienceAgenda ? audienceAgenda.sections : seasonAgenda ? seasonAgenda.sections : '<div class="cards">'+cards+'</div>', page.kind ? (events.length ? '' : empty) : (indexable ? '' : empty), '</section>',
    page.key === 'telde' ? teldelandiaProgram(today) : '',
    '<section class="editorial" aria-labelledby="about-local"><h2 id="about-local">', escapeHtml(page.key==='gran-canaria' ? 'Organiza tu próximo plan en Gran Canaria' : dateAgendaKind || audienceKind ? 'Cómo se seleccionan las citas de la agenda' : page.kind ? page.heading : 'Descubre qué hacer en ' + page.place), '</h2><p>', escapeHtml(page.editorial), '</p></section>', priorityNav, '</main>',
    '<footer class="foot"><div class="shell"><strong>D’Parranda</strong> · Descubre qué hacer cuando tienes tiempo libre. ',
    '<a href="/">Volver al buscador, mapa y favoritos</a><p>Fechas y horarios sujetos a cambios. Consulta la fuente de cada evento antes de asistir.</p></div></footer>',
    '<script defer src="/posters/manifest.js"></script><script defer src="/posters/remote-manifest.js"></script>',
    '<script>document.addEventListener("DOMContentLoaded",function(){',
    'document.querySelectorAll("img[data-poster-source]").forEach(function(img){',
    'img.addEventListener("error",function(){img.remove()},{once:true});',
    'if(img.complete&&img.naturalWidth===0){img.remove();return;}',
    'var source=img.getAttribute("data-poster-source");',
    'var record=window.DParrandaPosterThumbs?.[source]||window.DParrandaExtraPosterThumbs?.[source];',
    'if(record&&typeof record==="object"&&/^\\/posters\\/(?:r-)?[a-f0-9]{24}-320\\.webp$/.test(record.thumb)){',
    'img.src=record.thumb;',
    'if(/^\\/posters\\/(?:r-)?[a-f0-9]{24}-480\\.webp$/.test(record.retina))img.srcset=record.thumb+" 320w, "+record.retina+" 480w";',
    'img.sizes="(max-width:620px) 145px, (max-width:860px) 44vw, 370px";',
    '}',
    '});});</script>',
    ...(sponsor ? ['<script>document.querySelectorAll("[data-sponsored-click]").forEach(function(el){el.addEventListener("click",function(){var body=JSON.stringify({id:"arimar-fundador"});try{if(navigator.sendBeacon&&navigator.sendBeacon("/api/ads?op=click",new Blob([body],{type:"application/json"})))return;}catch(e){}fetch("/api/ads?op=click",{method:"POST",headers:{"Content-Type":"application/json"},body:body,keepalive:true,credentials:"same-origin"}).catch(function(){});});});</script>'] : []),
    '</body></html>'
  ].join('');
  return { html, indexable, total: events.length, displayed: limited.length };
}
