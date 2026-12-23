import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import { SEO_PAGES, pageForKey, upcomingEvents, renderLanding, normalizePlace, officialPosterUrl, renderIntentSitemap } from '../lib/seo-pages.js';

const sample = [
  {id: 11, title:'Teatro de invierno', start:'2026-11-24T19:00:00', municipality:'Agüimes', venue:'Teatro Cruce de Culturas', category:'cultura', source_url:'https://example.org/11'},
  {id: 12, title:'Concierto del viernes', start:'2026-11-27T20:00:00', municipality:'Agüimes', venue:'Sala local', category:'musica', image_status:'verified'},
  {id: 13, title:'Feria de artesanía', start:'2026-11-30', municipality:'Agüimes', venue:'Plaza principal', category:'ocio'},
  {id: 14, title:'Evento de Telde', start:'2026-11-29', municipality:'Telde', venue:'Teatro', category:'cultura'},
  {id: 15, title:'Pasado', start:'2026-11-01', end:'2026-11-02', municipality:'Agüimes', venue:'Teatro', category:'cultura'},
  {id: 16, title:'Oculto en otro lugar', start:'2026-11-30', municipality:'Ingenio', venue:'Teatro', category:'cultura'}
];

test('pilot routes have unique, readable paths', () => {
  assert.equal(SEO_PAGES.length, 22);
  assert.equal(new Set(SEO_PAGES.map(p => p.path)).size, 22);
  assert.equal(pageForKey('unknown'), null);
  assert.equal(normalizePlace('Agüimes'), 'aguimes');
});

test('municipal pages only include upcoming events from that municipality', () => {
  const page = pageForKey('aguimes');
  const selected = upcomingEvents(sample, page, '2026-11-21');
  assert.deepEqual(selected.map(e => e.id), [11,12,13]);
});

test('future sessions appear before long-running activities', () => {
  const page = pageForKey('ingenio');
  const events = [
    {id:31, title:'Exposición iniciada', start:'2026-09-01', end:'2026-12-01', municipality:'Ingenio'},
    {id:32, title:'Concierto próximo', start:'2026-11-23T20:00:00', municipality:'Ingenio'},
    {id:33, title:'Teatro próximo', start:'2026-11-26T20:00:00', municipality:'Ingenio'}
  ];
  assert.deepEqual(upcomingEvents(events, page, '2026-11-21').map(e=>e.id), [32,33,31]);
  const html = renderLanding(page, events, {today:'2026-11-21'}).html;
  assert.match(html, /En curso · Hasta el/);
});

test('island page aggregates upcoming events across municipalities', () => {
  const page = pageForKey('gran-canaria');
  const selected = upcomingEvents(sample, page, '2026-11-21');
  assert.equal(selected.length, 5);
});

test('HTML renders server-side cards, canonical, and structured collection metadata', () => {
  const p = pageForKey('aguimes');
  const result = renderLanding(p, sample, {today:'2026-11-21'});
  assert.equal(result.indexable, true);
  assert.equal(result.total, 3);
  assert.match(result.html, /<title>Qué hacer en Agüimes y Arinaga/);
  assert.match(result.html, /<meta name="robots" content="index,follow/);
  assert.match(result.html, /https:\/\/dparranda\.es\/que-hacer-en-aguimes/);
  assert.match(result.html, /Teatro de invierno/);
  assert.match(result.html, /\/evento\/11/);
  assert.match(result.html, /"@type":"CollectionPage"/);
});

test('low-content pages stay noindex, with accurate navigation', () => {
  const result = renderLanding(pageForKey('telde'), sample, {today:'2026-11-21'});
  assert.equal(result.total, 1);
  assert.equal(result.indexable, false);
  assert.match(result.html, /<meta name="robots" content="noindex,follow"/);
  assert.match(result.html, /Próximamente más planes/);
});

test('unsafe titles and URLs cannot inject markup or script navigation', () => {
  const malicious = [
    {id: 50, title:'<img src=x onerror=alert(1)>', municipality:'Ingenio', start:'2026-12-01', source_url:'javascript:alert(1)'},
    {id: 51, title:'Evento real', municipality:'Ingenio', start:'2026-12-02'},
    {id: 52, title:'Evento real 2', municipality:'Ingenio', start:'2026-12-03'}
  ];
  const html = renderLanding(pageForKey('ingenio'), malicious, {today:'2026-11-21'}).html;
  assert.doesNotMatch(html, /<img src=x onerror/);
  assert.match(html, /&lt;img src=x/);
  assert.doesNotMatch(html, /href="javascript:/);
});

test('official poster status and trusted host are respected', () => {
  const official = { image_status:'official_remote', image_url:'https://www.eventosgrancanaria.com/controlpanel/files/gridfs/6aabf7f0013a6268e079c63c' };
  assert.equal(officialPosterUrl(official), official.image_url);
  assert.equal(officialPosterUrl({...official, image_status:'verified'}), '');
  assert.equal(officialPosterUrl({...official, image_url:'https://evil.example/image.png'}), '');
  assert.equal(officialPosterUrl({...official, image_url:'javascript:alert(1)'}), '');
});

test('brand design and posters render; editorial follows the event cards', () => {
  const p = pageForKey('aguimes');
  const source='https://www.eventosgrancanaria.com/controlpanel/files/gridfs/6aabf7f0013a6268e079c63c';
  const event={id:19, title:'Teatro local', start:'2026-11-26', municipality:'Agüimes', venue:'Teatro', image_status:'official_remote', image_url:source};
  const html=renderLanding(p,[event, {...event,id:20}, {...event,id:21}],{today:'2026-11-21'}).html;
  assert.match(html, /brand\/dparranda-logo\.svg/);
  assert.match(html, /brand\/seo-local\.css/);
  assert.match(html, /data-poster-source="https:\/\/www\.eventosgrancanaria\.com/);
  assert.match(html, /posters\/manifest\.js/);
  assert.ok(html.indexOf('<div class="cards">') < html.indexOf('<section class="editorial"'));
  assert.ok(html.indexOf('<section class="editorial"') < html.indexOf('</main>'));
  const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]);
  assert.ok(scripts.length > 0);
  for(const code of scripts) assert.doesNotThrow(()=>new Function(code));
});

test('evergreen island hub uses real counts, contextual links and distinct crawlable event list',()=>{
  const results=[
    {id:71,title:'Actividad infantil',start:'2026-12-18T17:00:00',municipality:'Agüimes',category:'familia',venue:'Teatro de Agüimes',free:1,details:'Actividad infantil en familia'},
    {id:72,title:'Concierto de tarde',start:'2026-12-19T19:00:00',municipality:'Mogán',category:'musica',venue:'Auditorio'},
    {id:73,title:'Exposición cultural',start:'2026-12-20T10:00:00',municipality:'Telde',category:'cultura',venue:'Museo'},
    {id:74,title:'Exposición en curso',start:'2026-12-01',end:'2026-12-24',municipality:'Mogán',category:'cultura',venue:'Museo'},
    {id:75,title:'Otro concierto',start:'2027-01-03T19:00:00',municipality:'Mogán',category:'musica',venue:'Auditorio'},
    {id:76,title:'Evento caducado',start:'2026-12-17',municipality:'Agaete'},
    {id:77,title:'Publicidad',start:'2026-12-18',municipality:'Agaete',paid_promotion:true}
  ];
  const result=renderLanding(pageForKey('gran-canaria'),results,{today:'2026-12-18'});
  assert.equal(result.total,5);
  assert.equal(result.indexable,true);
  assert.match(result.html,/<title>Eventos en Gran Canaria \| Agenda de ocio y planes/);
  assert.match(result.html,/<h1>Eventos en Gran Canaria: qué hacer y cuándo<\/h1>/);
  assert.match(result.html,/5 citas con fecha actual o futura · 3 municipios con citas/);
  assert.match(result.html,/Eventos de hoy · 1 cita/);
  assert.match(result.html,/Este fin de semana · 3 citas/);
  assert.match(result.html,/Planes con niños · 1 cita/);
  assert.match(result.html,/Planes gratis · 1 cita/);
  assert.match(result.html,/href="\/#agenda=1&amp;municipio=Mog%C3%A1n">Mogán <small>\(3 citas\)/);
  assert.match(result.html,/href="\/#agenda=1&amp;categoria=musica">Conciertos y música <small>\(2 citas\)/);
  assert.match(result.html,/Próximos 7 días: 3 citas con sesión fechada/);
  assert.match(result.html,/href="\/#agenda=1">Abrir toda la agenda con filtros/);
  assert.match(result.html,/canonical" href="https:\/\/dparranda.es\/que-hacer-en-gran-canaria"/);
  assert.match(result.html,/"@type":"ItemList","numberOfItems":5/);
  assert.doesNotMatch(result.html,/Evento caducado|>Publicidad<|municipio=Agaete/);
  assert.doesNotMatch(renderLanding(pageForKey('aguimes'),results,{today:'2026-12-18'}).html,/island-guide-heading/);
});

test('island agenda fragments validate filters and open the existing PWA without new indexable routes',()=>{
  const html=readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
  const read=html.match(/function readAgendaLink\(hash, places, categories\) \{[\s\S]*?\n\}/)?.[0];
  assert.ok(read);
  const fn=runInNewContext(read+';readAgendaLink',{URLSearchParams});
  const places={'Mogán':[1,2],'Telde':[3,4]};
  const cats=[['all'],['musica'],['familia']];
  const parsed=hash=>JSON.parse(JSON.stringify(fn(hash,places,cats)));
  assert.equal(fn('#otra-seccion',places,cats),null);
  assert.deepEqual(parsed('#agenda=1&municipio=Mog%C3%A1n'),{municipality:'Mogán',category:'',when:'all'});
  assert.deepEqual(parsed('#agenda=1&categoria=musica&cuando=week'),{municipality:'',category:'musica',when:'week'});
  assert.deepEqual(parsed('#agenda=1&municipio=__proto__&categoria=arbitrary&cuando=bogus'),{municipality:'',category:'',when:'all'});
  assert.match(html,/const agendaLink=readAgendaLink\(location.hash,PLACES,CATS\);/);
  assert.match(html,/state\.island='Gran Canaria';state\.when=agendaLink\.when;/);
  assert.match(html,/state\.categories=new Set\(agendaLink\.category\?\[agendaLink\.category\]:\[\]\)/);
  assert.match(html,/state\.municipality=agendaLink\.municipality/);
  assert.match(html,/<link rel="canonical" href="https:\/\/dparranda.es\/">/);
});

test('new municipal routes have unique self-canonicals, quality-gated sitemap and complete agenda',()=>{
  const newPages=SEO_PAGES.filter(p=>p.localExpansion);
  assert.equal(newPages.length,9);
  const routes=JSON.parse(readFileSync(new URL('../vercel.json',import.meta.url),'utf8')).rewrites;
  const details='Concierto cultural con programa publicado por la organización. Consulte las condiciones de acceso y el horario para acudir a este recinto municipal.';
  for(const p of newPages){
    const events=Array.from({length:12},(_,i)=>({id:100+i,title:'Evento local número '+i,municipality:p.municipality,start:'2026-12-24T18:00:00',venue:'Auditorio municipal de '+p.municipality,source_url:'https://example.org/programa',details,category:'cultura',free:i===1?1:null}));
    const others=[{...events[0],id:777,municipality:'Agaete',title:'Otro municipio'}];
    assert.ok(routes.some(r=>r.source===p.path&&r.destination==='/api/catalog?page='+p.key));
    const r=renderLanding(p,[...events,...others],{today:'2026-12-23'});
    assert.equal(r.total,12);
    assert.equal(r.displayed,12);
    assert.ok(r.indexable);
    assert.ok(r.html.includes('canonical" href="https://dparranda.es'+p.path+'"'));
    assert.match(r.html,/"@type":"ItemList","numberOfItems":12/);
    assert.match(r.html,/Más eventos en/);
    for(const e of events)assert.ok(r.html.includes('href="/evento/'+e.id+'"'));
    assert.doesNotMatch(r.html,/href="\/evento\/777"/);
    assert.match(r.html,/Entrada gratuita confirmada/);
    const xml=renderIntentSitemap(events,'2026-12-23');
    assert.ok(xml.includes('https://dparranda.es'+p.path+'</loc>'));
    const clones=events.map(e=>({...e,title:'Misma actividad'}));
    assert.equal(renderLanding(p,clones,{today:'2026-12-23'}).indexable,false);
    assert.ok(!renderIntentSitemap(clones,'2026-12-23').includes(p.path+'</loc>'));
    const expired=renderLanding(p,events,{today:'2026-12-25'});
    assert.equal(expired.indexable,false);
    assert.ok(!renderIntentSitemap(events,'2026-12-25').includes(p.path+'</loc>'));
    assert.ok(!renderIntentSitemap(events.map(e=>({...e,details:'Consulta la fuente oficial'})),'2026-12-23').includes(p.path+'</loc>'));
  }
});
