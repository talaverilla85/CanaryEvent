import test from 'node:test';
import assert from 'node:assert/strict';
import {pageForKey, renderLanding} from '../lib/seo-pages.js';
const base={municipality:'Mogán',venue:'Plaza',category:'ocio',accuracy:'venue',source_url:'https://mogan.es/agenda',source_name:'Ayuntamiento de Mogán',details:'Mercadillo navideño de artesanía local y regalos. Consulta el programa oficial para conocer horarios y condiciones.',paid_promotion:false};
test('market calendar shows confirmed facts without inventing access or opening hours',()=>{
const events=[{...base,id:1,title:'Mercadillo navideño Mogán',start:'2026-12-19T10:00:00',end:'2026-12-19T19:00:00',free:true},{...base,id:2,title:'Mercado de Navidad',start:'2026-12-20',end:'2027-01-05',free:null},{...base,id:3,title:'Mercado navideño pasado',start:'2026-12-01',end:'2026-12-02',free:true}];
const {html}=renderLanding(pageForKey('mercadillos-navidenos'),events,{today:'2026-12-18'});
const section=html.split('aria-labelledby="market-calendar-heading"')[1].split('</section>')[0];
assert.match(section,/Mogán — Mercadillo navideño Mogán/);assert.match(section,/10:00–19:00/);assert.match(section,/Entrada gratuita confirmada/);assert.match(section,/Consulta las condiciones de acceso/);assert.match(section,/Fuente del organizador/);assert.doesNotMatch(section,/Mercado navideño pasado/);assert.match(html,/rel="canonical" href="https:\/\/dparranda.es\/mercadillos-navidenos-gran-canaria"/);
assert.doesNotMatch(renderLanding(pageForKey('fin-de-semana'),events,{today:'2026-12-18'}).html,/market-calendar-heading/);
});
