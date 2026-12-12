import test from 'node:test';
import assert from 'node:assert/strict';
import reviewed from '../data/event_schema_facts.json' with {type:'json'};
import {eventOptionalFacts,localEnd} from '../lib/event-schema.js';
import {renderEventPage,eventIndexable,renderEventSitemap} from '../lib/event-seo.js';
const base={id:99999,title:'Prueba de concierto',start:'2026-12-03T20:00:00',municipality:'Las Palmas de Gran Canaria',venue:'Teatro Guiniguada',source_url:'https://cultura.icdcultural.org/programa/',accuracy:'venue',category:'musica',free:null,price:'',details:'Una propuesta de música en directo con un programa artístico de la sala. El público podrá disfrutar del concierto en Gran Canaria como parte de su programación cultural y musical.'};
const identity=e=>({id:e.id,title:e.title,start:e.start,venue:e.venue,source_url:e.source_url,evidence_url:e.source_url});
const proof=(e,facts)=>({...e,schema_facts:{...identity(e),...facts}});
const page=e=>renderEventPage(e,{today:'2026-12-01'});
const markup=e=>JSON.parse(page(e).html.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)[1]);
test('known end dates and prices are propagated and visible',()=>{
 const e={...base,end:'2026-12-03T21:15:00',price:'12,50 €'};
 assert.equal(markup(e).endDate,'2026-12-03T21:15:00+00:00');
 assert.deepEqual(markup(e).offers,{'@type':'Offer',price:12.5,priceCurrency:'EUR'});
 assert.match(page(e).html,/21:15 h/);assert.match(page(e).html,/12,50 €/);
});
test('unknowns and conflicting or invalid facts stay absent',()=>{
 for(const bad of [{},{end:'2026-12-03T19:00:00'},{end:'2026-12-32T23:00:00'},{price:'15 GBP'},{price:'Gratis',free:0},{price:'10 €',free:1}]){
  const m=markup({...base,...bad});for(const key of ['endDate','offers','performer','organizer'])assert.equal(m[key],undefined);
 }
 assert.equal(localEnd(base.start,'2026-12-02'),'');
 assert.equal(localEnd(base.start,'2026-12-04'),'2026-12-04');
});
test('verified identity alone permits organizer, performer, and EUR offer',()=>{
 const e=proof(base,{organizer:{'@type':'Organization',name:'Sala oficial'},performer:{'@type':'Person',name:'Una artista'},price:17,price_label:'17 € general',ticket_url:'https://cultura.icdcultural.org/entradas/'});
 assert.equal(markup(e).organizer.name,'Sala oficial');assert.equal(markup(e).performer.name,'Una artista');
 assert.equal(markup(e).offers.price,17);assert.match(page(e).html,/17 € general/);
 assert.equal(markup({...e,free:0}).offers.price,17);
 assert.equal(markup({...e,title:'Otro concierto'}).organizer,undefined);
 assert.equal(markup({...e,start:'2026-12-03T21:00:00'}).offers,undefined);
 assert.equal(markup({...e,price:'20 €'}).offers.url,undefined);
});
test('confirmed free admission and honest fee qualifiers',()=>{
 const e=proof(base,{price:0,price_label:'Entrada gratuita, previa inscripción',ticket_url:'https://cultura.icdcultural.org/registro/'});
 assert.equal(markup(e).offers.price,0); assert.equal(markup(e).isAccessibleForFree,true);
 assert.match(page({...e,free:1}).html,/previa inscripción/);
 assert.equal(markup({...e,free:0}).offers,undefined);
});
test('unsafe names and ticket URLs do not become markup or links',()=>{
 const e=proof(base,{organizer:{'@type':'Organization',name:'<script>alert(1)</script>'},performer:{'@type':'Person',name:'Ana',url:'javascript:alert(1)'},price:5,ticket_url:'javascript:alert(2)'});
 assert.equal(markup(e).organizer,undefined);assert.equal(markup(e).performer.url,undefined);
 assert.equal(markup(e).offers.url,undefined);assert.doesNotMatch(page(e).html,/href="javascript:/);
});
test('reviewed live identities, restrictions and session-specific times',()=>{
 const sample=id=>{const {title,start,venue,source_url}=reviewed.items.find(x=>x.id===id);return {...base,id,title,start,venue,source_url}};
 const e=sample(345);assert.equal(markup(e).offers.price,4);assert.match(page(e).html,/tarifa especial/);
 const school=sample(447);assert.equal(page(school).indexable,true);assert.doesNotMatch(page(school).html,/"@type":"Event"/);
 const group=sample(710);assert.equal(markup(group).endDate,'2026-12-29T17:35:00+00:00');assert.match(page(group).html,/16:00 · 17:00 · 18:00 h/);
 assert.match(page(group).html,/FUNCIÓN INDICADA/);
 const summer={...base,start:'2027-07-01T22:00:00',end:'2027-07-02T00:15:00'};
 assert.equal(markup(summer).endDate,'2027-07-02T00:15:00+01:00');
});

test('reviewed public municipal event gets one canonical indexable page even without map pin or time',()=>{
 const e={...base,id:54321,title:'Preuvas de Nochevieja en Vecindario',start:'2026-12-31',
  municipality:'Santa Lucía de Tirajana',venue:'Plaza de Los Algodoneros',accuracy:'municipality',
  source_url:'https://www.santaluciagc.com/mas-de-medio-centenar-de-actividades-para-celebrar-que-santa-lucia-de-tirajana-es-el-hogar-de-la-navidad/'};
 const today='2026-12-12';
 const result=renderEventPage(e,{today});
 assert.ok(result.indexable);
 assert.match(result.html,/Preuvas en Vecindario 2026: fecha y lugar/);
 assert.match(result.html,/Horario por confirmar/);
 assert.match(result.html,/Recinto anunciado; punto del mapa no verificado/);
 assert.match(result.html,/href="https:\/\/dparranda.es\/evento\/54321"/);
 assert.match(result.html,/href="\/nochevieja-gran-canaria"/);
 assert.doesNotMatch(result.html,/"@type":"Event"/);
 assert.match(renderEventSitemap([e],today),/evento\/54321/);
 for(const changed of [{venue:'Otra plaza'},{start:'2027-12-31'},{source_url:'https://example.com'},{paid_promotion:true}])
   assert.equal(eventIndexable({...e,...changed},true,today),false);
 assert.equal(eventIndexable(e,false,today),false);
 assert.equal(eventIndexable(e,true,'2027-01-01'),false);
});
