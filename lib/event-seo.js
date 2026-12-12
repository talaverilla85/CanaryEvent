import { SITE, escapeHtml, officialPosterUrl, canaryToday } from './seo-pages.js';
import { browserPosterUrl } from './official-poster.js';
import { eventOptionalFacts, optionalEventSchema } from './event-schema.js';

const LOW_VALUE=/^(?:actividad en |actividad publicada|información básica facilitada|periodo de actividad|consulta la fuente |información del evento|evento publicado |fecha y hora extraídas)/i;
const DATE_TIME=/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?$/;
const DATE=/^\d{4}-\d{2}-\d{2}$/;
const CAT={musica:'Música',cultura:'Cultura',familia:'Familia',gastronomia:'Gastronomía',deporte:'Deporte',naturaleza:'Naturaleza',ocio:'Ocio',otros:'Otros'};
export function parseEventId(raw){
 if(typeof raw!=='string'||!/^-?[1-9]\d{0,15}$/.test(raw))return null;
 const id=Number(raw);return Number.isSafeInteger(id)&&id!==0?id:null;
}
export function eventUrl(event){const id=typeof event==='object'?event?.id:event;return Number.isSafeInteger(id)?SITE+'/evento/'+String(id):null}
const day=value=>String(value||'').slice(0,10);
export function eventExpired(event,today=canaryToday()){
 const final=day(event?.end)||day(event?.start);
 // No date is a quality gap, not proof that an event has expired.
 return DATE.test(final) && final<today;
}
export function eventPageRemoved(event,active=true,today=canaryToday()){
 return !active || eventExpired(event,today);
}
// Exact reviewed public municipal events. The venue name is confirmed by the
// organizer even where our map coordinates are only at municipality level.
// This exception permits ordinary search indexing, not fabricated map pins,
// times, prices or eligibility for enhanced Event results.
const SEASONAL_LPA='https://www.lpacultura.com/news/vive-la-navidad-llenara-la-ciudad-de-musica-actividades-familiares-y-espectaculos-luminicos';
const SEASONAL_SANTA='https://www.santaluciagc.com/mas-de-medio-centenar-de-actividades-para-celebrar-que-santa-lucia-de-tirajana-es-el-hogar-de-la-navidad/';
const SEASONAL_GALDAR='https://www.galdar.es/galdar-vuelve-a-convertirse-en-ciudad-navidad-a-partir-del-27-de-noviembre/';
const reviewedSeasonal=[
 ['Fiesta de Nochevieja en Santa Catalina','2026-12-31T22:00:00','Las Palmas de Gran Canaria','Recinto de Santa Catalina',SEASONAL_LPA,'Nochevieja en Santa Catalina 2026: fiesta y horario','new-year'],
 ['Campanadas, fuegos artificiales y verbena de Fin de Año en Gáldar','2026-12-31T23:30:00','Gáldar','Plaza de Santiago',SEASONAL_GALDAR,'Nochevieja en Gáldar 2026: campanadas y verbena','new-year'],
 ['Preuvas de Nochevieja en Vecindario','2026-12-31','Santa Lucía de Tirajana','Plaza de Los Algodoneros',SEASONAL_SANTA,'Preuvas en Vecindario 2026: fecha y lugar','new-year'],
 ['Llegada de SSMM Reyes Magos de Oriente','2027-01-05T11:00:00','Las Palmas de Gran Canaria','Base Naval','https://www.lpacultura.com/events/2421-llegada-de-ssmm-reyes-magos-de-oriente','Llegada de los Reyes Magos a Las Palmas 2027: Base Naval','kings'],
 ['Gran Cabalgata SSMM Reyes Magos de Oriente','2027-01-05T16:30:00','Las Palmas de Gran Canaria','Calle Juan Rejón (salida)','https://www.lpacultura.com/events/2422-gran-cabalgata-ssmm-reyes-magos-de-oriente','Cabalgata de Reyes en Las Palmas 2027: horario y recorrido','kings'],
 ['Entrega de llaves a los Reyes Magos en Vecindario','2027-01-05','Santa Lucía de Tirajana','Plaza de San Rafael',SEASONAL_SANTA,'Reyes Magos en Vecindario 2027: entrega de llaves','kings']
];
export function reviewedSeasonalEvent(event){
 return reviewedSeasonal.find(row=>row[0]===event?.title&&row[1]===event.start&&row[2]===event.municipality&&row[3]===event.venue&&row[4]===event.source_url)||null;
}
export function eventIndexable(event,active=true,today=canaryToday()){
 // Dozens of daily workshop/ride sessions share an organiser programme and
 // a generated overview. Keep them discoverable in the seasonal collection,
 // but never produce near-duplicate standalone pages for Google.
 if(['Centro Comercial Las Arenas · Club Arenillo',
     'El Corte Inglés Mesa y López · Espectáculos de Navidad',
     'Centro Comercial Mogán Mall · Agenda de Navidad 2026'].includes(
     event?.source_name))return false;
 // Daily Three Kings time slots share one Alisios Christmas programme.
 // Keep those sessions in its centre landing page without indexing multiple
 // near-identical standalone pages. Distinct named concerts remain indexable.
 if(event?.source_name==='Centro Comercial Alisios · Programación oficial'&&
    /^Visita de los Reyes Magos · Navidad en Alisios$/.test(String(event?.title||'')))
   return false;
 const details=cleanEventDescription(event?.details);
 return !!(active && event && Number.isSafeInteger(event.id) && event.id>0 &&
  !event.paid_promotion && String(event.title||'').trim().length>=5 &&
  String(event.municipality||'').trim() && String(event.venue||'').trim() &&
  ((event.accuracy==='venue' && DATE_TIME.test(String(event.start||''))) || reviewedSeasonalEvent(event)) &&
  details.length>=145 && !LOW_VALUE.test(details) &&
  /^https:\/\//i.test(String(event.source_url||'')) && !eventExpired(event,today));
}
function externalUrl(value){
 try{const u=new URL(String(value||''));return u.protocol==='https:'?u.href:''}catch{return ''}
}
function clean(value){return String(value||'').replace(/<[^>]*>/g,'').replace(/\s+/g,' ').trim()}
export function cleanEventDescription(value){
 let text=String(value||'').replace(/\\[nt]/g,' ');
 text=text.replace(/<a\b[^>]*class=['"][^'"]*read-more[^'"]*['"][^>]*>[\s\S]*?<\/a>/gi,' ');
 text=text.replace(/<[^>]+>/g,' ').replace(/&nbsp;|&#160;/gi,' ')
   .replace(/&amp;/gi,'&').replace(/&quot;/gi,'"')
   .replace(/&#39;|&apos;/gi,"'").replace(/&lt;/gi,'<').replace(/&gt;/gi,'>');
 text=text.replace(/\s*(?:\.{3}|…)\s*(?:Leer m[aá]s)?\s*$/i,'');
 return text.replace(/\s+/g,' ').trim();
}
function isoCanary(value){
 if(!DATE_TIME.test(String(value||'')))return null;
 const fmt=new Intl.DateTimeFormat('en-US',{timeZone:'Atlantic/Canary',timeZoneName:'shortOffset'});
 const guessed=new Date(value.slice(0,16)+':00Z');
 const zone=fmt.formatToParts(guessed).find(p=>p.type==='timeZoneName')?.value||'GMT';
 const m=/GMT([+-])(\d{1,2})(?::(\d{2}))?/.exec(zone);
 const offset=m?m[1]+m[2].padStart(2,'0')+':'+(m[3]||'00'):'+00:00';
 return (value.length===16?value+':00':value)+offset;
}
function humanDate(value){
 const d=day(value);
 if(!DATE.test(d))return 'Fecha por confirmar';
 const label=new Intl.DateTimeFormat('es-ES',{timeZone:'UTC',weekday:'long',day:'numeric',month:'long',year:'numeric'}).format(new Date(d+'T12:00:00Z'));
 const t=/T(\d{2}):(\d{2})/.exec(String(value));
 return label+(t?' · '+t[1]+':'+t[2]+' h':' · Horario por confirmar');
}
export function renderEventPage(event,{active=true,today=canaryToday()}={}){
 const indexable=eventIndexable(event,active,today);
 const expired=eventExpired(event,today);
 const available=active&&!expired;
 const url=eventUrl(event);if(!url)throw Error('Invalid event ID');
 const title=clean(event.title)||'Evento';
 const municipality=clean(event.municipality)||'Gran Canaria';
 const venue=clean(event.venue)||'Lugar por confirmar';
 const details=cleanEventDescription(event.details);
 const category=CAT[event.category]||'Planes';
 const source=externalUrl(event.source_url);
 const image=officialPosterUrl(event);
 const displayImage=browserPosterUrl(event,image);
 const excerpt=(details.length>30?details:title+' en '+municipality+'. Consulta la fecha y los detalles del evento en D’Parranda.').slice(0,160);
 const seasonal=reviewedSeasonalEvent(event);
 const seoTitle=seasonal ? seasonal[5]+' | D’Parranda' : title+' en '+municipality+' | D’Parranda';
 const related=seasonal ? (seasonal[6]==='kings'?
   '<p><a href="/reyes-magos-gran-canaria">Ver agenda de Reyes Magos en Gran Canaria →</a></p>':
   '<p><a href="/nochevieja-gran-canaria">Ver agenda de Nochevieja en Gran Canaria →</a></p>') : '';
 const status=!active?'Ya no figura en la agenda actual':expired?'Este evento ya ha terminado':'Próximo plan en Gran Canaria';
 const facts=eventOptionalFacts(event);
 const jsonld=indexable&&!facts.restricted&&event.accuracy==='venue'&&DATE_TIME.test(String(event.start||''))?JSON.stringify({
  '@context':'https://schema.org','@type':'Event','@id':url+'#event',
  name:title,url,description:details,startDate:isoCanary(event.start),
  eventStatus:'https://schema.org/EventScheduled',
  eventAttendanceMode:'https://schema.org/OfflineEventAttendanceMode',
  location:{'@type':'Place',name:venue,address:{'@type':'PostalAddress',addressLocality:municipality,addressRegion:'Las Palmas',addressCountry:'ES'}},
  ...(image?{image:[image]}:{}),
  ...optionalEventSchema(facts,isoCanary)
 }).replace(/</g,'\\u003c').replace(/&/g,'\\u0026'):null;
 const cover='<div class="event-poster"><div class="cover-fallback" aria-hidden="true">'
  +'<span class="cover-top">D’PARRANDA · GRAN CANARIA</span><strong class="cover-name">'+escapeHtml(title)+'</strong><span class="cover-bottom">'+escapeHtml(category)+' · '+escapeHtml(municipality)+'</span></div>'
  +(displayImage?'<img src="'+escapeHtml(displayImage)+'" data-poster-source="'+escapeHtml(image)+'" alt="'+escapeHtml(event.image_alt||('Cartel del evento: '+title))+'" loading="lazy" decoding="async" referrerpolicy="strict-origin-when-cross-origin">':'')+'</div>';
 const html=[
  '<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
  '<title>',escapeHtml(seoTitle),'</title>',
  '<meta name="description" content="',escapeHtml(excerpt),'">',
  '<meta name="robots" content="',indexable?'index,follow,max-image-preview:large':'noindex,follow','">',
  '<link rel="canonical" href="',escapeHtml(url),'">',
  '<meta property="og:type" content="website"><meta property="og:title" content="',escapeHtml(title),'">',
  '<meta property="og:description" content="',escapeHtml(excerpt),'">',
  '<meta property="og:url" content="',escapeHtml(url),'">',
  ...(image?['<meta property="og:image" content="',escapeHtml(image),'">']:[]),
  '<meta name="theme-color" content="#10364D">',
  '<link rel="icon" href="/favicon.png" type="image/png"><link rel="manifest" href="/manifest.webmanifest">',
  '<link rel="stylesheet" href="/brand/seo-local.css?v=1"><link rel="stylesheet" href="/brand/seo-event.css?v=1">',
  ...(jsonld?['<script type="application/ld+json">',jsonld,'</script>']:[]),
  '</head><body>',
  '<header class="top"><div class="shell"><a class="logo" href="/" aria-label="D’Parranda - inicio"><img src="/brand/dparranda-logo.svg?v=6" width="845" height="294" alt="D’Parranda"></a><div class="top-aside"><small>UNA ISLA. MIL PLANES.</small><a class="back" href="/">Todos los planes →</a></div></div></header>',
  '<main class="shell"><section class="hero event-hero"><div class="shell"><div class="kicker">',escapeHtml(status.toUpperCase()),'</div><h1>',escapeHtml(title),'</h1><p>',escapeHtml(category),' · ',escapeHtml(municipality),'</p></div></section>',
  '<section class="event-layout">',cover,'<div class="event-info-panel"><span class="event-label">CUÁNDO</span><p class="event-fact">',escapeHtml(humanDate(event.start)),'</p>',
  ...(facts.sessions.length>1?['<span class="event-label">FUNCIONES DEL DÍA</span><p class="event-fact">',escapeHtml(facts.sessions.join(' · ')+' h'),'</p>']:[]),
  ...(facts.end?['<span class="event-label">',facts.endEstimated?'FINALIZACIÓN PREVISTA':'FINALIZACIÓN',facts.sessions.length>1?' (FUNCIÓN INDICADA)':'','</span><p class="event-fact">',escapeHtml(humanDate(facts.end)),'</p>']:[]),
  ...(facts.organizer.length?['<span class="event-label">ORGANIZA</span><p class="event-fact">',facts.organizer.map(x=>escapeHtml(x.name)).join(' · '),'</p>']:[]),
  ...(facts.performer.length?['<span class="event-label">ACTÚAN</span><p class="event-fact">',facts.performer.map(x=>escapeHtml(x.name)).join(' · '),'</p>']:[]),
  ...(facts.label?['<span class="event-label">PRECIO</span><p class="event-fact">',escapeHtml(facts.label),'</p>']:[]),
  '<span class="event-label">DÓNDE</span><p class="event-fact">',escapeHtml(venue),'<small> · ',escapeHtml(municipality), event.accuracy==='venue'?'':seasonal?' · Recinto anunciado; punto del mapa no verificado':' · Punto exacto sin verificar; consulta la fuente', '</small></p>',
  ...(available?[]:['<p class="event-ended">Este evento no está entre los planes próximos. Consulta nuestra agenda para descubrir otros.</p>']),
  '<div class="event-actions"><a class="event-main-link" href="',available?('/?evento='+encodeURIComponent(String(event.id))):'/que-hacer-en-gran-canaria','">',available?'Guardar, compartir o recordar':'Descubrir próximos planes','</a>',
  ...(facts.ticket?['<a class="event-source-link" href="',escapeHtml(facts.ticket),'" target="_blank" rel="noopener noreferrer">Entradas oficiales ↗</a>']:[]),
  ...(facts.evidence&&facts.evidence!==source&&facts.evidence!==facts.ticket?['<a class="event-source-link" href="',escapeHtml(facts.evidence),'" target="_blank" rel="noopener noreferrer">Programa oficial ↗</a>']:[]),
  ...(source?['<a class="event-source-link" href="',escapeHtml(source),'" target="_blank" rel="noopener noreferrer">Consultar la fuente ↗</a>']:[]),
  '</div><p class="event-hint">Abre las opciones de este evento para guardarlo, compartirlo o crear un recordatorio.</p></div></section>',
  '<section class="event-description"><h2>Sobre este plan</h2><p>',escapeHtml(details||'Información pendiente de ampliación. Consulta la fuente de la actividad para confirmar los detalles.'),'</p>',
  '<p class="event-credit">Fuente: ',escapeHtml(event.source_name||'Información del organizador'),'</p>',
  '</section>',
  '<section class="event-more"><h2>¿Buscas otro plan?</h2><p>Descubre actividades, conciertos y experiencias en Gran Canaria.</p><a href="/que-hacer-en-gran-canaria">Ver más planes de Gran Canaria →</a>',related,'</section></main>',
  '<footer class="foot"><div class="shell"><strong>D’Parranda</strong> · Disfruta de tus islas. <a href="/">Todos los planes</a></div></footer>',
  '<script defer src="/posters/manifest.js"></script><script defer src="/posters/remote-manifest.js"></script>',
  '<script>document.addEventListener("DOMContentLoaded",function(){var img=document.querySelector("img[data-poster-source]");if(!img)return;img.addEventListener("error",function(){img.remove()},{once:true});if(img.complete&&img.naturalWidth===0){img.remove();return;}var s=img.getAttribute("data-poster-source");var r=window.DParrandaPosterThumbs?.[s]||window.DParrandaExtraPosterThumbs?.[s];if(r&&typeof r==="object"&&/^\\/posters\\/(?:r-)?[a-f0-9]{24}-480\\.webp$/.test(r.retina))img.src=r.retina;});</script>',
  '</body></html>'
 ].join('');
 return {html,indexable,expired};
}

// Stable, contextual HTML links from already indexed agenda pages help Google
// discover the next genuine standalone event pages. This is not a request to
// force indexing; Google decides when and whether to crawl each destination.
export function priorityEventLinks(events,today=canaryToday(),max=14){
 const seen=new Set();
 const limit=Number.isSafeInteger(max)?Math.max(0,Math.min(max,30)):14;
 return (Array.isArray(events)?events:[])
  .filter(e=>eventIndexable(e,true,today)&&clean(e.title).length>=5)
  .sort((a,b)=>String(a.start).localeCompare(String(b.start))||a.id-b.id)
  .filter(e=>{
   const key=(String(e.title||'')+'|'+String(e.venue||'')).normalize('NFD')
     .replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/\s+/g,' ').trim();
   if(seen.has(key))return false;
   seen.add(key);return true;
  })
  .slice(0,limit)
  .map(e=>({id:e.id,href:'/evento/'+e.id,title:clean(e.title),
    date:humanDate(e.start),venue:clean(e.venue)}));
}

export function renderEventSitemap(events,today=canaryToday()){
 const urls=[...new Set(events.filter(e=>eventIndexable(e,true,today)).map(eventUrl))].sort();
 return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
  +urls.map(u=>'  <url><loc>'+escapeHtml(u)+'</loc></url>').join('\n')+'\n</urlset>\n';
}
