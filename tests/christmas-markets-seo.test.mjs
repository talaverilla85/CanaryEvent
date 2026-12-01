import test from 'node:test';
import assert from 'node:assert/strict';
import { pageForKey, christmasMarketRelated, upcomingEvents, renderLanding, renderIntentSitemap } from '../lib/seo-pages.js';
const page=pageForKey('mercadillos-navidenos');
const row=(id,title,start,extra={})=>({id,title,start,end:null,municipality:'Las Palmas de Gran Canaria',venue:'Plaza de Canarias',category:'ocio',source_url:'https://lpacultura.com/events/market',details:'Mercado de regalos y artesanía. La organización anuncia la ubicación y las fechas, con los horarios indicados en el programa oficial.',...extra});
test('specific market names qualify, unrelated concerts, crafts and ordinary markets do not',()=>{
 for(const title of ['Mercado navideño de Alisios','Merca Navidad · Arguineguín','Noel’s Market','Beefeater Xmas Market','Feria de Reyes de Telde','Feria artesanal y comercial Villa de Moya en Navidad'])assert.equal(christmasMarketRelated(row(1,title,'2026-12-01')),true,title);
 for(const title of ['Concierto en el Mercado de Navidad','Taller en el mercadillo navideño','Mercado Agrícola','Feria de Artesanía este sábado'])assert.equal(christmasMarketRelated(row(1,title,'2026-12-01')),false,title);
 assert.equal(christmasMarketRelated(row(1,'42.ª Feria de Artesanía de Canarias · San Telmo','2026-12-01',{source_name:'INFECAR · Feria de Artesanía de Canarias'})),true);
});
test('market page groups jornadas, preserves current ranges, excludes paid, uses real event links and dynamic sitemap',()=>{
 const events=[row(1,'Mercado navideño de Alisios','2026-12-01',{end:'2027-01-05'}),row(2,'Semillas Market · edición navideña','2026-12-05T11:00:00',{end:'2026-12-05T20:00:00'}),row(3,'Semillas Market · edición navideña','2026-12-06T10:00:00',{end:'2026-12-06T19:00:00'}),row(-40020261207,'Mercado de Navidad de Sardina','2026-12-07',{series_id:400,series_start:'2026-12-05',series_end:'2026-12-07'}),row(4,'Mercadillo navideño pagado','2026-12-09',{paid_promotion:true}),row(5,'Mercado navideño ya terminado','2026-11-25')];
 const result=renderLanding(page,events,{today:'2026-12-06'});
 assert.equal(result.indexable,true);assert.match(result.html,/3 mercadillos y ferias documentados/);
 assert.match(result.html,/En curso · Hasta el/);assert.match(result.html,/10:00–19:00/);
 assert.doesNotMatch(result.html,/Mercadillo navideño pagado|Mercado navideño ya terminado/);
 assert.match(result.html,/\/evento\/-40020261207/);assert.match(result.html,/Mercadillos navideños en Gran Canaria 2026–2027/);
 assert.match(renderIntentSitemap(events,'2026-12-06'),/mercadillos-navidenos-gran-canaria/);
 assert.doesNotMatch(renderIntentSitemap(events,'2027-01-06'),/mercadillos-navidenos-gran-canaria/);
});
