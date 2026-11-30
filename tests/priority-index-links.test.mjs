import test from 'node:test';
import assert from 'node:assert/strict';
import { priorityEventLinks, eventIndexable } from '../lib/event-seo.js';
import { pageForKey, renderLanding, upcomingEvents } from '../lib/seo-pages.js';

const details='La organización ofrece un espectáculo cultural en este recinto con horario confirmado, programa público, información sobre cómo acceder y recomendaciones para la visita. Consulta el enlace oficial antes de acudir.';
const e=(id,title,date,extra={})=>({
 id,title,start:date+'T19:00:00',end:null,municipality:'Las Palmas de Gran Canaria',
 venue:'Teatro Pérez Galdós',category:'cultura',accuracy:'venue',
 source_url:'https://teatroperezgaldos.es/programacion',source_name:'Teatro Pérez Galdós · programación oficial',
 details,paid_promotion:false,...extra
});
const sample=[
 e(21,'Evento cultural viernes','2026-12-04'),
 e(22,'Concierto del sábado','2026-12-05'),
 e(23,'Teatro del domingo','2026-12-06'),
 e(24,'Teatro del domingo','2026-12-07'), // repeated session, only one priority link
 e(25,'Evento sin ubicación','2026-12-03',{accuracy:'municipality'}),
 e(26,'Prueba publicitaria','2026-12-03',{paid_promotion:true}),
 e(27,'Información genérica','2026-12-03',{details:'Consulta la fuente oficial'}),
 e(28,'Evento finalizado','2026-11-25'),
 e(29,'Otra ciudad','2026-12-05',{municipality:'Telde'}),
 e(30,'<img src=x onerror=alert(1)>','2026-12-08')
];
test('priority links select only original, detailed future events and deduplicate repeated sessions',()=>{
 const links=priorityEventLinks(sample,'2026-11-30');
 assert.deepEqual(links.map(l=>l.id),[21,22,29,23,30]);
 assert.equal(links[0].href,'/evento/21');
 assert.equal(priorityEventLinks(sample,'2026-11-30',2).length,2);
 assert.ok(eventIndexable(sample[0],true,'2026-11-30'));
 assert.ok(!eventIndexable(sample[4],true,'2026-11-30'));
 assert.ok(!eventIndexable(sample[5],true,'2026-11-30'));
 assert.ok(!eventIndexable(sample[7],true,'2026-11-30'));
});
test('indexable local agenda includes dynamic, crawlable contextual links, not unrelated towns',()=>{
 const page=pageForKey('las-palmas-de-gran-canaria');
 const scoped=upcomingEvents(sample,page,'2026-11-30');
 const links=priorityEventLinks(scoped,'2026-11-30');
 assert.ok(links.length>=3);
 assert.ok(links.every(link=>link.id!==29));
 const html=renderLanding(page,sample,{today:'2026-11-30',priorityLinks:links}).html;
 const section=html.split('<section class="verified-upcoming"')[1].split('</section>')[0];
 for(const id of [21,22,23])assert.match(section,new RegExp('href="/evento/'+id+'"'));
 assert.doesNotMatch(section,/href="\/evento\/29"/);
 assert.doesNotMatch(section,/<img src=x onerror/);
 assert.doesNotMatch(section,/href="\/evento\/30"/,'a title consisting only of HTML should not become a priority link');
 assert.match(section,/Próximos eventos con información completa/);
});
test('malicious or unrelated links and incomplete pages are not given a priority SEO section',()=>{
 const page=pageForKey('las-palmas-de-gran-canaria');
 const attacker=[{id:21,href:'javascript:alert(1)',title:'Bad link',date:'today',venue:'test'},
 {id:333,href:'/evento/333',title:'Unrelated event',date:'today',venue:'test'}];
 const output=renderLanding(page,sample,{today:'2026-11-30',priorityLinks:attacker}).html;
 assert.doesNotMatch(output,/verified-upcoming/);
 assert.doesNotMatch(output,/href="javascript:alert/);
 const sparse=renderLanding(page,[sample[0]],{today:'2026-11-30'}).html;
 assert.doesNotMatch(sparse,/verified-upcoming/);
});
