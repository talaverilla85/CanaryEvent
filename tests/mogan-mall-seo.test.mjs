import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import { officialPosterUrl, pageForKey, renderLanding } from '../lib/seo-pages.js';
import {renderEventPage} from '../lib/event-seo.js';
import {renderMallPage, mallPageForSlug, renderMallSitemap, isCancelledMoganSession} from '../lib/mall-seo.js';

const pdf='https://drive.google.com/file/d/1VxOoS5Y20SZCoFPqLlxEgPCHIkk9YT3v/view';
const image='https://drive.google.com/thumbnail?id=1VxOoS5Y20SZCoFPqLlxEgPCHIkk9YT3v&sz=w640';
const source='Centro Comercial Mogán Mall · Agenda de Navidad 2026';
const details='Actividad familiar anunciada en el programa oficial de Navidad de Mogan Mall en Puerto Rico de Gran Canaria. Fecha, hora y recinto verificados en el cartel oficial publicado por el centro. Consulta condiciones y cambios de horario en el documento original.';
const e=(id,title,start)=>({
  id,title:title+' · Navidad en Mogán Mall',start,
  municipality:'Mogán',venue:'Centro Comercial Mogán Mall',
  source_name:source,source_url:pdf,image_origin:pdf,
  image_url:image,image_status:'official_remote',
  image_alt:'Imagen oficial de la agenda navideña 2026 de Mogán Mall',
  details,category:'familia',accuracy:'municipality',free:null
});
const entries=[
  e(2010,'Jurassic Garden','2026-11-28T18:00:00'),
  e(2011,'Castillo hinchable con Don Sonrisas','2026-11-27T16:30:00'),
  e(2012,'Concierto The Royal Voice','2026-12-19T19:00:00'),
  e(2013,'Visita de Papá Noel','2026-12-23T17:30:00'),
];

test('Mogán Mall official PDF cover is strictly source-bound; no arbitrary Drive images',()=>{
  assert.equal(officialPosterUrl(entries[0]),image);
  assert.equal(officialPosterUrl({...entries[0],image_origin:'https://evil.example'}),'');
  assert.equal(officialPosterUrl({...entries[0],image_url:'https://drive.google.com/thumbnail?id=evil&sz=w640'}),'');
  assert.equal(officialPosterUrl({...entries[0],source_name:'Organizador falso'}),'');
  assert.equal(officialPosterUrl({...entries[0],image_status:'other'}),'');
});

test('Mogán Mall Christmas collection automatically qualifies and contains sources, images and structured list',()=>{
  const page=mallPageForSlug(entries,'mogan-mall','2026-11-24');
  assert.equal(page?.path,'/centros-comerciales/mogan-mall');
  assert.match(page?.heading||'',/Navidad en Centro Comercial Mogán Mall 2026–2027/);
  const result=renderMallPage('mogan-mall',entries,{today:'2026-11-24'});
  assert.equal(result.indexable,true);
  assert.equal(result.total,4);
  assert.match(result.html,/<h1>Navidad en Centro Comercial Mogán Mall 2026–2027<\/h1>/);
  assert.match(result.html,/src="https:\/\/drive.google.com\/thumbnail\?id=1VxOoS5Y20SZCoFPqLlxEgPCHIkk9YT3v&amp;sz=w640"/);
  assert.match(result.html,/Imagen oficial de la agenda navideña 2026 de Mogán Mall/);
  assert.match(result.html,/Fuente del evento/);
  assert.match(result.html,/"@type":"ItemList"/);
  assert.match(result.html,/https:\/\/drive.google.com\/file\/d\/1VxOoS5Y20SZCoFPqLlxEgPCHIkk9YT3v\/view/);
  assert.match(renderMallSitemap(entries,'2026-11-24'),/centros-comerciales\/mogan-mall/);
  assert.doesNotMatch(renderMallSitemap(entries,'2027-03-01'),/centros-comerciales\/mogan-mall/);
  assert.doesNotMatch(result.html,/drive\.google\.com\/file\/d\/.*?\/edit/);
});

test('individual event remains readable, credits the source and uses the official poster',()=>{
  const page=renderEventPage(entries[0],{today:'2026-11-24'});
  assert.match(page.html,/img src="https:\/\/drive.google.com\/thumbnail\?id=/);
  assert.match(page.html,/Consultar la fuente/);
  assert.match(page.html,/https:\/\/drive.google.com\/file\/d\/1VxOoS5Y20SZCoFPqLlxEgPCHIkk9YT3v\/view/);
});

test('front-end PWA recognizes exactly the Mogán Mall official PDF source and displays its poster',()=>{
  const html=readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
  assert.match(html,/moganAllowed/);
  assert.match(html,/url\.href===moganImage/);
  assert.match(html,/e\.image_origin===moganPdf/);
  assert.match(html,/e\.source_name==='Centro Comercial Mogán Mall · Agenda de Navidad 2026'/);
});

test('current Mogán Christmas highlights exclude the cancelled school show and preserve the other concert',()=>{
 const cancelled=e(2020,'Actuación musical del British School de Maspalomas','2026-12-20T18:00:00');
 const keep=e(2021,'Concierto familiar Gran Canaria Brass Connection','2026-12-20T19:00:00');
 const rink={...e(2022,'Pista de hielo sintético de Navidad','2026-12-22T12:00:00'),end:'2027-01-06T20:00:00'};
 const fountain=e(2023,'Show de la fuente especial de Navidad','2026-12-19T20:00:00');
 const kings=e(2024,'Gran visita de los Reyes Magos de Oriente','2027-01-04T17:30:00');
 assert.equal(isCancelledMoganSession(cancelled),true);
 assert.equal(isCancelledMoganSession({...cancelled,source_name:'Otro centro'}),false);
 assert.equal(isCancelledMoganSession({...cancelled,start:'2027-12-20T18:00:00'}),false);
 const result=renderMallPage('mogan-mall',[...entries,cancelled,keep,rink,fountain,kings],{today:'2026-12-18'});
 assert.match(result.html,/Actividades destacadas y cómo llegar/);
 assert.match(result.html,/12:00–20:00/);
 assert.match(result.html,/https:\/\/moganmall.com\/navidad\//);
 assert.doesNotMatch(result.html,/href="\/evento\/2020"/);
 assert.match(result.html,/href="\/evento\/2021"/);
 assert.match(result.html,/se ha suspendido la actuación del British School/);
 assert.match(result.html,/Navidad en Mogán Mall 2026–2027 \| Horarios y actividades/);
});
