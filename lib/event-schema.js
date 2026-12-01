// Evidence-only optional Event properties. Missing recommended fields are
// preferable to invented prices, times, artists or organizers.
import reviewedFacts from '../data/event_schema_facts.json' with { type: 'json' };

const localDate=/^\d{4}-\d{2}-\d{2}$/;
const localClock=/^\d{4}-\d{2}-\d{2}T(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?$/;
const safeName=v=>typeof v==='string' && v.trim().length>=2 && v.length<=180 && !/[<>\x00-\x1f]/.test(v)?v.trim():'';
function httpsUrl(value){
 try{const u=new URL(String(value||''));return u.protocol==='https:'&&!u.username&&!u.password&&(!u.port||u.port==='443')?u.href:''}catch{return ''}
}
function validDate(value){
 if(!localDate.test(value))return false;
 const d=new Date(value+'T12:00:00Z');
 return Number.isFinite(d.getTime())&&d.toISOString().slice(0,10)===value;
}
export function localEnd(start,end){
 if(typeof end!=='string'||!(localDate.test(end)||localClock.test(end))||!validDate(end.slice(0,10)))return '';
 if(typeof start!=='string'||!validDate(start.slice(0,10)))return '';
 if(localDate.test(end))return end>=start.slice(0,10)?end:'';
 return end.slice(0,10)>=start.slice(0,10)&&end.slice(0,16)>start.slice(0,16)?end:'';
}
function priceNumber(value){
 if(typeof value==='number')return Number.isFinite(value)&&value>=0&&value<=10000&&Math.abs(value*100-Math.round(value*100))<1e-6?value:null;
 if(typeof value!=='string')return null;
 const m=/^(?:desde\s+)?(\d{1,5}(?:[.,]\d{1,2})?)\s*€$/i.exec(value.trim());
 return m?priceNumber(Number(m[1].replace(',','.'))):null;
}
function entities(value,kinds){
 const seen=new Set(),out=[];
 for(const raw of (Array.isArray(value)?value:[value]).slice(0,20)){
  if(!raw||!kinds.includes(raw['@type']))continue;
  const name=safeName(raw.name);if(!name||seen.has(name))continue;seen.add(name);
  const u=httpsUrl(raw.url);
  out.push({'@type':raw['@type'],name,...(u?{url:u}:{})});
 }
 return out;
}
const oneOrMany=a=>a.length===1?a[0]:a;
const byId=new Map((reviewedFacts.items||[]).map(x=>[x.id,x]));
function sameIdentity(event,record){
 return record&&event.id===record.id&&event.title===record.title&&event.start===record.start&&
  event.venue===record.venue&&event.source_url===record.source_url&&!!httpsUrl(record.evidence_url);
}
function factSet(event){
 // A manual review wins over automated metadata, and both are tied to the
 // exact event/session. No inheritance from shared titles or source names.
 const manual=byId.get(event.id);
 const verified=[event.schema_facts,manual].filter(x=>sameIdentity(event,x));
 return Object.assign({},...verified);
}
export function eventOptionalFacts(event){
 const verified=factSet(event);
 const storedEnd=localEnd(event.start,event.end);
 const end=storedEnd||localEnd(event.start,verified.end);
 const organizer=entities(verified.organizer,['Organization','Person']);
 const performer=entities(verified.performer,['PerformingGroup','Person']);
 const storedPrice=String(event.price||'').trim();
 const knownFree=event.free===1||event.free===true;
 const knownPaid=event.free===0||event.free===false;
 const freeText=/^(?:gratis|gratuit[ao]|entrada gratuita|entrada libre|acceso gratuito)$/i.test(storedPrice);
 let amount=null,label='',ticket='';
 if(knownFree&&!knownPaid&&(!storedPrice||freeText||priceNumber(storedPrice)===0)){
  amount=0;label='Entrada gratuita';
 }else if(!knownPaid&&freeText){
  amount=0;label='Entrada gratuita';
 }else if(!knownFree&&!freeText&&priceNumber(storedPrice)!==null&&!(knownPaid&&priceNumber(storedPrice)===0)){
  amount=priceNumber(storedPrice);label=storedPrice;
 }else if(!storedPrice&&!knownFree&&typeof verified.price==='number'&&priceNumber(verified.price)!==null&&!(knownPaid&&verified.price===0)){
  amount=verified.price;label=safeName(verified.price_label)||(amount===0?'Entrada gratuita':amount.toLocaleString('es-ES')+' €');
 }
 if(amount!==null&&amount===verified.price&&safeName(verified.price_label))label=safeName(verified.price_label);
 // A verified offer URL is event-specific, not the general organiser/source
 // page. Don't reuse it when an editorial price conflicts with its proof.
 if(amount===null||amount===verified.price||verified.price===undefined)ticket=httpsUrl(verified.ticket_url);
 // Do not claim inventory or ticket availability that was never published.
 const offer=amount!==null?{'@type':'Offer',price:amount,priceCurrency:'EUR',...(ticket?{url:ticket}:{})}:null;
 const sessions=Array.isArray(verified.sessions)?[...new Set(verified.sessions.filter(x=>typeof x==='string'&&/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(x)))].sort():[];
 return {end,endEstimated:!storedEnd&&verified.end_estimated===true,sessions,organizer,performer,offer,label,ticket,evidence:httpsUrl(verified.evidence_url),
  restricted:verified.restricted===true};
}
export function optionalEventSchema(facts,isoCanary){
 const {end,organizer,performer,offer}=facts;
 const schema={};
 if(end){const v=localClock.test(end)?isoCanary(end):end;if(v)schema.endDate=v}
 if(organizer.length)schema.organizer=oneOrMany(organizer);
 if(performer.length)schema.performer=oneOrMany(performer);
 if(offer){schema.offers=offer;if(offer.price===0)schema.isAccessibleForFree=true}
 return schema;
}
