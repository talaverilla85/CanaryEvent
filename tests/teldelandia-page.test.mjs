import test from 'node:test';
import assert from 'node:assert/strict';
import {SEO_PAGES, renderLanding, officialPosterUrl} from '../lib/seo-pages.js';

const page=SEO_PAGES.find(p=>p.key==='telde');
const events=Array.from({length:60},(_,i)=>({id:i+1,title:'Actividad de Telde '+i,
    municipality:'Telde',start:'2026-12-29T11:00:00',venue:'Plaza de San Gregorio',category:'familia',
    source_url:'https://teldecultura.org/events/programa',details:'Actividad con fecha confirmada en la agenda municipal.'}));
test('municipal agenda includes all Telde plans, official schedule and indexable list',()=>{
    const result=renderLanding(page,[...events,{...events[0],id:99,municipality:'Ingenio'}],{today:'2026-12-05'});
    const html=typeof result==='string'?result:result.html;
    assert.equal((html.match(/class="event-card"/g)||[]).length,60);
    assert.match(html,/60 planes publicados/);
    assert.match(html,/https:\/\/dparranda.es\/eventos-en-telde/);
    assert.match(html,/index,follow,max-image-preview:large/);
    assert.match(html,/Teldelandia/);
    assert.match(html,/La Majadilla/);
    assert.match(html,/programa municipal completo en PDF/);
    assert.doesNotMatch(html,/href="\/evento\/99"/);
    const schema=JSON.parse(html.match(/<script type="application\/ld\+json">([^<]+)<\/script>/)[1]);
    assert.equal(schema[0].mainEntity.numberOfItems,60);
    assert.equal(schema[0].mainEntity.itemListElement.length,60);
    assert.equal(schema[0].mainEntity['@type'],'ItemList');
});
test('seasonal editorial expires and only verified Telde Cultura images accepted',()=>{
    const result=renderLanding(page,[],{today:'2027-01-12'});
    assert.doesNotMatch(typeof result==='string'?result:result.html,/teldelandia-heading/);
    const image='https://teldecultura.org/wp-content/uploads/2026/12/cartel.jpg';
    assert.equal(officialPosterUrl({image_status:'official_remote',image_url:image}),image);
    assert.equal(officialPosterUrl({image_status:'unverified',image_url:image}),'');
});
